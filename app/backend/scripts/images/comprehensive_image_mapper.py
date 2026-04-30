"""
Comprehensive Image Mapper - Maps ALL products to existing local images
Handles multiple filename patterns and case-insensitive matching
"""

from pymongo import MongoClient
from pathlib import Path
from datetime import datetime, timezone
import re

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')

print("="*80)
print("COMPREHENSIVE IMAGE MAPPING")
print("="*80)

# Index ALL image files with multiple lookup patterns
print("\n📁 Indexing image files...")
image_lookup = {}

for img_file in IMAGE_DIR.glob('*'):
    if img_file.is_file() and img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp', '.gif']:
        filename = img_file.name
        filename_lower = filename.lower()
        base_name = img_file.stem.lower()
        
        # Store multiple patterns for lookup
        image_lookup[filename_lower] = filename
        image_lookup[base_name] = filename
        
        # Remove common prefixes/suffixes for better matching
        cleaned = re.sub(r'_\d+$|_1$', '', base_name)
        image_lookup[cleaned] = filename

print(f"✅ Indexed {len(image_lookup)} lookup patterns from {len(list(IMAGE_DIR.glob('*')))} files")

# Get ALL products with placeholders or remote URLs
print("\n📦 Loading products needing images...")
products = list(db.products.find(
    {
        '$or': [
            {'primary_image': '/product-images/placeholder-product.jpg'},
            {'primary_image': {'$regex': '^https?://', '$options': 'i'}},
            {'primary_image': {'$exists': False}},
            {'primary_image': None}
        ]
    },
    {'product_id': 1, 'base_code': 1, 'sku': 1, 'name': 1}
))

print(f"✅ Found {len(products)} products needing image mapping")

# Match products to images
matches = []

for p in products:
    base_code = (p.get('base_code') or '').strip()
    sku = (p.get('sku') or '').strip()
    
    if not base_code and not sku:
        continue
    
    # Try multiple search patterns (case-insensitive)
    search_patterns = [
        base_code.lower(),
        sku.lower(),
        f"{base_code.lower()}_1",
        f"{sku.lower()}_1",
        base_code.lower().replace('-', '').replace('.', ''),
        sku.lower().replace('-', '').replace('.', ''),
    ]
    
    matched_filename = None
    for pattern in search_patterns:
        if pattern in image_lookup:
            matched_filename = image_lookup[pattern]
            break
    
    if matched_filename:
        matches.append({
            'product_id': p['product_id'],
            'filename': matched_filename,
            'name': p.get('name', 'N/A')[:50]
        })

print(f"\n✅ Successfully matched {len(matches)} products to images")

# Show samples from different collections
sample_by_name = {}
for m in matches[:100]:
    first_word = m['name'].split()[0] if m['name'] else 'UNKNOWN'
    if first_word not in sample_by_name:
        sample_by_name[first_word] = m

print(f"\nSample matches (diverse products):")
for i, (word, m) in enumerate(list(sample_by_name.items())[:15], 1):
    print(f"  {i:2}. {m['name']:<50} → {m['filename']}")

print(f"\n{'='*80}")
print(f"Ready to update {len(matches)} products")
print("="*80)

response = input("\nProceed with mapping? (yes/no): ").strip().lower()

if response != 'yes':
    print("❌ Aborted")
    exit(0)

# Update database in batches
print("\n🔄 Updating database...")
BATCH_SIZE = 1000

for i in range(0, len(matches), BATCH_SIZE):
    batch = matches[i:i+BATCH_SIZE]
    
    for match in batch:
        db.products.update_one(
            {'product_id': match['product_id']},
            {
                '$set': {
                    'primary_image': f"/product-images/{match['filename']}",
                    'image_url': f"/product-images/{match['filename']}",
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }
            }
        )
    
    print(f"  ✓ Batch {i//BATCH_SIZE + 1}: {len(batch)} products updated")

print(f"\n✅ Total updated: {len(matches)} products")

# Final verification
has_images = db.products.count_documents({
    'primary_image': {'$regex': '^/product-images/'},
    'primary_image': {'$ne': '/product-images/placeholder-product.jpg'}
})

placeholders = db.products.count_documents({
    'primary_image': '/product-images/placeholder-product.jpg'
})

print(f"\n{'='*80}")
print("FINAL IMAGE STATUS:")
print(f"  ✅ Products with images: {has_images:,}")
print(f"  🖼️  Products with placeholders: {placeholders:,}")
print(f"  📊 Coverage: {(has_images / (has_images + placeholders) * 100):.1f}%")
print("="*80)
