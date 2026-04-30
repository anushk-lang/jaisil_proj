#!/usr/bin/env python3
"""
Fix remaining products by checking the 'images' array field
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("FIX REMAINING PRODUCTS WITH IMAGES IN 'images' ARRAY")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Find products with placeholder display_image but non-placeholder images in 'images' array
    query = {
        "display_image": {"$regex": "placeholder"},
        "images": {
            "$exists": True,
            "$ne": [],
            "$ne": None
        }
    }
    
    count = await db.products.count_documents(query)
    print(f"\n📊 Found {count:,} products with placeholder display_image but data in 'images' array")
    
    if count == 0:
        print("✅ Nothing to fix!")
        client.close()
        return
    
    print(f"\n🔧 Checking and updating products...")
    
    updated = 0
    skipped_still_placeholder = 0
    
    async for product in db.products.find(query):
        images_array = product.get('images', [])
        
        # Find first non-placeholder image in the array
        real_image = None
        if isinstance(images_array, list):
            for img in images_array:
                if isinstance(img, str) and img.strip() and 'placeholder' not in img.lower():
                    real_image = img
                    break
        
        if real_image:
            # Update display_image
            await db.products.update_one(
                {"_id": product["_id"]},
                {"$set": {"display_image": real_image}}
            )
            updated += 1
            
            if updated % 500 == 0:
                print(f"  Progress: {updated:,} / {count:,} ({updated/count*100:.1f}%)")
        else:
            skipped_still_placeholder += 1
    
    print(f"\n✅ Updated {updated:,} products")
    print(f"⚠️  Skipped {skipped_still_placeholder:,} (images array only had placeholders)")
    
    # Verify the fix
    print("\n" + "=" * 100)
    print("FINAL VERIFICATION")
    print("=" * 100)
    
    # Count families with real images now
    families_pipeline = [
        {
            "$match": {
                "family": {"$exists": True, "$ne": None, "$ne": ""},
                "display_image": {"$exists": True, "$not": {"$regex": "placeholder"}}
            }
        },
        {
            "$group": {
                "_id": "$family",
                "count": {"$sum": 1}
            }
        },
        {"$count": "total"}
    ]
    
    result = await db.products.aggregate(families_pipeline).to_list(1)
    families_with_real_images = result[0]['total'] if result else 0
    
    # Total families
    all_families_pipeline = [
        {"$match": {"family": {"$exists": True, "$ne": None, "$ne": ""}}},
        {"$group": {"_id": "$family"}},
        {"$count": "total"}
    ]
    
    result2 = await db.products.aggregate(all_families_pipeline).to_list(1)
    total_families = result2[0]['total'] if result2 else 0
    
    print(f"✅ Families with real display_image: {families_with_real_images}/{total_families} ({families_with_real_images/total_families*100:.1f}%)")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
