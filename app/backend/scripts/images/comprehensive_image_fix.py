#!/usr/bin/env python3
"""
COMPREHENSIVE fix: Check ALL possible image fields in priority order
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("COMPREHENSIVE IMAGE FIX - CHECK ALL FIELDS")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Find ALL products with placeholder or missing display_image
    query = {
        "$or": [
            {"display_image": {"$regex": "placeholder"}},
            {"display_image": {"$exists": False}},
            {"display_image": None},
            {"display_image": ""}
        ]
    }
    
    count = await db.products.count_documents(query)
    print(f"\n📊 Found {count:,} products with placeholder/missing display_image")
    
    if count == 0:
        print("✅ All products have display_image!")
        client.close()
        return
    
    print(f"\n🔧 Fixing products by checking ALL image fields in priority order...")
    
    updated = 0
    truly_no_images = 0
    
    async for product in db.products.find(query):
        # Priority order for finding images
        field_priority = [
            'primary_image',    # First choice
            'image_url',        # Second choice
            'images',           # Third choice (array)
            'product_image',    # Fourth choice
            'thumb_url',        # Fifth choice
        ]
        
        real_image = None
        
        for field in field_priority:
            value = product.get(field)
            
            if not value:
                continue
            
            # Handle string fields
            if isinstance(value, str):
                if value.strip() and 'placeholder' not in value.lower():
                    real_image = value
                    break
            
            # Handle array fields
            elif isinstance(value, list) and len(value) > 0:
                for img in value:
                    if isinstance(img, str) and img.strip() and 'placeholder' not in img.lower():
                        real_image = img
                        break
                if real_image:
                    break
        
        if real_image:
            # Update display_image
            await db.products.update_one(
                {"_id": product["_id"]},
                {"$set": {"display_image": real_image}}
            )
            updated += 1
            
            if updated % 1000 == 0:
                print(f"  Progress: {updated:,} / {count:,} ({updated/count*100:.1f}%)")
        else:
            truly_no_images += 1
    
    print(f"\n✅ Updated {updated:,} products")
    print(f"❌ {truly_no_images:,} products truly have no images in any field")
    
    # Final verification
    print("\n" + "=" * 100)
    print("FINAL STATS")
    print("=" * 100)
    
    # Count products with real images
    with_real_images = await db.products.count_documents({
        "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
    })
    
    total = await db.products.count_documents({})
    
    print(f"Products with real images: {with_real_images:,} / {total:,} ({with_real_images/total*100:.1f}%)")
    
    # Count families with real images
    families_pipeline = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
            }
        },
        {
            "$group": {"_id": "$family"}
        },
        {"$count": "total"}
    ]
    
    result = await db.products.aggregate(families_pipeline).to_list(1)
    families_with_images = result[0]['total'] if result else 0
    
    # Total families
    all_families_pipeline = [
        {"$match": {"family": {"$exists": True, "$ne": None, "$ne": ""}}},
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    
    result2 = await db.products.aggregate(all_families_pipeline).to_list(1)
    total_families = result2[0]['total'] if result2 else 0
    
    print(f"Families with real images: {families_with_images:,} / {total_families:,} ({families_with_images/total_families*100:.1f}%)")
    
    print("\n" + "=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
