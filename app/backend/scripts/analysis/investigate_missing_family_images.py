#!/usr/bin/env python3
"""
Deep investigation of families without images
Check all possible image fields and ERP links
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
import json

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("DEEP INVESTIGATION: FAMILIES WITHOUT IMAGES")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Step 1: Find families without images in display_image
    print("\n📊 Finding families without images...")
    
    pipeline_without_images = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "$or": [
                    {"display_image": {"$regex": "placeholder"}},
                    {"display_image": {"$exists": False}},
                    {"display_image": None},
                    {"display_image": ""}
                ]
            }
        },
        {
            "$group": {
                "_id": "$family",
                "product_count": {"$sum": 1},
                "sample_sku": {"$first": "$sku"},
                "sample_product_id": {"$first": "$_id"}
            }
        },
        {"$sort": {"product_count": -1}}
    ]
    
    families_without_images = []
    async for doc in db.products.aggregate(pipeline_without_images):
        families_without_images.append(doc)
    
    print(f"✅ Found {len(families_without_images)} families without display_image")
    
    # Step 2: For each family, check ALL possible image fields
    print(f"\n🔍 Deep checking each family for ANY image URLs...")
    print("=" * 100)
    
    families_with_hidden_images = []
    truly_no_images = []
    
    for idx, family_doc in enumerate(families_without_images, 1):
        family_name = family_doc["_id"]
        product_count = family_doc["product_count"]
        
        if idx <= 20 or idx % 20 == 0:  # Show first 20 and every 20th
            print(f"\n[{idx}/{len(families_without_images)}] Family: {family_name} ({product_count} products)")
        
        # Get ALL products in this family and check ALL fields
        products = await db.products.find(
            {"family": family_name}
        ).limit(10).to_list(10)  # Check first 10 products
        
        found_any_image = False
        image_sources = {}
        
        for product in products:
            # Check ALL possible image-related fields
            fields_to_check = [
                'image_url', 'primary_image', 'display_image', 
                'images', 'product_image', 'thumb_url', 
                'image', 'img_url', 'photo_url',
                'erp_image_url', 'external_image_url'
            ]
            
            for field in fields_to_check:
                value = product.get(field)
                if value:
                    # Check if it's a URL or path (not placeholder)
                    if isinstance(value, str) and value.strip() and 'placeholder' not in value.lower():
                        if field not in image_sources:
                            image_sources[field] = []
                        image_sources[field].append(value[:100])  # Store first 100 chars
                        found_any_image = True
                    elif isinstance(value, list) and len(value) > 0:
                        # Handle array of images
                        for img in value:
                            if isinstance(img, str) and img.strip() and 'placeholder' not in img.lower():
                                if field not in image_sources:
                                    image_sources[field] = []
                                image_sources[field].append(img[:100])
                                found_any_image = True
        
        if found_any_image:
            families_with_hidden_images.append({
                'family': family_name,
                'product_count': product_count,
                'image_sources': image_sources,
                'sample_sku': family_doc.get('sample_sku')
            })
            if idx <= 20:
                print(f"  ✅ FOUND IMAGES in fields: {list(image_sources.keys())}")
                for field, urls in image_sources.items():
                    print(f"     - {field}: {urls[0]}")
        else:
            truly_no_images.append({
                'family': family_name,
                'product_count': product_count,
                'sample_sku': family_doc.get('sample_sku')
            })
            if idx <= 20:
                print(f"  ❌ No images found in ANY field")
    
    # Summary
    print("\n" + "=" * 100)
    print("INVESTIGATION SUMMARY")
    print("=" * 100)
    print(f"\n📊 Families without display_image: {len(families_without_images)}")
    print(f"   ✅ Have images in OTHER fields: {len(families_with_hidden_images)} ({len(families_with_hidden_images)/len(families_without_images)*100:.1f}%)")
    print(f"   ❌ Truly have NO images: {len(truly_no_images)} ({len(truly_no_images)/len(families_without_images)*100:.1f}%)")
    
    # Show top families with hidden images
    if families_with_hidden_images:
        print(f"\n🔍 TOP 20 FAMILIES WITH HIDDEN IMAGES:")
        for idx, family in enumerate(families_with_hidden_images[:20], 1):
            print(f"\n{idx}. {family['family']} ({family['product_count']} products)")
            print(f"   SKU: {family.get('sample_sku', 'N/A')}")
            print(f"   Found in: {', '.join(family['image_sources'].keys())}")
            for field, urls in list(family['image_sources'].items())[:2]:
                print(f"   {field}: {urls[0]}")
    
    # Show families with truly no images
    if truly_no_images:
        print(f"\n❌ TOP 20 FAMILIES WITH NO IMAGES AT ALL:")
        for idx, family in enumerate(truly_no_images[:20], 1):
            print(f"{idx}. {family['family']} ({family['product_count']} products) - SKU: {family.get('sample_sku', 'N/A')}")
    
    # Save detailed report
    report = {
        'total_families_without_display_image': len(families_without_images),
        'families_with_hidden_images': len(families_with_hidden_images),
        'truly_no_images': len(truly_no_images),
        'families_with_hidden_images_list': families_with_hidden_images,
        'families_with_no_images_list': truly_no_images
    }
    
    with open('/tmp/missing_images_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: /tmp/missing_images_report.json")
    print("=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
