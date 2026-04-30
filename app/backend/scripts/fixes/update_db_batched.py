#!/usr/bin/env python3
"""
Update database in smaller batches to avoid timeout
"""

import os
from pymongo import MongoClient, UpdateOne
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')

print("=" * 80)
print("UPDATE DATABASE WITH LOCAL IMAGE PATHS (BATCHED)")
print("=" * 80)

# Get downloaded images
downloaded_images = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
print(f"\n📂 {len(downloaded_images):,} images available locally")

# Process in batches
batch_size = 2000
skip = 0
total_updated = 0

while True:
    products = list(db.products.find({
        '$or': [
            {'primary_image': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}},
            {'images': {'$elemMatch': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}}}
        ]
    }, {
        'product_id': 1,
        'primary_image': 1,
        'images': 1
    }).skip(skip).limit(batch_size))
    
    if not products:
        break
    
    bulk_ops = []
    
    for product in products:
        updates = {}
        
        # Update primary_image
        primary = product.get('primary_image', '')
        if primary and 'erp.ihgind.com' in primary:
            filename = Path(urlparse(primary).path).name
            if filename in downloaded_images:
                updates['primary_image'] = f"/product-images/{filename}"
                updates['display_image'] = f"/product-images/{filename}"
        
        # Update images array
        images = product.get('images', [])
        if images:
            new_images = []
            for img in images:
                if img and 'erp.ihgind.com' in img:
                    filename = Path(urlparse(img).path).name
                    if filename in downloaded_images:
                        new_images.append(f"/product-images/{filename}")
                    else:
                        new_images.append(img)
                else:
                    new_images.append(img)
            updates['images'] = new_images
        
        if updates:
            updates['updated_at'] = datetime.now(timezone.utc)
            bulk_ops.append(UpdateOne(
                {'product_id': product['product_id']},
                {'$set': updates}
            ))
    
    if bulk_ops:
        result = db.products.bulk_write(bulk_ops, ordered=False)
        total_updated += result.modified_count
        print(f"   Batch: Updated {result.modified_count:,} products")
    
    skip += batch_size

print(f"\n✅ Total updated: {total_updated:,} products")

# Verify
local_count = db.products.count_documents({
    'primary_image': {'$regex': '^/product-images/'}
})

print(f"📊 Products using local images: {local_count:,}")

print("\n" + "=" * 80)
