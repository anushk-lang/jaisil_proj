#!/usr/bin/env python3
"""
Update database to use local images where available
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

print("=" * 100)
print("UPDATE DATABASE WITH LOCAL IMAGE PATHS")
print("=" * 100)

# Get list of downloaded images
downloaded_images = set(f.name for f in IMAGE_DIR.iterdir() if f.is_file())
print(f"\n📂 Found {len(downloaded_images):,} images in {IMAGE_DIR}")

# Get all products with ERP images
products = list(db.products.find({
    '$or': [
        {'primary_image': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}},
        {'images': {'$elemMatch': {'$regex': '^https://erp.ihgind.com', '$options': 'i'}}}
    ]
}, {
    'product_id': 1,
    'primary_image': 1,
    'images': 1,
    'display_image': 1
}))

print(f"📊 Found {len(products):,} products with ERP images")

# Prepare updates
bulk_ops = []
updated_count = 0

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
                    new_images.append(img)  # Keep ERP URL if not downloaded
            else:
                new_images.append(img)
        
        updates['images'] = new_images
    
    if updates:
        updates['updated_at'] = datetime.now(timezone.utc)
        bulk_ops.append(UpdateOne(
            {'product_id': product['product_id']},
            {'$set': updates}
        ))
        updated_count += 1

print(f"\n✅ Prepared updates for {updated_count:,} products")

# Execute bulk update
if bulk_ops:
    print(f"\n🔧 Executing bulk update...")
    result = db.products.bulk_write(bulk_ops, ordered=False)
    print(f"✅ Updated {result.modified_count:,} products in database")

# Verify
local_images_count = db.products.count_documents({
    'primary_image': {'$regex': '^/product-images/', '$options': 'i'}
})

print(f"\n📊 Products now using local images: {local_images_count:,}")

print("\n" + "=" * 100)
print("DATABASE UPDATE COMPLETE")
print("=" * 100)
