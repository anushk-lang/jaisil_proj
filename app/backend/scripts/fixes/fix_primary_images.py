#!/usr/bin/env python3
"""
Fix missing primary_image fields by setting first image from images array
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

DRY_RUN = False

print("=" * 100)
print(f"PRIMARY IMAGE FIX - {'DRY RUN' if DRY_RUN else 'EXECUTION'}")
print("=" * 100)

# Find products with images array but no primary_image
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
    'name': 1,
    'images': 1
}))

print(f"\n📊 Found {len(products_to_fix):,} products with images array but no primary_image")

# Fix them
fixed_count = 0
for product in products_to_fix:
    images = product.get('images', [])
    if images and len(images) > 0:
        # Use first image as primary
        primary_img = images[0]
        
        if DRY_RUN:
            if fixed_count < 5:
                print(f"  [DRY RUN] Would set primary_image for: {product['name'][:60]}")
                print(f"            {primary_img[:70]}")
        else:
            db.products.update_one(
                {'product_id': product['product_id']},
                {
                    '$set': {
                        'primary_image': primary_img,
                        'updated_at': datetime.now(timezone.utc)
                    }
                }
            )
        fixed_count += 1

print(f"\n✅ Fixed {fixed_count:,} products")

# Summary
print("\n" + "=" * 100)
print("SUMMARY")
print("=" * 100)

print(f"\n🎯 Primary Image Assignment:")
print(f"   - Products fixed: {fixed_count:,} {'(would be fixed)' if DRY_RUN else '(fixed)'}")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE")
else:
    print("\n✅ EXECUTED")

print("=" * 100)
