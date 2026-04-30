"""
Add tronix_category field to all LUMI TRONIX products for proper categorization
"""
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

def get_tronix_category(product):
    """Determine proper LUMI TRONIX category"""
    name = product.get('name', '').upper()
    base_code = product.get('base_code', '').upper()
    category = product.get('category', '').upper()
    
    # LED MODULES
    if 'MODULE' in category or 'MODULE' in name:
        return {
            'slug': 'led-module',
            'name': 'LED MODULE'
        }
    
    # CONTROLLERS
    if 'CONTROL' in category or 'CONTROLLER' in name or 'RGB' in name or 'DMX' in name or 'TIMER' in category:
        return {
            'slug': 'controller',
            'name': 'CONTROLLER'
        }
    
    # LANDSCAPING TRANSFORMER
    if 'LANDSCAPE' in name or 'TRANSFORMER' in name or 'TRANSFORMER' in category:
        return {
            'slug': 'landscaping-transformer',
            'name': 'LANDSCAPING TRANSFORMER'
        }
    
    # LED DRIVERS - determine CV/CC and dimmable
    if 'DRIVER' in category or 'DRIVER' in name:
        is_cv = 'CONSTANT VOLTAGE' in name or bool(re.search(r'LT\d+V\d', base_code))
        is_cc = 'CONSTANT CURRENT' in name or bool(re.search(r'LT\d+C\d', base_code))
        is_dimmable = any(kw in name for kw in ['DIMMABLE', 'DIM', 'TRIAC', 'DALI', 'PUSH', '0-10V', '1-10V', 'PWM'])
        
        if is_cv:
            if is_dimmable:
                return {'slug': 'cv-dimmable', 'name': 'CV DIMMABLE'}
            else:
                return {'slug': 'cv-drivers', 'name': 'CV DRIVERS'}
        elif is_cc:
            if is_dimmable:
                return {'slug': 'cc-dimmable', 'name': 'CC DIMMABLE'}
            else:
                return {'slug': 'cc-drivers', 'name': 'CC DRIVERS'}
    
    # Default
    return {'slug': 'cv-drivers', 'name': 'CV DRIVERS'}

# Update all LUMI TRONIX products
products = list(db.products.find({'collection_slug': 'lumi-tronix'}))

print(f'Updating {len(products)} LUMI TRONIX products...\n')

category_counts = {}
updated = 0

for p in products:
    tronix_cat = get_tronix_category(p)
    
    # Update the product
    result = db.products.update_one(
        {'_id': p['_id']},
        {
            '$set': {
                'tronix_category_slug': tronix_cat['slug'],
                'tronix_category_name': tronix_cat['name']
            }
        }
    )
    
    if result.modified_count > 0:
        updated += 1
    
    # Count
    cat_slug = tronix_cat['slug']
    category_counts[cat_slug] = category_counts.get(cat_slug, 0) + 1

print(f'✓ Updated {updated} products\n')
print('Final LUMI TRONIX Categories:')
for slug, count in sorted(category_counts.items()):
    print(f'  {slug}: {count} products')

print(f'\nTotal: {sum(category_counts.values())} products')
