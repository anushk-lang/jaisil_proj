"""
AI-Powered Duplicate Image Detection
Uses perceptual hashing to detect duplicate images even if filenames differ
Helps optimize storage and ensures variants share images when appropriate
"""

from pathlib import Path
from PIL import Image
import imagehash
from collections import defaultdict
from pymongo import MongoClient
import json

IMAGE_DIR = Path('/app/frontend/public/product-images')

print("="*80)
print("DUPLICATE IMAGE DETECTION")
print("="*80)

# Calculate perceptual hash for all images
print("\n🔍 Analyzing images (this may take a few minutes)...")
image_hashes = {}
hash_to_files = defaultdict(list)
processed = 0
errors = 0

for img_path in IMAGE_DIR.glob('*'):
    if img_path.suffix.lower() not in ['.jpg', '.jpeg', '.png', '.webp']:
        continue
    
    try:
        with Image.open(img_path) as img:
            # Calculate perceptual hash (similar images have similar hashes)
            phash = str(imagehash.phash(img))
            
            image_hashes[img_path.name] = phash
            hash_to_files[phash].append(img_path.name)
            
            processed += 1
            if processed % 500 == 0:
                print(f"  Processed {processed} images...")
    
    except Exception as e:
        errors += 1

print(f"\n✅ Processed {processed} images ({errors} errors)")

# Find duplicates
duplicates = {hash: files for hash, files in hash_to_files.items() if len(files) > 1}

print(f"\n{'='*80}")
print(f"DUPLICATE DETECTION RESULTS")
print(f"{'='*80}")
print(f"Unique images: {len(hash_to_files)}")
print(f"Duplicate groups: {len(duplicates)}")

total_duplicates = sum(len(files) - 1 for files in duplicates.values())
print(f"Duplicate files: {total_duplicates}")

# Show samples
print(f"\n📋 Sample duplicate groups (first 20):")
for i, (hash, files) in enumerate(list(duplicates.items())[:20], 1):
    print(f"\n{i}. Hash {hash} - {len(files)} identical images:")
    for f in files[:5]:
        print(f"     • {f}")
    if len(files) > 5:
        print(f"     ... and {len(files) - 5} more")

# Calculate storage savings
print(f"\n{'='*80}")
print("STORAGE OPTIMIZATION")
print(f"{'='*80}")

# Calculate average file size
sample_size = 0
sample_count = 0
for img_path in list(IMAGE_DIR.glob('*.jpg'))[:100]:
    sample_size += img_path.stat().st_size
    sample_count += 1

avg_size = sample_size / sample_count if sample_count > 0 else 100000  # ~100KB default
estimated_savings = (total_duplicates * avg_size) / (1024 * 1024)  # MB

print(f"Estimated storage savings: {estimated_savings:.1f} MB")

# Save duplicate report
report = {
    'total_images': processed,
    'unique_images': len(hash_to_files),
    'duplicate_groups': len(duplicates),
    'total_duplicates': total_duplicates,
    'storage_savings_mb': round(estimated_savings, 2),
    'duplicate_map': {hash: files for hash, files in list(duplicates.items())[:100]}  # Save first 100
}

with open('/tmp/duplicate_images_report.json', 'w') as f:
    json.dump(report, f, indent=2)

print(f"\n✅ Report saved to: /tmp/duplicate_images_report.json")

print(f"\n{'='*80}")
print("RECOMMENDATION:")
print("="*80)
print("• Keep ONE file per duplicate group (the shortest filename)")
print("• Update all products using duplicates to point to the canonical file")
print("• Delete duplicate files to save storage")
print(f"• This would save ~{estimated_savings:.1f} MB of storage")

# Check if variants are using the same image unnecessarily
print(f"\n{'='*80}")
print("VARIANT IMAGE ANALYSIS:")
print("="*80)

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

# Find products with variants that might be using duplicate images
variants_same_image = list(db.products.aggregate([
    {
        '$match': {
            'variant_of': {'$ne': None, '$exists': True},
            'primary_image': {'$ne': '/product-images/placeholder-product.jpg'}
        }
    },
    {
        '$lookup': {
            'from': 'products',
            'localField': 'variant_of',
            'foreignField': 'base_code',
            'as': 'parent'
        }
    },
    {
        '$match': {
            'parent': {'$ne': []},
            '$expr': {'$eq': ['$primary_image', {'$arrayElemAt': ['$parent.primary_image', 0]}]}
        }
    },
    {'$limit': 10}
]))

print(f"Variants using same image as parent: {len(variants_same_image)}")
if variants_same_image:
    print("Sample:")
    for v in variants_same_image[:5]:
        print(f"  • {v.get('name', 'N/A')[:50]} → same as parent")

print(f"\n✅ Duplicate detection complete!")
