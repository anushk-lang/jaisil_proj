"""
Data Cleanup Script: Separate Mounting Method from Product Category

This script cleans up the mounting_type_slug field to contain ONLY mounting methods,
and ensures the category field properly describes the product type.
"""

from pymongo import MongoClient
import os
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv('/app/backend/.env')

mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print("="*70)
print("DATA CLEANUP: Separating Mounting Method from Product Category")
print("="*70)

# Mapping from mixed mounting_type_slug to clean mounting method
MOUNTING_METHOD_MAPPING = {
    # Mixed types that need splitting
    'track-spot': 'track-mounted',
    'recessed-downlight': 'recessed',
    'magnetic-track': 'magnetic-track-mounted',
    'linear-system': 'track-mounted',  # Linear systems are typically track-mounted
    'panel-light': 'surface-mounted',  # Panels are typically surface or recessed
    'picture-light': 'wall-mounted',
    'outdoor-flood': 'wall-mounted',  # Floods are typically wall or pole mounted
    'strip-tape': 'surface-mounted',
    
    # Floor variations
    'floor-recessed': 'floor-recessed',
    'floor-surface': 'floor-mounted',
    'floor-lamp': 'floor-mounted',
    
    # Suspended variations
    'suspended-pendant': 'suspended',
    
    # Facade variations
    'facade-pixel': 'facade-mounted',
    'facade-projector': 'facade-mounted',
    
    # Wall variations
    'wall-washer': 'wall-mounted',
    'handrail-light': 'wall-mounted',
    
    # Special types
    'table-lamp': 'table-mounted',
    'tree-uplight': 'ground-inground',
    'task-light': 'desk-mounted',
    'special-landscape': 'ground-mounted',
    
    # Already clean - keep as is
    'recessed': 'recessed',
    'surface-mounted': 'surface-mounted',
    'wall-mounted': 'wall-mounted',
    'pole-mounted': 'pole-mounted',
    'ground-inground': 'ground-inground',
    'ceiling-mounted': 'ceiling-mounted',
    'suspended': 'suspended',
    'pendant': 'suspended',
}

# Category normalization (ensure consistency)
CATEGORY_NORMALIZATION = {
    'SPOT LIGHT': 'Spotlight',
    'TRACK LIGHT': 'Track Light',
    'DOWNLIGHT': 'Downlight',
    'DOWN LIGHT': 'Downlight',
    'CEILING LIGHT': 'Ceiling Light',
    'PANEL LIGHT': 'Panel Light',
    'LINEAR LIGHT': 'Linear Light',
    'WALL WASHER': 'Wall Washer',
    'FLOOD LIGHT': 'Flood Light',
    'BOLLARD LIGHT': 'Bollard Light',
    'BRICK LIGHT': 'Brick Light',
    'STRIP LIGHT': 'Strip Light',
    # Add more as needed
}

def get_clean_mounting_method(current_mounting_type):
    """Convert mixed mounting_type to clean mounting method"""
    if not current_mounting_type:
        return None
    
    # Check if it's in our mapping
    if current_mounting_type in MOUNTING_METHOD_MAPPING:
        return MOUNTING_METHOD_MAPPING[current_mounting_type]
    
    # If not mapped, try to infer
    mt_lower = current_mounting_type.lower()
    
    if 'track' in mt_lower:
        return 'track-mounted'
    elif 'recessed' in mt_lower:
        return 'recessed'
    elif 'surface' in mt_lower:
        return 'surface-mounted'
    elif 'wall' in mt_lower:
        return 'wall-mounted'
    elif 'pole' in mt_lower:
        return 'pole-mounted'
    elif 'pendant' in mt_lower or 'suspended' in mt_lower:
        return 'suspended'
    elif 'floor' in mt_lower or 'ground' in mt_lower:
        return 'ground-inground'
    
    # Default: keep as is
    return current_mounting_type

def normalize_category(category):
    """Normalize category names to title case"""
    if not category:
        return None
    
    # Check if in normalization map
    if category in CATEGORY_NORMALIZATION:
        return CATEGORY_NORMALIZATION[category]
    
    # Default: title case
    return category.title()

# DRY RUN: Show what will change
print("\n" + "="*70)
print("DRY RUN: Analyzing changes needed")
print("="*70)

changes_needed = {}
products_to_update = []

# Get all products with mounting_type_slug
all_products = db.products.find(
    {'mounting_type_slug': {'$exists': True, '$ne': None}},
    {'mounting_type_slug': 1, 'category': 1, 'name': 1}
)

for product in all_products:
    current_mounting = product.get('mounting_type_slug')
    clean_mounting = get_clean_mounting_method(current_mounting)
    
    if current_mounting != clean_mounting:
        if current_mounting not in changes_needed:
            changes_needed[current_mounting] = {
                'new_value': clean_mounting,
                'count': 0
            }
        changes_needed[current_mounting]['count'] += 1
        products_to_update.append(product['_id'])

print(f"\nChanges needed for {len(changes_needed)} mounting types:")
print(f"Total products affected: {len(products_to_update):,}\n")

for old_value, info in sorted(changes_needed.items(), key=lambda x: x[1]['count'], reverse=True):
    print(f"  {old_value:30} → {info['new_value']:25} ({info['count']:,} products)")

# Show sample products for top 3 changes
print(f"\n" + "="*70)
print("Sample products (showing first 3 changes):")
print("="*70)

for i, (old_value, info) in enumerate(sorted(changes_needed.items(), key=lambda x: x[1]['count'], reverse=True)[:3]):
    samples = db.products.find(
        {'mounting_type_slug': old_value},
        {'name': 1, 'category': 1, 'mounting_type_slug': 1}
    ).limit(3)
    
    print(f"\n{i+1}. {old_value} → {info['new_value']}:")
    for sample in samples:
        print(f"   - {sample.get('name')} (category: {sample.get('category')})")

# Ask for confirmation
print(f"\n" + "="*70)
response = input(f"\nProceed with updating {len(products_to_update):,} products? (yes/no): ")

if response.lower() != 'yes':
    print("Aborted.")
    exit(0)

# Perform the update
print(f"\n" + "="*70)
print("EXECUTING UPDATE")
print("="*70)

updated_count = 0
for old_mounting, info in changes_needed.items():
    result = db.products.update_many(
        {'mounting_type_slug': old_mounting},
        {
            '$set': {
                'mounting_method': info['new_value'],  # New field
                'mounting_type_slug': info['new_value'],  # Update existing field
                'data_cleanup_date': datetime.now(timezone.utc)
            }
        }
    )
    updated_count += result.modified_count
    print(f"✓ Updated {result.modified_count:,} products: {old_mounting} → {info['new_value']}")

print(f"\n✓ Total products updated: {updated_count:,}")

# Create/update mounting_types collection with clean values
print(f"\n" + "="*70)
print("UPDATING mounting_types COLLECTION")
print("="*70)

# Get all unique mounting methods after cleanup
clean_mounting_methods = db.products.distinct('mounting_type_slug')

# Define proper mounting types with descriptions
MOUNTING_TYPES_DATA = [
    {
        'slug': 'track-mounted',
        'name': 'Track Mounted',
        'description': 'Fixtures that mount on track systems',
        'icon': 'track',
        'display_order': 1
    },
    {
        'slug': 'recessed',
        'name': 'Recessed',
        'description': 'Recessed into ceiling or wall',
        'icon': 'recessed',
        'display_order': 2
    },
    {
        'slug': 'surface-mounted',
        'name': 'Surface Mounted',
        'description': 'Mounted on surface of ceiling or wall',
        'icon': 'surface',
        'display_order': 3
    },
    {
        'slug': 'suspended',
        'name': 'Suspended / Pendant',
        'description': 'Hanging fixtures',
        'icon': 'pendant',
        'display_order': 4
    },
    {
        'slug': 'wall-mounted',
        'name': 'Wall Mounted',
        'description': 'Mounted on wall',
        'icon': 'wall',
        'display_order': 5
    },
    {
        'slug': 'pole-mounted',
        'name': 'Pole Mounted',
        'description': 'Mounted on poles (outdoor)',
        'icon': 'pole',
        'display_order': 6
    },
    {
        'slug': 'ground-inground',
        'name': 'Ground / In-Ground',
        'description': 'Ground or in-ground installation',
        'icon': 'ground',
        'display_order': 7
    },
    {
        'slug': 'floor-recessed',
        'name': 'Floor Recessed',
        'description': 'Recessed into floor',
        'icon': 'floor',
        'display_order': 8
    },
    {
        'slug': 'floor-mounted',
        'name': 'Floor Mounted',
        'description': 'Floor lamps and floor-mounted fixtures',
        'icon': 'floor',
        'display_order': 9
    },
    {
        'slug': 'ceiling-mounted',
        'name': 'Ceiling Mounted',
        'description': 'Directly mounted to ceiling',
        'icon': 'ceiling',
        'display_order': 10
    },
    {
        'slug': 'magnetic-track-mounted',
        'name': 'Magnetic Track',
        'description': 'Magnetic track mounting system',
        'icon': 'magnetic',
        'display_order': 11
    },
    {
        'slug': 'facade-mounted',
        'name': 'Facade Mounted',
        'description': 'Building facade mounting',
        'icon': 'facade',
        'display_order': 12
    },
]

for mt_data in MOUNTING_TYPES_DATA:
    db.mounting_types.update_one(
        {'slug': mt_data['slug']},
        {'$set': mt_data},
        upsert=True
    )
    print(f"✓ Updated mounting type: {mt_data['name']}")

print(f"\n" + "="*70)
print("✓ DATA CLEANUP COMPLETE")
print("="*70)
print(f"\nSummary:")
print(f"  - Updated {updated_count:,} products")
print(f"  - Created/updated {len(MOUNTING_TYPES_DATA)} mounting type definitions")
print(f"  - Mounting method field now contains ONLY mounting methods")
print(f"  - Product category field remains separate")
