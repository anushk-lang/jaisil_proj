#!/usr/bin/env python3
"""
Optimized primary_image fix using bulk operations
"""

import os
from pymongo import MongoClient, UpdateOne
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("PRIMARY IMAGE FIX - OPTIMIZED BULK UPDATE")
print("=" * 100)

# Find products needing fix
products_to_fix = list(db.products.find({
    'is_accessory': {'$ne': True},
    'images': {'$exists': True, '$ne': [], '$ne': None},
    '$or': [
        {'primary_image': {'$exists': False}},
        {'primary_image': None},
        {'primary_image': ''}
    ]
}, {
    'product_id': 1,
    'images': 1
}))

print(f"\n📊 Found {len(products_to_fix):,} products to fix")

# Prepare bulk operations
bulk_ops = []
for product in products_to_fix:
    images = product.get('images', [])
    if images and len(images) > 0:
        bulk_ops.append(UpdateOne(
            {'product_id': product['product_id']},
            {
                '$set': {
                    'primary_image': images[0],
                    'updated_at': datetime.now(timezone.utc)
                }
            }
        ))

print(f"✅ Prepared {len(bulk_ops):,} bulk update operations")

# Execute in batches
if bulk_ops:
    print(f"\n🔧 Executing bulk updates...")
    batch_size = 5000
    total_updated = 0
    
    for i in range(0, len(bulk_ops), batch_size):
        batch = bulk_ops[i:i + batch_size]
        result = db.products.bulk_write(batch, ordered=False)
        total_updated += result.modified_count
        print(f"   Batch {i//batch_size + 1}: Updated {result.modified_count:,} products")
    
    print(f"\n✅ Total updated: {total_updated:,} products")

# Verify
final_count = db.products.count_documents({
    'is_accessory': {'$ne': True},
    'primary_image': {'$exists': True, '$ne': None, '$ne': ''}
})

total = db.products.count_documents({'is_accessory': {'$ne': True}})

print(f"\n📊 Final stats:")
print(f"   Products with primary_image: {final_count:,} / {total:,} ({final_count/total*100:.1f}%)")

print("\n" + "=" * 100)
print("PRIMARY IMAGE FIX COMPLETE")
print("=" * 100)
