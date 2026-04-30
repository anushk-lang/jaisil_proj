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
print("LUMI VILLE COLLECTION - COMPREHENSIVE IMPORT")
print(f"{'='*70}\n")

def clean_value(value):
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric(value):
    if not value:
        return None
    try:
        val_str = str(value).strip().replace('W', '').replace('w', '').replace('lm', '').replace('K', '').replace('°', '')
        
        # Handle range format like "90-100lm/W"
        if '-' in val_str and 'lm/W' not in val_str:
            parts = val_str.split('-')
            try:
                return float(parts[0])
            except:
                pass
        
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

def extract_cct_value(cct_str):
    if not cct_str:
        return None
    match = re.search(r'(\d+)K?', str(cct_str))
    if match:
        return int(match.group(1))
    return None

def extract_ip_rating(ip_val):
    if not ip_val:
        return None
    match = re.search(r'IP\s*(\d+)', str(ip_val), re.IGNORECASE)
    if match:
        return f"IP{match.group(1)}"
    return None

def extract_cri_numeric(cri_str):
    if not cri_str:
        return None
    match = re.search(r'(\d+)', str(cri_str))
    if match:
        return int(match.group(1))
    return None

def map_mounting_type(category, mounting):
    """Map LUMI VILLE products - LANDSCAPE/GARDEN FOCUS"""
    category_str = str(category).lower() if category else ''
    mounting_str = str(mounting).lower() if mounting else ''
    
    combined = f"{category_str} {mounting_str}"
    
    # Bulbs & Lamps - accessories
    if 'bulb' in category_str or 'lamp' in category_str:
        return 'accessory'
    
    # Garden/Bollard lights - pole mounted
    if 'garden light' in category_str or 'bollard light' in category_str:
        return 'pole-mounted'
    
    # Wall lights
    if 'wall light' in category_str or 'wall lamp' in category_str:
        return 'wall-mounted'
    
    # Hardscape/Boundary - ground/in-ground
    if 'hardscape' in category_str or 'boundary' in category_str or 'deck' in category_str:
        return 'ground-inground'
    
    # Tree lights - special landscape
    if 'tree light' in category_str:
        return 'tree-uplight'
    
    # In-ground
    if 'inground' in category_str:
        return 'ground-inground'
    
    # Pendant
    if 'pendant' in category_str:
        return 'suspended-pendant'
    
    # Ceiling
    if 'ceiling' in category_str:
        return 'surface-mounted'
    
    # Special lights
    if 'special' in category_str:
        return 'special-landscape'
    
    # Accessories
    if 'accessor' in category_str:
        return 'accessory'
    
    # Default for landscape
    return 'pole-mounted'

def map_application(category, ip_rating, power_numeric):
    """LUMI VILLE = LANDSCAPE & GARDEN LIGHTING"""
    category_str = str(category).lower() if category else ''
    
    # Bulbs & Lamps - accessories
    if 'bulb' in category_str or 'lamp' in category_str:
        return 'accessory'
    
    # All outdoor/landscape
    if any(x in category_str for x in ['garden', 'bollard', 'tree', 'hardscape', 'boundary', 'deck', 'inground']):
        return 'landscape'
    
    # Wall lights (outdoor residential/hospitality)
    if 'wall' in category_str:
        return 'residential'
    
    # Pendant lights
    if 'pendant' in category_str:
        return 'hospitality'
    
    # Default to landscape
    return 'landscape'

# Read Excel
print("Reading LUMI VILLE Excel file...")
df = pd.read_excel('/app/lumiville_erp_items_list.xlsx')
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
print("PHASE 2: PROCESSING LUMI VILLE PRODUCTS")
print(f"{'='*70}\n")

products_to_insert = []
processed = 0
skipped = 0
variants_created = 0

stats = {
    'mounting_types': defaultdict(int),
    'applications': defaultdict(int),
    'categories': defaultdict(int),
    'series': defaultdict(int),
    'bulbs_lamps': 0,
    'with_power': 0,
    'with_lumens': 0,
    'with_cct': 0,
    'with_cri': 0,
    'with_ip': 0,
    'with_beam_angle': 0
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
                    'power': clean_value(v_row.get('Power')),
                    'power_numeric': extract_numeric(v_row.get('Power')),
                    'lumen_output': clean_value(v_row.get('Lumen Output')),
                    'lumen_numeric': extract_numeric(v_row.get('Lumen Output')),
                    'color_temp': clean_value(v_row.get('Color Temp ')),
                    'cct_value': extract_cct_value(v_row.get('Color Temp ')),
                    'body_finish': clean_value(v_row.get('Body Finish')),
                    'beam_angle': clean_value(v_row.get('Beam Angle')),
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
        
        # Extract technical parameters
        power = clean_value(base_row.get('Power'))
        power_numeric = extract_numeric(power)
        lumen_output = clean_value(base_row.get('Lumen Output'))
        lumen_numeric = extract_numeric(lumen_output)
        cct = clean_value(base_row.get('Color Temp '))
        cct_value = extract_cct_value(cct)
        cri = clean_value(base_row.get('CRI'))
        cri_numeric = extract_cri_numeric(cri)
        beam_angle = clean_value(base_row.get('Beam Angle'))
        beam_angle_numeric = extract_numeric(beam_angle)
        ip_rating = extract_ip_rating(base_row.get('IP Rate'))
        
        # Update stats
        if power: stats['with_power'] += 1
        if lumen_output: stats['with_lumens'] += 1
        if cct: stats['with_cct'] += 1
        if cri: stats['with_cri'] += 1
        if ip_rating: stats['with_ip'] += 1
        if beam_angle: stats['with_beam_angle'] += 1
        
        # Categorization
        category = clean_value(base_row.get('Category List'))
        series = clean_value(base_row.get('Series Name'))
        mounting_type = map_mounting_type(category, base_row.get('Mounting'))
        application = map_application(category, ip_rating, power_numeric)
        
        if 'bulb' in (category or '').lower() or 'lamp' in (category or '').lower():
            stats['bulbs_lamps'] += 1
        
        stats['mounting_types'][mounting_type] += 1
        stats['applications'][application] += 1
        stats['categories'][category] += 1 if category else 0
        stats['series'][series] += 1 if series else 0
        
        # Build product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'base_code': base_code,
            'name': clean_value(base_row.get('Item Name')) or clean_value(base_row.get('Short Description')) or item_code,
            'short_description': clean_value(base_row.get('Short Description')),
            'description': clean_value(base_row.get('Description')),
            'brand': clean_value(base_row.get('Brand')) or 'LUMIBRIGHT',
            'sub_brand': clean_value(base_row.get('Sub Brand')) or 'LUMI VILLE',
            'series': series,
            'category': category,
            'family': series,
            
            'product_type': 'configurable' if variant_skus else 'simple',
            'has_variants': bool(variant_skus),
            'variant_count': len(variant_skus),
            'variants': variant_skus if variant_skus else [],
            
            # Technical specs
            'power': power,
            'power_numeric': power_numeric,
            'lumen_output': lumen_output,
            'lumen_numeric': lumen_numeric,
            'color_temp': cct,
            'cct_value': cct_value,
            'cri': cri,
            'cri_numeric': cri_numeric,
            'beam_angle': beam_angle,
            'beam_angle_numeric': beam_angle_numeric,
            'ip_rating': ip_rating,
            'input_voltage': clean_value(base_row.get('Input')),
            'light_source': clean_value(base_row.get('Light Source')),
            'lamp_type': clean_value(base_row.get('Lamp Type')),
            'life_time': clean_value(base_row.get('Life Time')),
            'working_temp': clean_value(base_row.get('Working Temp')),
            'power_factor': clean_value(base_row.get('Power Factor')),
            'operating_frequency': clean_value(base_row.get('Operating Frequency')),
            'output_voltage': clean_value(base_row.get('Output Voltage')),
            'output_current': clean_value(base_row.get('Output Current')),
            
            # Physical specs
            'dimension': clean_value(base_row.get('Dimension')),
            'cut_out': clean_value(base_row.get('Cut Out')),
            'material': clean_value(base_row.get('Material')),
            'body_finish': clean_value(base_row.get('Body Finish')),
            'suspended_length': clean_value(base_row.get('Suspended Length')),
            'shade_finish': clean_value(base_row.get('Shade Finish')),
            'shade_material': clean_value(base_row.get('Shade Material')),
            'reflector': clean_value(base_row.get('Reflector')),
            
            # Warranty
            'warranty': clean_value(base_row.get('Warranty ')) or '5 Years',
            'warranty_type': clean_value(base_row.get('Warranty Type ')),
            
            # Images
            'image_url': clean_value(base_row.get('Image')),
            'images': [clean_value(base_row.get('Image'))] if clean_value(base_row.get('Image')) else [],
            
            # Categorization
            'mounting_type': mounting_type,
            'mounting_type_slug': mounting_type,
            'application': application,
            'application_slugs': [application],
            'collection': 'lumi-ville',
            'collection_slug': 'lumi-ville',
            'category_slug': category.lower().replace(' ', '-') if category else None,
            'range': clean_value(base_row.get('Range')),
            
            # Metadata
            'remarks': clean_value(base_row.get('Remarks')),
            'variant_of': clean_value(base_row.get('Variant Of')),
            'art_no': clean_value(base_row.get('Art No')),
            'product_type_erp': clean_value(base_row.get('Product Type')),
            
            # Import tracking
            'source_file': 'lumiville_erp_items_list.xlsx',
            'import_batch': datetime.now(timezone.utc).isoformat(),
            'import_type': 'lumi_ville_comprehensive',
            'is_lumi_ville': True,
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc)
        }
        
        products_to_insert.append(product)
        processed += 1
        
        if processed % 50 == 0:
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
    print(f"Inserting {len(products_to_insert)} LUMI VILLE products...")
    
    db.products.insert_many(products_to_insert)
    print(f"✓ Successfully inserted {len(products_to_insert)} products!")
    
    print(f"\n{'='*70}")
    print("LUMI VILLE IMPORT STATISTICS")
    print(f"{'='*70}")
    
    print("\n📊 Technical Data Coverage:")
    print(f"  Products with Power: {stats['with_power']} ({stats['with_power']/processed*100:.1f}%)")
    print(f"  Products with Lumens: {stats['with_lumens']} ({stats['with_lumens']/processed*100:.1f}%)")
    print(f"  Products with CCT: {stats['with_cct']} ({stats['with_cct']/processed*100:.1f}%)")
    print(f"  Products with CRI: {stats['with_cri']} ({stats['with_cri']/processed*100:.1f}%)")
    print(f"  Products with IP Rating: {stats['with_ip']} ({stats['with_ip']/processed*100:.1f}%)")
    print(f"  Products with Beam Angle: {stats['with_beam_angle']} ({stats['with_beam_angle']/processed*100:.1f}%)")
    print(f"  Bulbs & Lamps (Accessories): {stats['bulbs_lamps']}")
    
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
    
    print("\n🏷️  By Series:")
    for series, count in sorted(stats['series'].items(), key=lambda x: x[1], reverse=True)[:15]:
        if series:
            print(f"  {series}: {count}")

print(f"\n{'='*70}")
print("✓ LUMI VILLE COMPREHENSIVE IMPORT COMPLETE!")
print(f"{'='*70}")
