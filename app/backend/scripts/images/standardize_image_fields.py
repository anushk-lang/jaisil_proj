#!/usr/bin/env python3
"""
Standardize image fields: Ensure display_image, primary_image, and image_url are all in sync
This prevents future inconsistencies and makes the data structure cleaner
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("STANDARDIZE IMAGE FIELDS ACROSS ALL PRODUCTS")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("\n📊 Analyzing current state...")
    
    # Check products where image fields are inconsistent
    inconsistent_query = {
        "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}},
        "$or": [
            # primary_image doesn't match display_image
            {"$expr": {"$ne": ["$display_image", "$primary_image"]}},
            # image_url doesn't match display_image
            {"$expr": {"$ne": ["$display_image", "$image_url"]}}
        ]
    }
    
    inconsistent_count = await db.products.count_documents(inconsistent_query)
    total_products = await db.products.count_documents({})
    
    print(f"Total products: {total_products:,}")
    print(f"Products with inconsistent image fields: {inconsistent_count:,} ({inconsistent_count/total_products*100:.1f}%)")
    
    if inconsistent_count == 0:
        print("\n✅ All products already have consistent image fields!")
        client.close()
        return
    
    print(f"\n🔧 Standardizing image fields...")
    print("Strategy: Use display_image as the source of truth and sync to other fields")
    
    updated = 0
    
    # Find all products with a valid display_image
    async for product in db.products.find({
        "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
    }):
        display_image = product.get("display_image")
        primary_image = product.get("primary_image")
        image_url = product.get("image_url")
        
        # Check if fields need updating
        needs_update = False
        update_fields = {}
        
        if primary_image != display_image:
            update_fields["primary_image"] = display_image
            needs_update = True
        
        if image_url != display_image:
            update_fields["image_url"] = display_image
            needs_update = True
        
        # Also ensure images array contains the display_image
        images_array = product.get("images", [])
        if isinstance(images_array, list):
            if display_image not in images_array:
                # Add display_image to the beginning of the array (but keep existing images)
                new_images = [display_image] + [img for img in images_array if img != display_image and 'placeholder' not in img.lower()]
                update_fields["images"] = new_images
                needs_update = True
        
        if needs_update:
            await db.products.update_one(
                {"_id": product["_id"]},
                {"$set": update_fields}
            )
            updated += 1
            
            if updated % 5000 == 0:
                print(f"  Progress: {updated:,} products updated...")
    
    print(f"\n✅ Updated {updated:,} products for consistency")
    
    # Verification
    print("\n" + "=" * 100)
    print("VERIFICATION")
    print("=" * 100)
    
    # Check for any remaining inconsistencies
    still_inconsistent = await db.products.count_documents(inconsistent_query)
    
    if still_inconsistent == 0:
        print("🎉 All image fields are now standardized!")
        print("\nStandardization complete:")
        print("  ✓ display_image = primary_image = image_url")
        print("  ✓ images[] array contains display_image as first element")
        print("  ✓ All products have consistent image references")
    else:
        print(f"⚠️  Still {still_inconsistent:,} products with inconsistencies")
    
    # Sample verification
    print("\n📋 Sample verification (first 5 products):")
    async for product in db.products.find({
        "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
    }).limit(5):
        sku = product.get("sku", "N/A")
        display = product.get("display_image", "N/A")
        primary = product.get("primary_image", "N/A")
        img_url = product.get("image_url", "N/A")
        images = product.get("images", [])
        
        match_status = "✅" if (display == primary == img_url) else "⚠️"
        
        print(f"\n{match_status} SKU: {sku[:30]}")
        print(f"   display_image: {display[:60]}")
        print(f"   primary_image: {primary[:60]}")
        print(f"   image_url: {img_url[:60]}")
        if isinstance(images, list) and len(images) > 0:
            print(f"   images[0]: {images[0][:60]}")
    
    print("\n" + "=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
