#!/usr/bin/env python3
"""
Fix lumi-pro collection data integrity issue
Remove products that don't belong to LUMIPRO brand
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'lumibright_cms')

async def main():
    print("=" * 100)
    print("FIXING LUMI-PRO COLLECTION DATA INTEGRITY")
    print("=" * 100)
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Step 1: Find wrong products in lumi-pro
    print("\n📊 Step 1: Analyzing incorrect assignments...")
    
    wrong_products = await db.products.count_documents({
        "collection_slug": "lumi-pro",
        "brand": {"$ne": "LUMIPRO"}
    })
    
    correct_products = await db.products.count_documents({
        "collection_slug": "lumi-pro",
        "brand": "LUMIPRO"
    })
    
    print(f"  ✓ Correct LUMIPRO products: {correct_products:,}")
    print(f"  ❌ Wrong products (not LUMIPRO brand): {wrong_products:,}")
    
    if wrong_products == 0:
        print("\n✅ No incorrect products found!")
        client.close()
        return
    
    # Step 2: Check what brands are incorrectly in lumi-pro
    print(f"\n📋 Brands incorrectly tagged as lumi-pro:")
    
    pipeline = [
        {
            "$match": {
                "collection_slug": "lumi-pro",
                "brand": {"$ne": "LUMIPRO", "$ne": None, "$ne": ""}
            }
        },
        {
            "$group": {
                "_id": "$brand",
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    
    async for doc in db.products.aggregate(pipeline):
        print(f"  {doc['_id']}: {doc['count']:,} products")
    
    # Step 3: Remove collection_slug from wrong products
    print(f"\n🔧 Step 2: Removing incorrect collection_slug assignments...")
    
    result = await db.products.update_many(
        {
            "collection_slug": "lumi-pro",
            "brand": {"$ne": "LUMIPRO"}
        },
        {
            "$unset": {"collection_slug": ""}
        }
    )
    
    print(f"  ✓ Updated {result.modified_count:,} products (removed collection_slug)")
    
    # Step 4: Ensure all LUMIPRO brand products have correct collection_slug
    print(f"\n🔧 Step 3: Ensuring all LUMIPRO products are tagged correctly...")
    
    result2 = await db.products.update_many(
        {
            "brand": "LUMIPRO",
            "$or": [
                {"collection_slug": {"$ne": "lumi-pro"}},
                {"collection_slug": {"$exists": False}}
            ]
        },
        {
            "$set": {
                "collection_slug": "lumi-pro",
                "collection": "LUMI PRO"
            }
        }
    )
    
    print(f"  ✓ Updated {result2.modified_count:,} LUMIPRO products (added collection_slug)")
    
    # Step 5: Verify the fix
    print(f"\n{'=' * 100}")
    print("VERIFICATION")
    print("=" * 100)
    
    final_total = await db.products.count_documents({"collection_slug": "lumi-pro"})
    final_lumipro = await db.products.count_documents({
        "collection_slug": "lumi-pro",
        "brand": "LUMIPRO"
    })
    final_wrong = await db.products.count_documents({
        "collection_slug": "lumi-pro",
        "brand": {"$ne": "LUMIPRO"}
    })
    
    print(f"\n✅ Final state:")
    print(f"  Total products in lumi-pro: {final_total:,}")
    print(f"  LUMIPRO brand products: {final_lumipro:,}")
    print(f"  Wrong products: {final_wrong:,}")
    
    if final_wrong == 0 and final_total == final_lumipro:
        print(f"\n🎉 SUCCESS! Lumi-pro collection is now clean!")
    else:
        print(f"\n⚠️  There are still {final_wrong} wrong products")
    
    # Show families in lumi-pro now
    print(f"\n📋 Families in lumi-pro collection:")
    family_pipeline = [
        {"$match": {"collection_slug": "lumi-pro"}},
        {"$group": {
            "_id": "$family",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}},
        {"$limit": 20}
    ]
    
    async for doc in db.products.aggregate(family_pipeline):
        family = doc["_id"] or "(None)"
        print(f"  {family[:30]:30}: {doc['count']:,} products")
    
    print("\n" + "=" * 100)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
