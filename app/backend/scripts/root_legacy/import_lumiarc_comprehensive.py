import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone
from collections import defaultdict

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print(f"{'='*70}")
print("LUMI ARC COLLECTION - COMPREHENSIVE IMPORT")
print(f"{'='*70}\n")

def clean_value(value):
    """Clean and normalize values"""
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric(value, field_name=''):
    """Extract numeric value from string"""
    if not value:
        return None
    try:
        val_str = str(value).strip()
        val_str = val_str.replace('W', '').replace('w', '').replace('lm', '').replace('K', '').replace('°', '')
        match = re.search(r'(\d+\.?\d*)', val_str)
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def extract_base_code(item_code):
    """Extract base code from full SKU"""
    if not item_code:
        return None
    match = re.match(r'([A-Z]+\d+)', str(item_code).upper())
    if match:
        return match.group(1)
    return str(item_code).split('.')[0].split(' ')[0]

def extract_color_temp_value(cct_str):
    """Extract numeric CCT value, handling RGBW"""
    if not cct_str:
        return None
    
    # Handle RGBW(3000K) format
    if 'RGBW' in str(cct_str).upper():
        match = re.search(r'(\d+)K', str(cct_str))
        if match:
            return int(match.group(1))
        return None
    
    match = re.search(r'(\d+)K?', str(cct_str))
    if match:
        return int(match.group(1))
    return None

def extract_ip_rating(ip_val):
    """Extract IP rating"""
    if not ip_val:
        return None
    match = re.search(r'IP\s*(\d+)', str(ip_val), re.IGNORECASE)
    if match:
        return f"IP{match.group(1)}"
    return None

def map_mounting_type(category, mounting):
    """Map LUMI ARC products to mounting type - ARCHITECTURAL FOCUS"""
    category_str = str(category).lower() if category else ''
    mounting_str = str(mounting).lower() if mounting else ''
    
    combined = f"{category_str} {mounting_str}"
    
    # Flood lights - typically outdoor flood
    if 'flood light' in category_str:
        return 'outdoor-flood'
    
    # Projector lights - facade/architectural
    if 'projector light' in category_str:
        return 'facade-projector'
    
    # Wall washers - architectural accent
    if 'wall washer' in category_str:
        return 'wall-washer'
    
    # Inground/uplight
    if 'inground' in category_str or 'uplight' in combined:
        return 'ground-inground'
    
    # Linear systems
    if 'linear' in category_str or 'linear' in mounting_str:
        return 'linear-system'
    
    # Street lights - pole mounted
    if 'street light' in category_str:
        return 'pole-mounted'
    
    # Pixel lights - decorative/facade
    if 'pixel' in category_str:
        return 'facade-pixel'
    
    # Accessories
    if 'accessor' in category_str:
        return 'accessory'
    
    # Default for outdoor lighting
    return 'outdoor-flood'

def map_application(range_val, ip_rating, category, power_numeric):
    """Determine primary application - LUMI ARC = ARCHITECTURAL"""
    range_str = str(range_val).lower() if range_val else ''
    ip_str = str(ip_rating).lower() if ip_rating else ''
    category_str = str(category).lower() if category else ''
    
    # Outdoor as default (LUMI ARC is outdoor/architectural collection)
    base_app = 'outdoor'
    
    # Facade lighting - projectors, wall washers
    if any(x in category_str for x in ['projector', 'wall washer', 'pixel']):
        return 'facade'
    
    # Landscape - inground, flood with lower power
    if 'inground' in category_str or (power_numeric and power_numeric < 100):
        return 'landscape'
    
    # Street/Area lighting - high power floods, street lights
    if 'street' in category_str or (power_numeric and power_numeric > 150):
        return 'industrial'
    
    # Architectural accent - linear systems
    if 'linear' in category_str:
        return 'architectural'
    
    return 'outdoor'

def is_rgbw_product(color_temp):
    """Check if product is RGBW/color changing"""
    if not color_temp:
        return False
    return 'RGB' in str(color_temp).upper()

# Read Excel file
print("Reading LUMI ARC Excel file...")
df = pd.read_excel('/app/lumiarc_erp_items_list.xlsx')

print(f"Total products in file: {len(df)}")

# Remove disabled products
if 'Disabled' in df.columns:
    df = df[df['Disabled'] != 1]
    print(f"After removing disabled: {len(df)} rows")

# Remove duplicates by Item Code
df = df.drop_duplicates(subset=['Item Code'], keep='first')
print(f"After removing duplicate SKUs: {len(df)} rows\n")

print(f"{'='*70}")
print("PHASE 1: VARIANT DETECTION")
print(f"{'='*70}\n")

# Group products by base code to detect variants
base_code_groups = defaultdict(list)
for idx, row in df.iterrows():
    item_code = clean_value(row.get('Item Code'))
    if item_code:
        base_code = extract_base_code(item_code)
        base_code_groups[base_code].append(idx)

# Identify products with variants
products_with_variants = {base: indices for base, indices in base_code_groups.items() if len(indices) > 1}
print(f"Found {len(products_with_variants)} base codes with multiple variants")
print(f"Total variant products: {sum(len(v) for v in products_with_variants.values())}")
print(f"Single products: {len(df) - sum(len(v) for v in products_with_variants.values())}\n")

print(f"{'='*70}")
print("PHASE 2: PROCESSING LUMI ARC PRODUCTS")
print(f"{'='*70}\n")

products_to_insert = []
processed = 0
skipped = 0
variants_created = 0

# Statistics
stats = {
    'mounting_types': defaultdict(int),
    'applications': defaultdict(int),
    'categories': defaultdict(int),
    'series': defaultdict(int),
    'rgbw_products': 0,
    'with_power': 0,
    'with_lumens': 0,
    'with_cct': 0,
    'with_cri': 0,
    'with_ip': 0,
    'with_beam_angle': 0
}

# Track which rows have been processed (for variants)
processed_rows = set()

for idx, row in df.iterrows():
    try:
        item_code = clean_value(row.get('Item Code'))
        if not item_code or idx in processed_rows:
            continue
        
        base_code = extract_base_code(item_code)
        
        # Check if this product has variants
        is_parent_with_variants = base_code in products_with_variants
        
        if is_parent_with_variants:
            # This is a base product with variants - create configurator structure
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
                    'cct_value': extract_color_temp_value(v_row.get('Color Temp ')),
                    'body_finish': clean_value(v_row.get('Body Finish')),
                    'beam_angle': clean_value(v_row.get('Beam Angle')),
                    'image_url': clean_value(v_row.get('Image')),
                    'is_rgbw': is_rgbw_product(v_row.get('Color Temp '))
                }
                variant_skus.append(variant_sku)
                processed_rows.add(v_idx)
            
            variants_created += len(variant_skus)
            base_row = df.loc[variant_indices[0]]
        else:
            # Single product, no variants
            base_row = row
            variant_skus = []
            processed_rows.add(idx)
        
        # Extract all technical parameters
        power = clean_value(base_row.get('Power'))
        power_numeric = extract_numeric(power)
        lumen_output = clean_value(base_row.get('Lumen Output'))
        lumen_numeric = extract_numeric(lumen_output)
        cct = clean_value(base_row.get('Color Temp '))
        cct_value = extract_color_temp_value(cct)
        cri = clean_value(base_row.get('CRI'))
        beam_angle = clean_value(base_row.get('Beam Angle'))
        ip_rating = extract_ip_rating(base_row.get('IP Rate'))
        
        # RGBW detection
        is_rgbw = is_rgbw_product(cct)
        if is_rgbw:
            stats['rgbw_products'] += 1
        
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
        application = map_application(base_row.get('Range'), ip_rating, category, power_numeric)
        
        stats['mounting_types'][mounting_type] += 1
        stats['applications'][application] += 1
        stats['categories'][category] += 1 if category else 0
        stats['series'][series] += 1 if series else 0
        
        # Build comprehensive product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'base_code': base_code,
            'name': clean_value(base_row.get('Item Name')) or clean_value(base_row.get('Short Description')) or item_code,
            'short_description': clean_value(base_row.get('Short Description')),
            'description': clean_value(base_row.get('Description')),
            'brand': clean_value(base_row.get('Brand')) or 'LUMIBRIGHT',
            'sub_brand': clean_value(base_row.get('Sub Brand')) or 'LUMI ARC',
            'series': series,
            'category': category,
            'family': series,
            
            # Product type
            'product_type': 'configurable' if variant_skus else 'simple',
            'has_variants': bool(variant_skus),
            'variant_count': len(variant_skus),
            'variants': variant_skus if variant_skus else [],
            
            # Technical specs - ALL parameters
            'power': power,
            'power_numeric': power_numeric,
            'lumen_output': lumen_output,
            'lumen_numeric': lumen_numeric,
            'color_temp': cct,
            'cct_value': cct_value,
            'cri': cri,
            'cri_numeric': extract_numeric(cri),
            'beam_angle': beam_angle,
            'beam_angle_numeric': extract_numeric(beam_angle),
            'ip_rating': ip_rating,
            'input_voltage': clean_value(base_row.get('Input')),
            'light_source': clean_value(base_row.get('Light Source')),
            'lamp_type': clean_value(base_row.get('Lamp Type')),
            'life_time': clean_value(base_row.get('Life Time')),
            'working_temp': clean_value(base_row.get('Working Temp')),
            'power_factor': clean_value(base_row.get('Power Factor')),
            'operating_frequency': clean_value(base_row.get('Operating Frequency')),
            
            # RGBW/Color Changing
            'is_rgbw': is_rgbw,
            'color_changing': is_rgbw,
            
            # Output specs
            'output_voltage': clean_value(base_row.get('Output Voltage')),
            'output_current': clean_value(base_row.get('Output Current')),
            
            # Physical specs
            'dimension': clean_value(base_row.get('Dimension')),
            'cut_out': clean_value(base_row.get('Cut Out')),
            'material': clean_value(base_row.get('Material')),
            'body_finish': clean_value(base_row.get('Body Finish')),
            'reflector': clean_value(base_row.get('Reflector')),
            
            # Warranty
            'warranty': clean_value(base_row.get('Warranty ')) or '5 Years',
            'warranty_type': clean_value(base_row.get('Warranty Type ')),
            
            # Images
            'image_url': clean_value(base_row.get('Image')),
            'images': [clean_value(base_row.get('Image'))] if clean_value(base_row.get('Image')) else [],
            
            # Categorization - properly slugged
            'mounting_type': mounting_type,
            'mounting_type_slug': mounting_type,
            'application': application,
            'application_slugs': [application],
            'collection': 'lumi-arc',
            'collection_slug': 'lumi-arc',
            'category_slug': category.lower().replace(' ', '-') if category else None,
            'range': clean_value(base_row.get('Range')),
            
            # Metadata
            'remarks': clean_value(base_row.get('Remarks')),
            'variant_of': clean_value(base_row.get('Variant Of')),
            'art_no': clean_value(base_row.get('Art No')),
            'product_type_erp': clean_value(base_row.get('Product Type')),
            
            # Import tracking
            'source_file': 'lumiarc_erp_items_list.xlsx',
            'import_batch': datetime.now(timezone.utc).isoformat(),
            'import_type': 'lumi_arc_comprehensive',
            'is_lumi_arc': True,
            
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
    print(f"Inserting {len(products_to_insert)} LUMI ARC products...")
    
    db.products.insert_many(products_to_insert)
    print(f"✓ Successfully inserted {len(products_to_insert)} products!")
    
    # Print comprehensive statistics
    print(f"\n{'='*70}")
    print("LUMI ARC IMPORT STATISTICS")
    print(f"{'='*70}")
    
    print("\n📊 Technical Data Coverage:")
    print(f"  Products with Power: {stats['with_power']} ({stats['with_power']/processed*100:.1f}%)")
    print(f"  Products with Lumens: {stats['with_lumens']} ({stats['with_lumens']/processed*100:.1f}%)")
    print(f"  Products with CCT: {stats['with_cct']} ({stats['with_cct']/processed*100:.1f}%)")
    print(f"  Products with CRI: {stats['with_cri']} ({stats['with_cri']/processed*100:.1f}%)")
    print(f"  Products with IP Rating: {stats['with_ip']} ({stats['with_ip']/processed*100:.1f}%)")
    print(f"  Products with Beam Angle: {stats['with_beam_angle']} ({stats['with_beam_angle']/processed*100:.1f}%)")
    print(f"  RGBW/Color Changing Products: {stats['rgbw_products']}")
    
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
    for series, count in sorted(stats['series'].items(), key=lambda x: x[1], reverse=True):
        if series:
            print(f"  {series}: {count}")

print(f"\n{'='*70}")
print("✓ LUMI ARC COMPREHENSIVE IMPORT COMPLETE!")
print(f"{'='*70}")
