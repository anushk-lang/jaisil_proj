"""
Categorize LUMI-FLEX products into proper flex sub-categories
Based on product characteristics: COB vs SMD, RGB vs Single Color, Neon vs Strip
"""

from pymongo import MongoClient
from datetime import datetime, timezone
import re

client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

def categorize_flex_product(product):
    """Determine the correct flex category for a product"""
    name = (product.get('name') or '').upper()
    category = (product.get('category') or '').upper()
    series = (product.get('series') or '').upper()
    description = (product.get('description') or '').upper()
    sku = (product.get('sku') or '').upper()
    
    # Combine all text fields for analysis
    all_text = f"{name} {category} {series} {description} {sku}"
    
    # 1. Check if it's NEON FLEX (vs regular strip)
    is_neon = any(x in all_text for x in ['NEON FLEX', 'NEON', 'SILICONE TUBE', 'SILICONE NEON'])
    
    # 2. Check if it's RGB/DMX/Color-changing
    is_rgb = any(x in all_text for x in ['RGB', 'RGBW', 'COLOR CHANGING', 'MULTI COLOR', 'COLOUR CHANGING'])
    is_dmx = 'DMX' in all_text
    
    # 3. Check if it's COB type
    is_cob = any(x in all_text for x in ['COB', 'CHIP ON BOARD'])
    
    # 4. Check for special types
    is_wall_washer = 'WALL WASHER' in all_text
    is_flexible_light = 'FLEXIBLE LED LIGHT' in all_text or 'FLEX LIGHT' in all_text
    
    # Categorization logic
    if is_neon:
        if is_dmx:
            return 'dmx-neon-flex', 'DMX NEON FLEX'
        elif is_rgb:
            return 'rgb-neon-flex', 'RGB NEON FLEX'
        else:
            return 'single-color-flex-neon', 'SINGLE COLOR FLEX NEON'
    
    elif is_flexible_light:
        return 'flexible-led-light', 'FLEXIBLE LED LIGHT'
    
    elif is_wall_washer:
        return 'wall-washer-strip', 'WALL WASHER STRIP'
    
    elif is_cob:
        return 'cob-strip-light', 'COB STRIP LIGHT'
    
    elif is_rgb:
        return 'rgb-flex-strip', 'RGB FLEX STRIP'
    
    else:
        # Default: Single color LED strip
        return 'single-color-flex-strip', 'SINGLE COLOR FLEX STRIP'


print("="*80)
print("CATEGORIZING LUMI-FLEX PRODUCTS")
print("="*80)

# Get all lumi-flex products
products = list(db.products.find({'collection_slug': 'lumi-flex'}))
print(f"\nAnalyzing {len(products)} products...")

# Categorize each
category_counts = {}
updates = []

for product in products:
    slug, name = categorize_flex_product(product)
    
    category_counts[slug] = category_counts.get(slug, 0) + 1
    
    updates.append({
        'product_id': product['product_id'],
        'slug': slug,
        'name': name
    })

print(f"\n{'='*80}")
print("PROPOSED CATEGORIZATION:")
print("="*80)
for slug, count in sorted(category_counts.items(), key=lambda x: -x[1]):
    print(f"  {slug:<35} {count:>4} products")

# Show samples for each category
print(f"\n{'='*80}")
print("SAMPLE PRODUCTS PER CATEGORY:")
print("="*80)

for target_slug in sorted(set(u['slug'] for u in updates)):
    samples = [u for u in updates if u['slug'] == target_slug][:3]
    print(f"\n{target_slug.upper()} ({len([u for u in updates if u['slug'] == target_slug])} products):")
    for s in samples:
        p = next(pr for pr in products if pr['product_id'] == s['product_id'])
        print(f"  • {p.get('name', 'N/A')[:60]}")

print(f"\n{'='*80}")
response = input("\nApply categorization to database? (yes/no): ").strip().lower()

if response != 'yes':
    print("❌ Aborted")
    exit(0)

# Apply updates
print("\nApplying categorization...")
for update in updates:
    db.products.update_one(
        {'product_id': update['product_id']},
        {
            '$set': {
                'flex_category_slug': update['slug'],
                'flex_category_name': update['name'],
                'updated_at': datetime.now(timezone.utc).isoformat()
            }
        }
    )

print(f"✅ Updated {len(updates)} products")

# Verify
print(f"\n{'='*80}")
print("POST-UPDATE VERIFICATION:")
print("="*80)

final_cats = list(db.products.aggregate([
    {'$match': {'collection_slug': 'lumi-flex'}},
    {'$group': {'_id': '$flex_category_slug', 'count': {'$sum': 1}}},
    {'$sort': {'count': -1}}
]))

for cat in final_cats:
    slug = cat['_id'] or 'uncategorized'
    count = cat['count']
    print(f"  {slug:<35} {count:>4} products")

print(f"\n✅ Categorization complete!")
