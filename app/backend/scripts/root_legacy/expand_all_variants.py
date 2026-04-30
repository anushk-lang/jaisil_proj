import uuid
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from datetime import datetime, timezone
import re

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print(f"{'='*70}")
print("VARIANT EXPANSION - 37,583 VARIANTS → INDIVIDUAL PRODUCTS")
print(f"{'='*70}\n")

def extract_numeric(value):
    """Extract numeric value from string"""
    if not value:
        return None
    try:
        val_str = str(value).strip().replace('W', '').replace('w', '').replace('lm', '').replace('K', '')
        match = re.search(r'(\d+\.?\d*)', val_str)
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def extract_cct_value(cct_str):
    """Extract numeric CCT value"""
    if not cct_str:
        return None
    match = re.search(r'(\d+)K?', str(cct_str))
    if match:
        return int(match.group(1))
    return None

# Get all products with variants
products_with_variants = list(db.products.find({'has_variants': True}))

print(f"Found {len(products_with_variants)} parent products with variants")
print(f"Estimated total variants to create: {sum(p.get('variant_count', 0) for p in products_with_variants)}\n")

print(f"{'='*70}")
print("PHASE 1: CREATING INDIVIDUAL VARIANT PRODUCTS")
print(f"{'='*70}\n")

variant_products_to_insert = []
parent_updates = []
processed_parents = 0
total_variants_created = 0

for parent_product in products_with_variants:
    try:
        parent_id = parent_product['_id']
        base_code = parent_product.get('base_code')
        variants = parent_product.get('variants', [])
        
        if not variants:
            continue
        
        # Keep track of variant IDs for parent reference
        variant_product_ids = []
        
        for variant_data in variants:
            variant_sku = variant_data.get('sku')
            if not variant_sku:
                continue
            
            # Create a full product document for this variant
            variant_product = {
                '_id': str(uuid.uuid4()),
                'sku': variant_sku,
                'base_code': base_code,
                'name': variant_data.get('name') or parent_product.get('name'),
                'short_description': parent_product.get('short_description'),
                'description': parent_product.get('description'),
                'brand': parent_product.get('brand'),
                'sub_brand': parent_product.get('sub_brand'),
                'series': parent_product.get('series'),
                'category': parent_product.get('category'),
                'family': parent_product.get('family'),
                
                # Product type - this is a variant
                'product_type': 'variant',
                'is_variant': True,
                'parent_product_id': parent_id,
                'has_variants': False,
                
                # Technical specs from variant
                'power': variant_data.get('power'),
                'power_numeric': variant_data.get('power_numeric') or extract_numeric(variant_data.get('power')),
                'lumen_output': variant_data.get('lumen_output'),
                'lumen_numeric': variant_data.get('lumen_numeric') or extract_numeric(variant_data.get('lumen_output')),
                'color_temp': variant_data.get('color_temp'),
                'cct_value': variant_data.get('cct_value') or extract_cct_value(variant_data.get('color_temp')),
                'body_finish': variant_data.get('body_finish'),
                'beam_angle': variant_data.get('beam_angle'),
                
                # Inherit from parent
                'cri': parent_product.get('cri'),
                'ip_rating': parent_product.get('ip_rating'),
                'input_voltage': parent_product.get('input_voltage'),
                'light_source': parent_product.get('light_source'),
                'lamp_type': parent_product.get('lamp_type'),
                'life_time': parent_product.get('life_time'),
                'working_temp': parent_product.get('working_temp'),
                'power_factor': parent_product.get('power_factor'),
                'operating_frequency': parent_product.get('operating_frequency'),
                'output_voltage': parent_product.get('output_voltage'),
                'output_current': parent_product.get('output_current'),
                
                # Physical specs from parent
                'dimension': parent_product.get('dimension'),
                'cut_out': parent_product.get('cut_out'),
                'material': parent_product.get('material'),
                'suspended_length': parent_product.get('suspended_length'),
                'shade_finish': parent_product.get('shade_finish'),
                'shade_material': parent_product.get('shade_material'),
                'reflector': parent_product.get('reflector'),
                
                # Warranty
                'warranty': parent_product.get('warranty'),
                'warranty_type': parent_product.get('warranty_type'),
                
                # Images - variant-specific or parent
                'image_url': variant_data.get('image_url') or parent_product.get('image_url'),
                'images': [variant_data.get('image_url')] if variant_data.get('image_url') else parent_product.get('images', []),
                
                # Categorization - inherit from parent
                'mounting_type': parent_product.get('mounting_type'),
                'mounting_type_slug': parent_product.get('mounting_type_slug'),
                'application': parent_product.get('application'),
                'application_slugs': parent_product.get('application_slugs'),
                'collection': parent_product.get('collection'),
                'collection_slug': parent_product.get('collection_slug'),
                'category_slug': parent_product.get('category_slug'),
                'range': parent_product.get('range'),
                
                # Metadata
                'remarks': parent_product.get('remarks'),
                'variant_of': parent_product.get('variant_of'),
                'art_no': parent_product.get('art_no'),
                'product_type_erp': parent_product.get('product_type_erp'),
                
                # Import tracking
                'source_file': parent_product.get('source_file'),
                'import_batch': parent_product.get('import_batch'),
                'import_type': 'variant_expansion',
                'expanded_from': parent_id,
                'expansion_date': datetime.now(timezone.utc).isoformat(),
                
                # Status
                'stock_status': 'in_stock',
                'featured': False,
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc)
            }
            
            variant_products_to_insert.append(variant_product)
            variant_product_ids.append(variant_product['_id'])
            total_variants_created += 1
        
        # Update parent to reference all variant products
        parent_updates.append({
            'parent_id': parent_id,
            'variant_product_ids': variant_product_ids,
            'is_parent': True
        })
        
        processed_parents += 1
        
        if processed_parents % 500 == 0:
            print(f"  Processed {processed_parents} parent products, created {total_variants_created} variants...")
    
    except Exception as e:
        print(f"  ⚠️  Error processing parent {parent_product.get('base_code')}: {e}")
        continue

print(f"\n✓ Created {total_variants_created} variant products from {processed_parents} parents\n")

# Insert variant products in batches
print(f"{'='*70}")
print("PHASE 2: INSERTING VARIANT PRODUCTS INTO DATABASE")
print(f"{'='*70}\n")

if variant_products_to_insert:
    batch_size = 1000
    inserted_count = 0
    
    for i in range(0, len(variant_products_to_insert), batch_size):
        batch = variant_products_to_insert[i:i+batch_size]
        db.products.insert_many(batch)
        inserted_count += len(batch)
        print(f"  Inserted batch {i//batch_size + 1} ({len(batch)} products) - Total: {inserted_count}")
    
    print(f"\n✓ Successfully inserted {inserted_count} variant products!\n")

# Update parent products
print(f"{'='*70}")
print("PHASE 3: UPDATING PARENT PRODUCTS")
print(f"{'='*70}\n")

updated_parents = 0
for update_info in parent_updates:
    db.products.update_one(
        {'_id': update_info['parent_id']},
        {'$set': {
            'product_type': 'configurable_parent',
            'is_parent': True,
            'variant_product_ids': update_info['variant_product_ids'],
            'updated_at': datetime.now(timezone.utc)
        }}
    )
    updated_parents += 1
    
    if updated_parents % 500 == 0:
        print(f"  Updated {updated_parents} parent products...")

print(f"\n✓ Updated {updated_parents} parent products with variant references\n")

# Final statistics
print(f"{'='*70}")
print("FINAL DATABASE STATE")
print(f"{'='*70}\n")

total_products = db.products.count_documents({})
parent_products = db.products.count_documents({'is_parent': True})
variant_products = db.products.count_documents({'is_variant': True})
simple_products = db.products.count_documents({
    'is_parent': {'$ne': True},
    'is_variant': {'$ne': True}
})

print(f"Total products in database: {total_products}")
print(f"  - Parent products (configurators): {parent_products}")
print(f"  - Variant products (individual SKUs): {variant_products}")
print(f"  - Simple products (no variants): {simple_products}")

# Technical data coverage
with_power = db.products.count_documents({'power_numeric': {'$ne': None, '$exists': True}})
with_lumens = db.products.count_documents({'lumen_numeric': {'$ne': None, '$exists': True}})
with_cct = db.products.count_documents({'cct_value': {'$ne': None, '$exists': True}})

print(f"\nTechnical data coverage:")
print(f"  Power (numeric):  {with_power:6d} / {total_products} ({with_power/total_products*100:.1f}%)")
print(f"  Lumens (numeric): {with_lumens:6d} / {total_products} ({with_lumens/total_products*100:.1f}%)")
print(f"  CCT (numeric):    {with_cct:6d} / {total_products} ({with_cct/total_products*100:.1f}%)")

# Collection distribution
from collections import Counter
all_products = list(db.products.find({}, {'collection_slug': 1}))
collection_counts = Counter(p.get('collection_slug') for p in all_products if p.get('collection_slug'))

print(f"\nCollection distribution:")
for coll, count in sorted(collection_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {coll:25s}: {count:6d} products")

print(f"\n{'='*70}")
print("✓ VARIANT EXPANSION COMPLETE!")
print(f"{'='*70}")
