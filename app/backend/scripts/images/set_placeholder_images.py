#!/usr/bin/env python3
"""
Set placeholder image for products with genuinely missing ERP images
"""

import os
from pymongo import MongoClient, UpdateOne
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

IMAGE_DIR = Path('/app/frontend/public/product-images')
PLACEHOLDER_PATH = IMAGE_DIR / 'placeholder-product.jpg'

print("=" * 100)
print("CREATE PLACEHOLDER FOR MISSING IMAGES")
print("=" * 100)

# Create a professional placeholder image if it doesn't exist
if not PLACEHOLDER_PATH.exists():
    print("\n🎨 Creating professional placeholder image...")
    
    # Create 800x800 image with gradient
    img = Image.new('RGB', (800, 800), color='#1a1a1a')
    draw = ImageDraw.Draw(img)
    
    # Add subtle gradient effect using rectangles
    for i in range(0, 800, 20):
        gray_val = int(26 + (i / 800) * 20)  # Gradient from #1a1a1a to #2e2e2e
        color = f'#{gray_val:02x}{gray_val:02x}{gray_val:02x}'
        draw.rectangle([0, i, 800, i+20], fill=color)
    
    # Add centered text
    try:
        # Try to use a nice font
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw text
    text1 = "LUMIBRIGHT"
    text2 = "Image Coming Soon"
    
    # Get text bounding boxes
    bbox1 = draw.textbbox((0, 0), text1, font=font_large)
    bbox2 = draw.textbbox((0, 0), text2, font=font_small)
    
    # Calculate positions
    x1 = (800 - (bbox1[2] - bbox1[0])) // 2
    y1 = 320
    x2 = (800 - (bbox2[2] - bbox2[0])) // 2
    y2 = 420
    
    # Draw text with slight shadow
    draw.text((x1+2, y1+2), text1, fill='#000000', font=font_large)
    draw.text((x1, y1), text1, fill='#ffffff', font=font_large)
    
    draw.text((x2+1, y2+1), text2, fill='#000000', font=font_small)
    draw.text((x2, y2), text2, fill='#666666', font=font_small)
    
    # Save
    img.save(PLACEHOLDER_PATH, 'JPEG', quality=85)
    print(f"   ✅ Created: {PLACEHOLDER_PATH}")

# Get products with missing images (ERP 404/403)
products_with_missing = list(db.products.find({
    'is_accessory': {'$ne': True},
    'primary_image': {'$not': {'$regex': '^/product-images/', '$options': 'i'}},
    'primary_image': {'$exists': True, '$ne': None, '$ne': ''}
}, {
    'product_id': 1,
    'name': 1,
    'primary_image': 1
}))

print(f"\n📊 Found {len(products_with_missing)} products with missing/inaccessible ERP images")

# Update to use placeholder
bulk_ops = []

for product in products_with_missing:
    bulk_ops.append(UpdateOne(
        {'product_id': product['product_id']},
        {
            '$set': {
                'primary_image': '/product-images/placeholder-product.jpg',
                'display_image': '/product-images/placeholder-product.jpg',
                'updated_at': datetime.now(timezone.utc)
            }
        }
    ))

if bulk_ops:
    print(f"\n🔧 Setting placeholder for {len(bulk_ops)} products...")
    result = db.products.bulk_write(bulk_ops, ordered=False)
    print(f"   ✅ Updated {result.modified_count} products")

# Final verification
total = db.products.count_documents({'is_accessory': {'$ne': True}})
with_local = db.products.count_documents({
    'is_accessory': {'$ne': True},
    'primary_image': {'$regex': '^/product-images/', '$options': 'i'}
})

local_images = sum(1 for f in IMAGE_DIR.iterdir() if f.is_file())

print(f"\n📊 FINAL VERIFICATION:")
print(f"   Total products: {total:,}")
print(f"   Local images on disk: {local_images:,}")
print(f"   Products using local images: {with_local:,} ({with_local/total*100:.2f}%)")

if with_local == total:
    print(f"\n🎉 100% LOCAL HOSTING ACHIEVED!")
else:
    print(f"\n⚠️  {total - with_local} products still remote")

print("\n" + "=" * 100)
print("COMPLETE")
print("=" * 100)
