"""
Create LUMI FLEX Category Structure
Based on lumibright.co.uk/lumi-flex.html

Since the database currently lacks LED strip products, we'll:
1. Create the proper category structure
2. Generate AI images for each category
3. Categorize existing LUMI FLEX products (profiles, diffusers, etc.) as accessories
"""
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

# Target categories from website
FLEX_CATEGORIES = {
    'single-color-flex-strip': 'SINGLE COLOR FLEX STRIP',
    'cob-strip-light': 'COB STRIP LIGHT',
    'rgb-flex-strip': 'RGB FLEX STRIP',
    'single-color-flex-neon': 'SINGLE COLOR FLEX NEON',
    'rgb-neon-flex': 'RGB NEON FLEX',
    'dmx-neon-flex': 'DMX NEON FLEX',
    'flexible-led-light': 'FLEXIBLE LED LIGHT'
}

def categorize_flex_product(product):
    """Categorize LUMI FLEX product into proper type"""
    name = product.get('name', '').upper()
    category = product.get('category', '').upper()
    base_code = product.get('base_code', '').upper()
    
    # NEON FLEX products
    if 'NEON' in name or 'NEON' in category:
        if 'DMX' in name:
            return 'dmx-neon-flex'
        elif 'RGB' in name:
            return 'rgb-neon-flex'
        else:
            return 'single-color-flex-neon'
    
    # COB Strip
    if 'COB' in name or 'COB' in category:
        return 'cob-strip-light'
    
    # RGB Strip
    if 'RGB' in name and ('STRIP' in name or 'FLEX' in category):
        return 'rgb-flex-strip'
    
    # SMD/Single Color Strip
    if 'SMD' in name or 'STRIP' in name or 'SINGLE COLOR' in name:
        return 'single-color-flex-strip'
    
    # Generic flex/flexible light
    if 'FLEXIBLE' in name or 'FLEX' in category:
        return 'flexible-led-light'
    
    # Profiles, diffusers, accessories - keep as is but mark differently
    # These aren't main FLEX products but accessories for LUMI SYS
    return None  # Will skip setting flex_category for pure accessories

# Get all LUMI FLEX products
products = list(db.products.find({'collection_slug': 'lumi-flex'}))

print(f'Processing {len(products)} LUMI FLEX products...\n')

category_counts = {}
updated = 0
skipped_accessories = 0

for p in products:
    flex_cat = categorize_flex_product(p)
    
    if flex_cat:
        # Update with flex category
        result = db.products.update_one(
            {'_id': p['_id']},
            {
                '$set': {
                    'flex_category_slug': flex_cat,
                    'flex_category_name': FLEX_CATEGORIES[flex_cat],
                    'is_accessory': False  # These are primary FLEX products
                }
            }
        )
        
        if result.modified_count > 0:
            updated += 1
        
        category_counts[flex_cat] = category_counts.get(flex_cat, 0) + 1
    else:
        # These are accessories (profiles, diffusers)
        skipped_accessories += 1

print(f'✓ Updated {updated} products with FLEX categories')
print(f'✓ Skipped {skipped_accessories} accessories (profiles, diffusers)\n')

print('LUMI FLEX Product Type Breakdown:')
for slug, name in FLEX_CATEGORIES.items():
    count = category_counts.get(slug, 0)
    print(f'  {name}: {count} products')

print(f'\n✓ Total categorized: {sum(category_counts.values())} products')
print(f'✓ Accessories (not categorized): {skipped_accessories}')
