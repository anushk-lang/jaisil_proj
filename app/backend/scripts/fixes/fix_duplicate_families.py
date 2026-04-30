#!/usr/bin/env python3
"""
Fix duplicate family_id records in product_families collection.
Merges duplicate records, keeping the one with more products.
"""
import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from collections import defaultdict

async def fix_duplicate_families():
    mongo_url = os.environ.get('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client.lumibright_cms
    
    print("🔍 Scanning for duplicate family_ids...")
    
    # Get all families
    all_families = await db.product_families.find({}).to_list(10000)
    print(f"Total families in database: {len(all_families)}")
    
    # Group by family_id
    grouped = defaultdict(list)
    for family in all_families:
        grouped[family['family_id']].append(family)
    
    # Find duplicates
    duplicates = {fid: docs for fid, docs in grouped.items() if len(docs) > 1}
    
    if not duplicates:
        print("✅ No duplicate family_ids found!")
        client.close()
        return
    
    print(f"\n❌ Found {len(duplicates)} duplicate family_ids:")
    for fid, docs in duplicates.items():
        print(f"\n  family_id: {fid}")
        for doc in docs:
            print(f"    - _id: {doc['_id']}, display_name: '{doc.get('display_name', 'N/A')}', products: {doc.get('parent_products', 0)}")
    
    print("\n🔧 Starting merge process...")
    
    for fid, docs in duplicates.items():
        # Sort by parent_products descending - keep the one with most products
        docs_sorted = sorted(docs, key=lambda d: d.get('parent_products', 0), reverse=True)
        primary = docs_sorted[0]
        to_delete = docs_sorted[1:]
        
        print(f"\n  Merging {fid}:")
        print(f"    PRIMARY (keeping): _id={primary['_id']}, products={primary.get('parent_products', 0)}")
        
        # Collect all product_ids from duplicates
        all_product_ids = set(primary.get('product_ids', []))
        for doc in to_delete:
            all_product_ids.update(doc.get('product_ids', []))
            print(f"    DELETING: _id={doc['_id']}, products={doc.get('parent_products', 0)}")
        
        # Update primary with merged product_ids
        merged_product_ids = list(all_product_ids)
        parent_count = len(merged_product_ids)
        
        await db.product_families.update_one(
            {"_id": primary['_id']},
            {
                "$set": {
                    "product_ids": merged_product_ids,
                    "parent_products": parent_count,
                    "total_products": parent_count
                }
            }
        )
        print(f"    ✓ Updated primary with {parent_count} total products")
        
        # Delete duplicates
        for doc in to_delete:
            await db.product_families.delete_one({"_id": doc['_id']})
            print(f"    ✓ Deleted duplicate _id={doc['_id']}")
    
    print(f"\n✅ Successfully merged {len(duplicates)} duplicate family sets!")
    
    # Verify fix
    print("\n🔍 Verifying fix...")
    all_families_after = await db.product_families.find({}).to_list(10000)
    family_ids_after = [f['family_id'] for f in all_families_after]
    from collections import Counter
    dupes_after = {fid: count for fid, count in Counter(family_ids_after).items() if count > 1}
    
    if dupes_after:
        print(f"⚠️ WARNING: Still have duplicates: {dupes_after}")
    else:
        print("✅ No duplicates remaining. Database is clean!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(fix_duplicate_families())
