"""
Map existing local images to products with placeholders
Matches by base_code, SKU, and name patterns
"""

from pymongo import MongoClient
from pathlib import Path
from datetime import datetime, timezone
import re

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')

print("="*80)
print("INTELLIGENT IMAGE MAPPING")
print("="*80)

# Get all available image files
all_images = {}
for img_file in IMAGE_DIR.glob('*'):
    if img_file.is_file() and img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp']:
        # Store both exact and normalized names
        all_images[img_file.name.lower()] = img_file.name
        # Also store without extension
        base_name = img_file.stem.lower()
        all_images[base_name] = img_file.name

print(f"✓ Indexed {len(all_images)} image files")

# Get products with placeholders
products = list(db.products.find(
    {'primary_image': '/product-images/placeholder-product.jpg'},
    {'product_id': 1, 'base_code': 1, 'sku': 1, 'name': 1, 'collection_slug': 1}
).limit(1000))

print(f"✓ Found {len(products)} products with placeholders")

matched = 0
updated_products = []

for p in products:
    base_code = (p.get('base_code') or '').lower().strip()
    sku = (p.get('sku') or '').lower().strip()
    
    if not base_code and not sku:
        continue
    
    # Try different filename patterns
    search_patterns = [
        base_code,
        f"{base_code}.jpg",
        f"{base_code}_1",
        f"{base_code}_1.jpg",
        sku,
        f"{sku}.jpg",
        f"{sku}_1.jpg",
    ]
    
    matched_filename = None
    for pattern in search_patterns:
        if pattern in all_images:
            matched_filename = all_images[pattern]
            break
    
    if matched_filename:
        matched += 1
        updated_products.append({
            'product_id': p['product_id'],
            'filename': matched_filename,
            'name': p.get('name', 'N/A')[:50]
        })

print(f"\n✅ Matched {matched} products to existing images")

# Show samples
print(f"\nSample matches:")
for up in updated_products[:10]:
    print(f"  • {up['name']:<50} → {up['filename']}")

print(f"\n{'='*80}")
response = input(f"Update {matched} products with matched images? (yes/no): ").strip().lower()

if response != 'yes':
    print("❌ Aborted")
    exit(0)

# Apply updates
print("\nUpdating database...")
for up in updated_products:
    db.products.update_one(
        {'product_id': up['product_id']},
        {
            '$set': {
                'primary_image': f"/product-images/{up['filename']}",
                'image_url': f"/product-images/{up['filename']}",
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
        }
    )

print(f"\n✅ Updated {len(updated_products)} products with real images")

# Final stats
remaining_placeholders = db.products.count_documents({'primary_image': '/product-images/placeholder-product.jpg'})
has_images = db.products.count_documents({
    'primary_image': {'$regex': '^/product-images/'},
    'primary_image': {'$ne': '/product-images/placeholder-product.jpg'}
})

print(f"\n{'='*80}")
print(f"FINAL IMAGE STATUS:")
print(f"  ✅ Products with images: {has_images}")
print(f"  🖼️  Products with placeholders: {remaining_placeholders}")
print("="*80)
