#!/usr/bin/env python3
"""
Fix display_image field by copying from primary_image or image_url
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("FIX DISPLAY_IMAGE FIELD")
    print("Copy real images from primary_image/image_url to display_image")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Find products with placeholder display_image but real primary_image or image_url
    query = {
        "display_image": {"$regex": "placeholder"},
        "$or": [
            {"primary_image": {"$exists": True, "$not": {"$regex": "placeholder"}, "$ne": None, "$ne": ""}},
            {"image_url": {"$exists": True, "$not": {"$regex": "placeholder"}, "$ne": None, "$ne": ""}}
        ]
    }
    
    count = await db.products.count_documents(query)
    print(f"\n📊 Found {count:,} products with placeholder display_image but real primary_image/image_url")
    
    if count == 0:
        print("✅ Nothing to fix!")
        client.close()
        return
    
    print(f"\n🔧 Updating products...")
    
    updated = 0
    async for product in db.products.find(query):
        # Determine the best image to use
        real_image = None
        
        # Prioritize primary_image if it's not a placeholder
        primary = product.get('primary_image', '')
        if primary and 'placeholder' not in primary.lower():
            real_image = primary
        
        # Fallback to image_url if primary_image is not available
        if not real_image:
            img_url = product.get('image_url', '')
            if img_url and 'placeholder' not in img_url.lower():
                real_image = img_url
        
        if real_image:
            # Update display_image
            await db.products.update_one(
                {"_id": product["_id"]},
                {"$set": {"display_image": real_image}}
            )
            updated += 1
            
            if updated % 1000 == 0:
                print(f"  Progress: {updated:,} / {count:,} ({updated/count*100:.1f}%)")
    
    print(f"\n✅ Updated {updated:,} products")
    print("\n" + "=" * 100)
    
    # Verify the fix
    print("\nVERIFYING FIX...")
    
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
