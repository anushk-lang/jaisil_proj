"""
Analyze and Create Proper LUMI TRONIX Category Structure
Based on lumibright.co.uk/lumi-tronix.html
"""
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
client = MongoClient(os.getenv('MONGO_URL'))
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

# Target categories from website
TARGET_CATEGORIES = {
    'cv-drivers': 'CV DRIVERS',
    'cv-dimmable': 'CV DIMMABLE',
    'cc-drivers': 'CC DRIVERS',
    'cc-dimmable': 'CC DIMMABLE',
    'controller': 'CONTROLLER',
    'led-module': 'LED MODULE',
    'landscaping-transformer': 'LANDSCAPING TRANSFORMER'
}

def categorize_tronix_product(product):
    """Determine proper LUMI TRONIX category for a product"""
    name = product.get('name', '').upper()
    base_code = product.get('base_code', '').upper()
    category = product.get('category', '').upper()
    
    # LED MODULES
    if 'MODULE' in category or 'MODULE' in name:
        return 'led-module'
    
    # CONTROLLERS
    if 'CONTROL' in category or 'CONTROLLER' in name or 'RGB' in name or 'DMX' in name:
        return 'controller'
    
    # LANDSCAPING TRANSFORMER
    if 'LANDSCAPE' in name or 'TRANSFORMER' in name or 'OUTDOOR' in category:
        return 'landscaping-transformer'
    
    # LED DRIVERS - need to determine CV/CC and dimmable
    if 'DRIVER' in category or 'DRIVER' in name:
        is_cv = 'CONSTANT VOLTAGE' in name or bool(re.search(r'LT\d+V\d', base_code))
        is_cc = 'CONSTANT CURRENT' in name or bool(re.search(r'LT\d+C\d', base_code))
        is_dimmable = any(keyword in name for keyword in ['DIMMABLE', 'DIM', 'TRIAC', 'DALI', 'PUSH', '0-10V', '1-10V'])
        
        if is_cv:
            return 'cv-dimmable' if is_dimmable else 'cv-drivers'
        elif is_cc:
            return 'cc-dimmable' if is_dimmable else 'cc-drivers'
        else:
            # Default CV if unclear
            return 'cv-dimmable' if is_dimmable else 'cv-drivers'
    
    # Default to CV DRIVERS
    return 'cv-drivers'

# Analyze all LUMI TRONIX products
products = list(db.products.find({'collection_slug': 'lumi-tronix'}, {'name': 1, 'base_code': 1, 'category': 1}))

categorization = {slug: [] for slug in TARGET_CATEGORIES.keys()}

for p in products:
    cat_slug = categorize_tronix_product(p)
    categorization[cat_slug].append(p)

print('LUMI TRONIX Categorization Analysis:\n')
for slug, name in TARGET_CATEGORIES.items():
    count = len(categorization[slug])
    print(f'{name}: {count} products')
    if count > 0 and count <= 3:
        for p in categorization[slug]:
            print(f'  - {p.get("base_code")}: {p.get("name", "")[:60]}')

print(f'\nTotal: {len(products)} products')

# Show some samples from each category
print('\n---\nCategory Samples:')
for slug, name in list(TARGET_CATEGORIES.items())[:3]:
    if categorization[slug]:
        print(f'\n{name}:')
        for p in categorization[slug][:2]:
            print(f'  {p.get("base_code")}: {p.get("name", "")[:80]}')
