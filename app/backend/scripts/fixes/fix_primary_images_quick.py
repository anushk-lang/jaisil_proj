#!/usr/bin/env python3
"""
Quick primary_image fix - Process in manageable chunks
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("QUICK PRIMARY IMAGE FIX")
print("=" * 70)

# Update using MongoDB's aggregation pipeline directly
result = db.products.update_many(
    {
        'is_accessory': {'$ne': True},
        'images.0': {'$exists': True},  # Has at least one image in array
        '$or': [
            {'primary_image': {'$exists': False}},
            {'primary_image': None},
            {'primary_image': ''}
        ]
    },
    [
        {
            '$set': {
                'primary_image': {'$arrayElemAt': ['$images', 0]},
                'updated_at': datetime.now(timezone.utc)
            }
        }
    ]
)

print(f"✅ Updated {result.modified_count:,} products")

# Verify
final = db.products.count_documents({
    'is_accessory': {'$ne': True},
    'primary_image': {'$exists': True, '$ne': None, '$ne': ''}
})

total = db.products.count_documents({'is_accessory': {'$ne': True}})

print(f"\n📊 Products with primary_image: {final:,} / {total:,} ({final/total*100:.1f}%)")
print("=" * 70)
