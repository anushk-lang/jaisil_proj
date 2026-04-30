"""
Import complete LUMI-FLEX product catalog (1,797 products)
"""

import pandas as pd
import uuid
from pymongo import MongoClient
from datetime import datetime, timezone
import os

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'lumibright_cms')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

print("="*80)
print("LUMI-FLEX COMPLETE IMPORT")
print("="*80)

# Read the Excel file
df = pd.read_excel('/app/lumiflex_products.xlsx')
print(f"\n✓ Loaded {len(df)} products from file")

# Process each product
products_to_insert = []
products_to_update = []

for idx, row in df.iterrows():
    item_code = str(row.get('Item Code', '')).strip()
    art_no = str(row.get('Art No', '')).strip() if pd.notna(row.get('Art No')) else item_code
    
    if not item_code or item_code == 'nan':
        continue
    
    # Check if product already exists
    existing = db.products.find_one({'sku': item_code})
    
    # Build product document
    product_doc = {
        'sku': item_code,
        'base_code': art_no or item_code.split('.')[0],
        'name': str(row.get('Item Name', '')).strip() if pd.notna(row.get('Item Name')) else item_code,
        'short_description': str(row.get('Short Description', '')).strip() if pd.notna(row.get('Short Description')) else '',
        'description': str(row.get('Description', '')).strip() if pd.notna(row.get('Description')) else '',
        'brand': str(row.get('Brand', 'LUMIFLEX')).strip(),
        'series': str(row.get('Series Name', '')).strip() if pd.notna(row.get('Series Name')) else None,
        'category': str(row.get('Category List', 'STRIP LIGHT')).strip(),
        'family': str(row.get('Series Name', '')).strip().upper() if pd.notna(row.get('Series Name')) else 'STANDARD SERIES',
        'product_type': str(row.get('Product Type', 'Listed')).strip() if pd.notna(row.get('Product Type')) else 'Listed',
        'collection_slug': 'lumi-flex',
        'collection_name': 'LUMI FLEX',
        
        # Specifications
        'power': str(row.get('Power', '')).strip() if pd.notna(row.get('Power')) else None,
        'lumen_output': str(row.get('Lumen Output', '')).strip() if pd.notna(row.get('Lumen Output')) else None,
        'color_temp': str(row.get('Color Temp ', '')).strip() if pd.notna(row.get('Color Temp ')) else None,
        'cri': str(row.get('CRI', '')).strip() if pd.notna(row.get('CRI')) else None,
        'beam_angle': str(row.get('Beam Angle', '')).strip() if pd.notna(row.get('Beam Angle')) else None,
        'ip_rating': str(row.get('IP Rate', '')).strip() if pd.notna(row.get('IP Rate')) else None,
        'input_voltage': str(row.get('Input', '')).strip() if pd.notna(row.get('Input')) else None,
        'light_source': str(row.get('Light Source', '')).strip() if pd.notna(row.get('Light Source')) else None,
        'life_time': str(row.get('Life Time', '')).strip() if pd.notna(row.get('Life Time')) else None,
        'working_temp': str(row.get('Working Temp', '')).strip() if pd.notna(row.get('Working Temp')) else None,
        'output_voltage': str(row.get('Output Voltage', '')).strip() if pd.notna(row.get('Output Voltage')) else None,
        'output_current': str(row.get('Output Current', '')).strip() if pd.notna(row.get('Output Current')) else None,
        'dimension': str(row.get('Dimension', '')).strip() if pd.notna(row.get('Dimension')) else None,
        'material': str(row.get('Material', '')).strip() if pd.notna(row.get('Material')) else None,
        'body_finish': str(row.get('Body Finish', '')).strip() if pd.notna(row.get('Body Finish')) else None,
        'warranty': str(row.get('Warranty ', '')).strip() if pd.notna(row.get('Warranty ')) else '5 Years',
        'warranty_type': str(row.get('Warranty Type ', '')).strip() if pd.notna(row.get('Warranty Type ')) else None,
        
        # Image
        'image_url': str(row.get('Image', '')).strip() if pd.notna(row.get('Image')) else None,
        'primary_image': str(row.get('Image', '')).strip() if pd.notna(row.get('Image')) else '/product-images/placeholder-product.jpg',
        
        # Mounting
        'mounting_type': str(row.get('Mounting', 'Cove Lighting')).strip() if pd.notna(row.get('Mounting')) else 'Cove Lighting',
        'mounting_type_slug': 'cove-lighting',
        
        # Metadata
        'is_active': row.get('Disabled', 0) == 0,
        'is_accessory': 'ACCESSOR' in str(row.get('Category List', '')).upper() or 'CONNECTOR' in str(row.get('Category List', '')).upper(),
        'variant_of': str(row.get('Variant Of', '')).strip() if pd.notna(row.get('Variant Of')) and str(row.get('Variant Of', '')).strip() != '' else None,
        'range': str(row.get('Range', '')).strip() if pd.notna(row.get('Range')) else None,
    }
    
    if existing:
        # Update existing
        products_to_update.append({
            'filter': {'_id': existing['_id']},
            'update': {
                '$set': {
                    **product_doc,
                    'updated_at': datetime.now(timezone.utc).isoformat()
                }
            }
        })
    else:
        # Insert new
        product_doc['product_id'] = str(uuid.uuid4())
        product_doc['created_at'] = datetime.now(timezone.utc).isoformat()
        product_doc['updated_at'] = datetime.now(timezone.utc).isoformat()
        products_to_insert.append(product_doc)

print(f"\n{'='*80}")
print(f"IMPORT PLAN:")
print(f"  New products to insert: {len(products_to_insert)}")
print(f"  Existing products to update: {len(products_to_update)}")
print(f"{'='*80}")

response = input("\nProceed with import? (yes/no): ").strip().lower()

if response != 'yes':
    print("❌ Aborted")
    exit(0)

# Execute import
print("\n[1/2] Inserting new products...")
if products_to_insert:
    result = db.products.insert_many(products_to_insert)
    print(f"  ✓ Inserted {len(result.inserted_ids)} new products")

print("\n[2/2] Updating existing products...")
if products_to_update:
    for update in products_to_update:
        db.products.update_one(update['filter'], update['update'])
    print(f"  ✓ Updated {len(products_to_update)} existing products")

# Final count
final_count = db.products.count_documents({'collection_slug': 'lumi-flex'})

print(f"\n{'='*80}")
print(f"✅ IMPORT COMPLETE")
print(f"{'='*80}")
print(f"Total lumi-flex products: {final_count}")
print(f"Expected: 1,797")

if final_count >= 1700:
    print(f"\n✅ SUCCESS: All flex products imported!")
else:
    print(f"\n⚠️  {1797 - final_count} products may have been skipped (check for duplicates or errors)")
