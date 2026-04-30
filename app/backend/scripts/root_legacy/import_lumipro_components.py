import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone
from collections import defaultdict

load_dotenv('/app/backend/.env')

mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print(f"{'='*70}")
print("LUMI PRO - LINEAR SYSTEM COMPONENTS IMPORT")
print("(Aluminum Profiles, Diffusers, Accessories)")
print(f"{'='*70}\n")

def clean_value(value):
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric(value):
    if not value:
        return None
    try:
        val_str = str(value).strip().replace('W', '').replace('w', '').replace('lm', '').replace('K', '').replace('°', '').replace('mm', '')
        match = re.search(r'(\d+\.?\d*)', val_str)
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def extract_base_code(item_code):
    if not item_code:
        return None
    match = re.match(r'([A-Z]+\d+)', str(item_code).upper())
    if match:
        return match.group(1)
    return str(item_code).split('.')[0].split(' ')[0]

def map_mounting_type(category):
    """Map LINEAR SYSTEM components"""
    category_str = str(category).lower() if category else ''
    
    # Profiles and diffusers - linear system components
    if 'profile' in category_str or 'diffuser' in category_str or 'end cap' in category_str:
        return 'linear-system'
    
    # Lighting accessories
    if 'accessor' in category_str or 'mounting' in category_str or 'clip' in category_str:
        return 'accessory'
    
    # Linear lights (complete fixtures)
    if 'linear light' in category_str:
        return 'linear-system'
    
    # Office lights
    if 'office light' in category_str:
        return 'surface-mounted'
    
    # Hand rails (special category)
    if 'hand rail' in category_str or 'handrail' in category_str:
        return 'handrail-light'
    
    return 'linear-system'

def map_application(category):
    """LINEAR SYSTEM components = OFFICE/COMMERCIAL"""
    category_str = str(category).lower() if category else ''
    
    # Profiles, diffusers = used in office/commercial installations
    if 'profile' in category_str or 'diffuser' in category_str:
        return 'office'
    
    # Linear lights = office/commercial
    if 'linear' in category_str or 'office' in category_str:
        return 'office'
    
    # Hand rails = residential/commercial
    if 'hand rail' in category_str:
        return 'residential'
    
    # Accessories
    if 'accessor' in category_str:
        return 'accessory'
    
    return 'office'

def determine_component_type(category, name):
    """Identify specific component type"""
    category_str = str(category).lower() if category else ''
    name_str = str(name).lower() if name else ''
    
    combined = f"{category_str} {name_str}"
    
    if 'aluminum profile' in combined:
        return 'aluminum_profile'
    elif 'diffuser' in combined:
        return 'diffuser'
    elif 'end cap' in combined:
        return 'end_cap'
    elif 'mounting' in combined or 'clip' in combined:
        return 'mounting_hardware'
    elif 'hand rail' in combined or 'handrail' in combined:
        return 'handrail_light'
    elif 'linear light' in combined:
        return 'linear_fixture'
    elif 'office light' in combined:
        return 'office_fixture'
    elif 'accessor' in combined:
        return 'accessory'
    else:
        return 'component'

# Read Excel
print("Reading enhanced LUMI PRO Excel file...")
df = pd.read_excel('/app/lumipro_erp_items_list.xlsx')
print(f"Total products in file: {len(df)}")

# Remove disabled
if 'Disabled' in df.columns:
    df = df[df['Disabled'] != 1]
    print(f"After removing disabled: {len(df)} rows")

# Remove duplicates
df = df.drop_duplicates(subset=['Item Code'], keep='first')
print(f"After removing duplicate SKUs: {len(df)} rows\n")

print(f"{'='*70}")
print("PHASE 1: VARIANT DETECTION")
print(f"{'='*70}\n")

base_code_groups = defaultdict(list)
for idx, row in df.iterrows():
    item_code = clean_value(row.get('Item Code'))
    if item_code:
        base_code = extract_base_code(item_code)
        base_code_groups[base_code].append(idx)

products_with_variants = {base: indices for base, indices in base_code_groups.items() if len(indices) > 1}
print(f"Found {len(products_with_variants)} base codes with multiple variants")
print(f"Total variant products: {sum(len(v) for v in products_with_variants.values())}")
print(f"Single products: {len(df) - sum(len(v) for v in products_with_variants.values())}\n")

print(f"{'='*70}")
print("PHASE 2: PROCESSING LINEAR SYSTEM COMPONENTS")
print(f"{'='*70}\n")

products_to_insert = []
processed = 0
skipped = 0
variants_created = 0

stats = {
    'component_types': defaultdict(int),
    'mounting_types': defaultdict(int),
    'applications': defaultdict(int),
    'categories': defaultdict(int),
    'profiles': 0,
    'diffusers': 0,
    'accessories': 0,
    'fixtures': 0
}

processed_rows = set()

for idx, row in df.iterrows():
    try:
        item_code = clean_value(row.get('Item Code'))
        if not item_code or idx in processed_rows:
            continue
        
        base_code = extract_base_code(item_code)
        is_parent_with_variants = base_code in products_with_variants
        
        if is_parent_with_variants:
            variant_indices = products_with_variants[base_code]
            variant_skus = []
            
            for v_idx in variant_indices:
                v_row = df.loc[v_idx]
                variant_sku = {
                    'sku': clean_value(v_row.get('Item Code')),
                    'name': clean_value(v_row.get('Item Name')) or clean_value(v_row.get('Short Description')),
                    'dimension': clean_value(v_row.get('Dimension')),
                    'material': clean_value(v_row.get('Material')),
                    'body_finish': clean_value(v_row.get('Body Finish')),
                    'image_url': clean_value(v_row.get('Image'))
                }
                variant_skus.append(variant_sku)
                processed_rows.add(v_idx)
            
            variants_created += len(variant_skus)
            base_row = df.loc[variant_indices[0]]
        else:
            base_row = row
            variant_skus = []
            processed_rows.add(idx)
        
        # Extract parameters
        category = clean_value(base_row.get('Category List'))
        name = clean_value(base_row.get('Item Name')) or clean_value(base_row.get('Short Description')) or item_code
        
        # Determine component type
        component_type = determine_component_type(category, name)
        mounting_type = map_mounting_type(category)
        application = map_application(category)
        
        # Update stats
        stats['component_types'][component_type] += 1
        stats['mounting_types'][mounting_type] += 1
        stats['applications'][application] += 1
        stats['categories'][category] += 1 if category else 0
        
        if component_type == 'aluminum_profile':
            stats['profiles'] += 1
        elif component_type == 'diffuser':
            stats['diffusers'] += 1
        elif component_type in ['accessory', 'mounting_hardware', 'end_cap']:
            stats['accessories'] += 1
        elif component_type in ['linear_fixture', 'office_fixture']:
            stats['fixtures'] += 1
        
        # Build product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'base_code': base_code,
            'name': name,
            'short_description': clean_value(base_row.get('Short Description')),
            'description': clean_value(base_row.get('Description')),
            'brand': clean_value(base_row.get('Brand')) or 'LUMIBRIGHT',
            'sub_brand': clean_value(base_row.get('Sub Brand')) or 'LUMI PRO',
            'series': clean_value(base_row.get('Series Name')),
            'category': category,
            'family': clean_value(base_row.get('Series Name')),
            
            # Component specific
            'component_type': component_type,
            'is_component': True if component_type not in ['linear_fixture', 'office_fixture'] else False,
            'is_profile': component_type == 'aluminum_profile',
            'is_diffuser': component_type == 'diffuser',
            
            'product_type': 'configurable' if variant_skus else 'simple',
            'has_variants': bool(variant_skus),
            'variant_count': len(variant_skus),
            'variants': variant_skus if variant_skus else [],
            
            # Technical specs (limited for components)
            'power': clean_value(base_row.get('Power')),
            'power_numeric': extract_numeric(base_row.get('Power')),
            'lumen_output': clean_value(base_row.get('Lumen Output')),
            'lumen_numeric': extract_numeric(base_row.get('Lumen Output')),
            'color_temp': clean_value(base_row.get('Color Temp ')),
            'cri': clean_value(base_row.get('CRI')),
            'beam_angle': clean_value(base_row.get('Beam Angle')),
            'ip_rating': clean_value(base_row.get('IP Rate')),
            'light_source': clean_value(base_row.get('Light Source')),
            
            # Physical specs (important for profiles/components)
            'dimension': clean_value(base_row.get('Dimension')),
            'cut_out': clean_value(base_row.get('Cut Out')),
            'material': clean_value(base_row.get('Material')),
            'body_finish': clean_value(base_row.get('Body Finish')),
            'shade_material': clean_value(base_row.get('Shade Material')),
            
            # Warranty
            'warranty': clean_value(base_row.get('Warranty ')) or '5 Years',
            
            # Images
            'image_url': clean_value(base_row.get('Image')),
            'images': [clean_value(base_row.get('Image'))] if clean_value(base_row.get('Image')) else [],
            
            # Categorization
            'mounting_type': mounting_type,
            'mounting_type_slug': mounting_type,
            'application': application,
            'application_slugs': [application] if application != 'accessory' else ['accessory'],
            'collection': 'lumi-pro',
            'collection_slug': 'lumi-pro',
            'category_slug': category.lower().replace(' ', '-') if category else None,
            'range': clean_value(base_row.get('Range')),
            
            # Metadata
            'remarks': clean_value(base_row.get('Remarks')),
            'art_no': clean_value(base_row.get('Art No')),
            
            # Import tracking
            'source_file': 'lumipro_erp_items_list.xlsx',
            'import_batch': datetime.now(timezone.utc).isoformat(),
            'import_type': 'lumi_pro_linear_components',
            'is_lumi_pro_component': True,
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc)
        }
        
        products_to_insert.append(product)
        processed += 1
        
        if processed % 100 == 0:
            print(f"Processed {processed} products...")
    
    except Exception as e:
        print(f"Error processing row {idx} ({row.get('Item Code', 'unknown')}): {str(e)}")
        skipped += 1
        continue

print(f"\nProcessing complete!")
print(f"Total processed: {processed}")
print(f"Total variants created: {variants_created}")
print(f"Total skipped: {skipped}")

# Insert into MongoDB
if products_to_insert:
    print(f"\n{'='*70}")
    print(f"PHASE 3: DATABASE INSERTION")
    print(f"{'='*70}")
    print(f"Inserting {len(products_to_insert)} LINEAR SYSTEM components...")
    
    db.products.insert_many(products_to_insert)
    print(f"✓ Successfully inserted {len(products_to_insert)} products!")
    
    print(f"\n{'='*70}")
    print("IMPORT STATISTICS")
    print(f"{'='*70}")
    
    print("\n📦 By Component Type:")
    for comp, count in sorted(stats['component_types'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {comp}: {count}")
    
    print(f"\n🔩 Component Summary:")
    print(f"  Aluminum Profiles: {stats['profiles']}")
    print(f"  Diffusers: {stats['diffusers']}")
    print(f"  Accessories/Hardware: {stats['accessories']}")
    print(f"  Complete Fixtures: {stats['fixtures']}")
    
    print("\n🎨 By Application:")
    for app, count in sorted(stats['applications'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {app}: {count}")
    
    print("\n🔧 By Mounting Type:")
    for mt, count in sorted(stats['mounting_types'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {mt}: {count}")
    
    print("\n📦 By Category:")
    for cat, count in sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True):
        if cat:
            print(f"  {cat}: {count}")

print(f"\n{'='*70}")
print("✓ LUMI PRO LINEAR COMPONENTS IMPORT COMPLETE!")
print(f"{'='*70}")
