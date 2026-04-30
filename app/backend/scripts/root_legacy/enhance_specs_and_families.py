import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from datetime import datetime, timezone
from collections import defaultdict, Counter
import uuid

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print(f"{'='*70}")
print("PHASE 1: ENHANCING TECHNICAL SPECS (BEAM ANGLE, CRI)")
print(f"{'='*70}\n")

def clean_value(value):
    """Clean and normalize values"""
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric_cri(cri_str):
    """Extract numeric CRI value"""
    if not cri_str:
        return None
    match = re.search(r'(\d+)', str(cri_str))
    if match:
        return int(match.group(1))
    return None

# Load Excel files
print("Loading Excel files...")
df_main = pd.read_excel('/app/lumibright_items_erp_file.xlsx')
df_lumideco = pd.read_excel('/app/lumideco_products.xlsx')

# Build lookup dictionary
excel_lookup = {}

for df, source in [(df_main, 'main'), (df_lumideco, 'lumideco')]:
    for _, row in df.iterrows():
        item_code = clean_value(row.get('Item Code'))
        if item_code:
            excel_lookup[item_code] = {
                'beam_angle': clean_value(row.get('Beam Angle')),
                'cri': clean_value(row.get('CRI')),
                'cri_numeric': extract_numeric_cri(row.get('CRI')),
                'series': clean_value(row.get('Series Name')),
                'source': source
            }

print(f"Built lookup table with {len(excel_lookup)} SKUs\n")

# Find products missing beam angle or CRI
products_to_update = list(db.products.find({
    '$or': [
        {'beam_angle': {'$in': [None, '']}},
        {'cri': {'$in': [None, '']}},
        {'series': {'$in': [None, '']}}
    ]
}, {'sku': 1, 'beam_angle': 1, 'cri': 1, 'series': 1}))

print(f"Found {len(products_to_update)} products with incomplete specs")

enhanced_count = 0
for product in products_to_update:
    sku = product.get('sku')
    if sku and sku in excel_lookup:
        excel_data = excel_lookup[sku]
        
        update_fields = {}
        
        # Update beam angle if missing
        if not product.get('beam_angle') and excel_data.get('beam_angle'):
            update_fields['beam_angle'] = excel_data['beam_angle']
        
        # Update CRI if missing
        if not product.get('cri') and excel_data.get('cri'):
            update_fields['cri'] = excel_data['cri']
            if excel_data.get('cri_numeric'):
                update_fields['cri_numeric'] = excel_data['cri_numeric']
        
        # Update series if missing
        if not product.get('series') and excel_data.get('series'):
            update_fields['series'] = excel_data['series']
        
        if update_fields:
            update_fields['updated_at'] = datetime.now(timezone.utc)
            db.products.update_one(
                {'_id': product['_id']},
                {'$set': update_fields}
            )
            enhanced_count += 1
            
            if enhanced_count % 1000 == 0:
                print(f"  Enhanced {enhanced_count} products...")

print(f"\n✓ Enhanced {enhanced_count} products with technical specs\n")

# PHASE 2: CREATE PRODUCT FAMILIES/SERIES GROUPINGS
print(f"{'='*70}")
print("PHASE 2: CREATING PRODUCT FAMILIES/SERIES COLLECTION")
print(f"{'='*70}\n")

# Get all products with series
all_products = list(db.products.find({
    'series': {'$ne': None, '$exists': True}
}, {
    'series': 1, 'base_code': 1, 'category': 1, 
    'collection_slug': 1, 'application': 1, 'mounting_type_slug': 1,
    'power_numeric': 1, 'lumen_numeric': 1, 'image_url': 1,
    'is_parent': 1, 'is_variant': 1, 'parent_product_id': 1
}))

print(f"Analyzing {len(all_products)} products with series information...")

# Group by series
series_groups = defaultdict(list)
for product in all_products:
    series = product.get('series')
    if series:
        series_groups[series].append(product)

print(f"Found {len(series_groups)} unique series\n")

# Create product family documents
product_families = []
created_families = 0

for series_name, products in series_groups.items():
    if len(products) < 2:  # Skip series with only 1 product
        continue
    
    # Analyze the series
    categories = Counter(p.get('category') for p in products if p.get('category'))
    collections = Counter(p.get('collection_slug') for p in products if p.get('collection_slug'))
    applications = Counter(p.get('application') for p in products if p.get('application'))
    mounting_types = Counter(p.get('mounting_type_slug') for p in products if p.get('mounting_type_slug'))
    base_codes = Counter(p.get('base_code') for p in products if p.get('base_code'))
    
    # Get parent products only (to avoid counting all variants)
    parent_products = [p for p in products if p.get('is_parent') or not p.get('is_variant')]
    variant_products = [p for p in products if p.get('is_variant')]
    
    # Power range
    powers = [p.get('power_numeric') for p in products if p.get('power_numeric')]
    lumens = [p.get('lumen_numeric') for p in products if p.get('lumen_numeric')]
    
    # Representative image (from first parent product with image)
    representative_image = None
    for p in parent_products:
        if p.get('image_url'):
            representative_image = p.get('image_url')
            break
    
    # Get all product IDs in this family
    product_ids = [p['_id'] for p in products]
    parent_product_ids = [p['_id'] for p in parent_products]
    
    # Create family document
    family = {
        '_id': str(uuid.uuid4()),
        'family_id': f"family-{series_name.lower().replace(' ', '-')}",
        'series_name': series_name,
        'display_name': series_name,
        'slug': series_name.lower().replace(' ', '-'),
        
        # Statistics
        'total_products': len(products),
        'parent_products': len(parent_products),
        'variant_products': len(variant_products),
        'unique_base_codes': len(base_codes),
        
        # Product references
        'product_ids': product_ids,
        'parent_product_ids': parent_product_ids,
        
        # Categorization
        'primary_category': categories.most_common(1)[0][0] if categories else None,
        'primary_collection': collections.most_common(1)[0][0] if collections else None,
        'primary_application': applications.most_common(1)[0][0] if applications else None,
        'primary_mounting_type': mounting_types.most_common(1)[0][0] if mounting_types else None,
        
        # All categories/collections in this family
        'categories': list(categories.keys()),
        'collections': list(collections.keys()),
        'applications': list(applications.keys()),
        'mounting_types': list(mounting_types.keys()),
        
        # Technical specs range
        'power_range': {
            'min': min(powers) if powers else None,
            'max': max(powers) if powers else None,
            'count': len(powers)
        },
        'lumen_range': {
            'min': min(lumens) if lumens else None,
            'max': max(lumens) if lumens else None,
            'count': len(lumens)
        },
        
        # Visual
        'representative_image': representative_image,
        
        # Metadata
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    }
    
    product_families.append(family)
    created_families += 1

print(f"Created {created_families} product family documents\n")

# Insert families into database
if product_families:
    # Create or clear the collection
    db.product_families.drop()
    db.product_families.insert_many(product_families)
    print(f"✓ Inserted {len(product_families)} families into 'product_families' collection\n")

# PHASE 3: Update products with family reference
print(f"{'='*70}")
print("PHASE 3: LINKING PRODUCTS TO FAMILIES")
print(f"{'='*70}\n")

# Create family lookup
family_lookup = {f['series_name']: f['_id'] for f in product_families}

updated_products = 0
for series_name, family_id in family_lookup.items():
    result = db.products.update_many(
        {'series': series_name},
        {'$set': {
            'family_id': family_id,
            'family_name': series_name,
            'updated_at': datetime.now(timezone.utc)
        }}
    )
    updated_products += result.modified_count

print(f"✓ Linked {updated_products} products to their families\n")

# FINAL STATISTICS
print(f"{'='*70}")
print("FINAL STATE")
print(f"{'='*70}\n")

total = db.products.count_documents({})
with_beam = db.products.count_documents({'beam_angle': {'$ne': None, '$exists': True}})
with_cri = db.products.count_documents({'cri': {'$ne': None, '$exists': True}})
with_series = db.products.count_documents({'series': {'$ne': None, '$exists': True}})
with_family = db.products.count_documents({'family_id': {'$ne': None, '$exists': True}})

print(f"Total products: {total}")
print(f"\nTechnical Specs Coverage:")
print(f"  Beam Angle: {with_beam:6d} / {total} ({with_beam/total*100:.1f}%)")
print(f"  CRI:        {with_cri:6d} / {total} ({with_cri/total*100:.1f}%)")
print(f"  Series:     {with_series:6d} / {total} ({with_series/total*100:.1f}%)")
print(f"  Family:     {with_family:6d} / {total} ({with_family/total*100:.1f}%)")

print(f"\nProduct Families:")
print(f"  Total families created: {db.product_families.count_documents({})}")

# Show top families by product count
top_families = list(db.product_families.find({}, {
    'series_name': 1, 'total_products': 1, 'parent_products': 1,
    'primary_collection': 1, 'power_range': 1
}).sort('total_products', -1).limit(15))

print(f"\nTop 15 Largest Families:")
for i, family in enumerate(top_families, 1):
    power_range = family.get('power_range', {})
    power_str = f"{power_range.get('min', 'N/A')}-{power_range.get('max', 'N/A')}W" if power_range.get('min') else 'N/A'
    print(f"  {i:2d}. {family.get('series_name'):25s} | {family.get('total_products'):5d} products | {family.get('parent_products'):4d} parents | {power_str:12s} | {family.get('primary_collection', 'N/A')}")

print(f"\n{'='*70}")
print("✓ ENHANCEMENT COMPLETE!")
print(f"{'='*70}")
