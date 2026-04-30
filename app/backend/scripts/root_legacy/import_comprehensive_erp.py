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
print(f"Using database: {db_name}\n")

def clean_value(value):
    """Clean and normalize values"""
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric(value, field_name=''):
    """Extract numeric value from string with better parsing"""
    if not value:
        return None
    try:
        val_str = str(value).strip()
        # Remove common units
        val_str = val_str.replace('W', '').replace('w', '').replace('lm', '').replace('K', '')
        # Extract first number found
        match = re.search(r'(\d+\.?\d*)', val_str)
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def extract_base_code(item_code):
    """Extract base code from full SKU (e.g., LB1555 from LB1555.W.830.AGS.R)"""
    if not item_code:
        return None
    # Take first part before dot or space
    match = re.match(r'([A-Z]+\d+)', str(item_code).upper())
    if match:
        return match.group(1)
    return str(item_code).split('.')[0].split(' ')[0]

def extract_color_temp_value(cct_str):
    """Extract numeric CCT value"""
    if not cct_str:
        return None
    match = re.search(r'(\d+)K?', str(cct_str))
    if match:
        return int(match.group(1))
    return None

def map_mounting_type(category, mounting):
    """Map products to mounting type slugs"""
    category_str = str(category).lower() if category else ''
    mounting_str = str(mounting).lower() if mounting else ''
    
    combined = f"{category_str} {mounting_str}"
    
    # Track/Spot lights
    if 'track light' in category_str or 'spot light' in category_str:
        return 'track-spot'
    
    # Recessed downlights
    if 'down light' in category_str or 'downlight' in category_str:
        return 'recessed-downlight'
    
    # Surface mounted
    if 'surface' in combined or 'ceiling' in combined:
        return 'surface-mounted'
    
    # Pendant/Suspended
    if 'pendant' in category_str or 'suspended' in combined or 'suspend' in mounting_str:
        return 'suspended-pendant'
    
    # Linear systems
    if 'linear' in combined or 'modular' in category_str:
        return 'linear-system'
    
    # Magnetic track
    if 'magnetic' in category_str:
        return 'magnetic-track'
    
    # Panel lights
    if 'panel' in category_str:
        return 'panel-light'
    
    # Wall washers
    if 'wall washer' in category_str:
        return 'wall-washer'
    
    # In-ground/Ground mounted
    if 'inground' in category_str or 'in-ground' in category_str or 'ground' in combined:
        return 'ground-inground'
    
    # Bollard/Pole mounted
    if 'bollard' in category_str or 'pole' in combined or 'garden' in category_str:
        return 'pole-mounted'
    
    # Wall lights
    if 'wall light' in category_str or 'wall lamp' in category_str:
        return 'wall-mounted'
    
    # Flood lights
    if 'flood' in category_str:
        return 'outdoor-flood'
    
    # Task lights
    if 'task' in category_str:
        return 'task-light'
    
    # Strip/Tape
    if 'strip' in category_str or 'tape' in category_str or 'flex' in category_str:
        return 'strip-tape'
    
    # Accessories
    if 'accessor' in category_str:
        return 'accessory'
    
    # Default
    return 'surface-mounted'

def map_application(range_val, ip_rating, category):
    """Determine primary application"""
    range_str = str(range_val).lower() if range_val else ''
    ip_str = str(ip_rating).lower() if ip_rating else ''
    category_str = str(category).lower() if category else ''
    
    # Outdoor if explicit or high IP
    if 'outdoor' in range_str or 'ip6' in ip_str or any(x in category_str for x in ['bollard', 'garden', 'inground', 'flood']):
        return 'outdoor'
    
    # Retail for track/spot
    if 'track' in category_str or 'spot' in category_str:
        return 'retail'
    
    # Hospitality for decorative/pendant
    if 'pendant' in category_str or 'wall light' in category_str:
        return 'hospitality'
    
    # Office for general indoor
    return 'office'

def map_collection(sub_brand, series, category):
    """Map product to collection"""
    sub_brand_str = str(sub_brand).lower() if sub_brand else ''
    series_str = str(series).lower() if series else ''
    category_str = str(category).lower() if category else ''
    
    # Outdoor collection
    if any(x in category_str for x in ['bollard', 'garden', 'inground', 'flood', 'outdoor']):
        return 'lumi-outdoor'
    
    # Decorative collection
    if any(x in category_str for x in ['pendant', 'chandelier']):
        return 'lumi-deco'
    
    # Track/Spot -> Pro
    if any(x in category_str for x in ['track', 'spot', 'magnetic']):
        return 'lumi-pro'
    
    # Downlights -> Indoor
    if 'down light' in category_str:
        return 'lumi-indoor'
    
    # Wall washers -> Arc (architectural)
    if 'wall washer' in category_str:
        return 'lumi-arc'
    
    # Accessories -> Sys
    if 'accessor' in category_str:
        return 'lumi-sys'
    
    # Default to pro
    return 'lumi-pro'

def extract_ip_rating(ip_val):
    """Extract IP rating"""
    if not ip_val:
        return None
    match = re.search(r'IP\s*(\d+)', str(ip_val), re.IGNORECASE)
    if match:
        return f"IP{match.group(1)}"
    return None

# Read Excel file
print("="*70)
print("COMPREHENSIVE ERP IMPORT")
print("="*70)
print("Reading Excel file...")
df = pd.read_excel('/app/lumibright_items_erp_file.xlsx')

print(f"Total rows in file: {len(df)}")
print(f"Total columns: {len(df.columns)}")

# Remove disabled products upfront
if 'Disabled' in df.columns:
    df = df[df['Disabled'] != 1]
    print(f"After removing disabled: {len(df)} rows")

# Remove duplicates by Item Code (keep first occurrence)
df = df.drop_duplicates(subset=['Item Code'], keep='first')
print(f"After removing duplicate SKUs: {len(df)} rows\n")

print("="*70)
print("PHASE 1: VARIANT DETECTION")
print("="*70)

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

print("="*70)
print("PHASE 2: PROCESSING PRODUCTS")
print("="*70)

products_to_insert = []
processed = 0
skipped = 0
variants_created = 0

# Statistics
stats = {
    'mounting_types': defaultdict(int),
    'collections': defaultdict(int),
    'categories': defaultdict(int),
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
                    'image_url': clean_value(v_row.get('Image'))
                }
                variant_skus.append(variant_sku)
                processed_rows.add(v_idx)
            
            variants_created += len(variant_skus)
            
            # Use first variant as base for shared specs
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
        application = map_application(base_row.get('Range'), ip_rating, category)
        collection = map_collection(base_row.get('Sub Brand'), series, category)
        
        stats['mounting_types'][mounting_type] += 1
        stats['collections'][collection] += 1
        stats['categories'][category] += 1 if category else 0
        
        # Build comprehensive product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'base_code': base_code,
            'name': clean_value(base_row.get('Item Name')) or clean_value(base_row.get('Short Description')) or item_code,
            'short_description': clean_value(base_row.get('Short Description')),
            'description': clean_value(base_row.get('Description')),
            'brand': clean_value(base_row.get('Brand')) or 'LUMIBRIGHT',
            'sub_brand': clean_value(base_row.get('Sub Brand')),
            'series': series,
            'category': category,
            'family': series,  # Use series as family
            
            # Product type
            'product_type': 'configurable' if variant_skus else 'simple',
            'has_variants': bool(variant_skus),
            'variant_count': len(variant_skus),
            
            # Variants (for configurator)
            'variants': variant_skus if variant_skus else [],
            
            # Technical specs - ALL parameters
            'power': power,
            'power_numeric': power_numeric,
            'lumen_output': lumen_output,
            'lumen_numeric': lumen_numeric,
            'color_temp': cct,
            'cct_value': cct_value,
            'cri': cri,
            'beam_angle': beam_angle,
            'ip_rating': ip_rating,
            'input_voltage': clean_value(base_row.get('Input')),
            'light_source': clean_value(base_row.get('Light Source')),
            'lamp_type': clean_value(base_row.get('Lamp Type')),
            'life_time': clean_value(base_row.get('Life Time')),
            'working_temp': clean_value(base_row.get('Working Temp')),
            'power_factor': clean_value(base_row.get('Power Factor')),
            'operating_frequency': clean_value(base_row.get('Operating Frequency')),
            
            # Output specs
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
            
            # Categorization - properly slugged for frontend
            'mounting_type': mounting_type,
            'mounting_type_slug': mounting_type,
            'application': application,
            'application_slugs': [application],
            'collection': collection,
            'collection_slug': collection,
            'category_slug': category.lower().replace(' ', '-') if category else None,
            'range': clean_value(base_row.get('Range')),
            
            # Metadata
            'remarks': clean_value(base_row.get('Remarks')),
            'variant_of': clean_value(base_row.get('Variant Of')),
            'art_no': clean_value(base_row.get('Art No')),
            'product_type_erp': clean_value(base_row.get('Product Type')),
            
            # Import tracking
            'source_file': 'lumibright_items_erp_file.xlsx',
            'import_batch': datetime.now(timezone.utc).isoformat(),
            'import_type': 'comprehensive_erp',
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc)
        }
        
        products_to_insert.append(product)
        processed += 1
        
        if processed % 1000 == 0:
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
    print(f"Inserting {len(products_to_insert)} products into {db_name}...")
    
    # Insert in batches for better performance
    batch_size = 1000
    for i in range(0, len(products_to_insert), batch_size):
        batch = products_to_insert[i:i+batch_size]
        db.products.insert_many(batch)
        print(f"  Inserted batch {i//batch_size + 1} ({len(batch)} products)")
    
    print(f"✓ Successfully inserted {len(products_to_insert)} products!")
    
    # Print comprehensive statistics
    print(f"\n{'='*70}")
    print("IMPORT STATISTICS")
    print(f"{'='*70}")
    
    print("\n📊 Technical Data Coverage:")
    print(f"  Products with Power: {stats['with_power']} ({stats['with_power']/processed*100:.1f}%)")
    print(f"  Products with Lumens: {stats['with_lumens']} ({stats['with_lumens']/processed*100:.1f}%)")
    print(f"  Products with CCT: {stats['with_cct']} ({stats['with_cct']/processed*100:.1f}%)")
    print(f"  Products with CRI: {stats['with_cri']} ({stats['with_cri']/processed*100:.1f}%)")
    print(f"  Products with IP Rating: {stats['with_ip']} ({stats['with_ip']/processed*100:.1f}%)")
    print(f"  Products with Beam Angle: {stats['with_beam_angle']} ({stats['with_beam_angle']/processed*100:.1f}%)")
    
    print("\n🏷️  By Collection:")
    for coll, count in sorted(stats['collections'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {coll}: {count}")
    
    print("\n🔧 By Mounting Type (Top 15):")
    for mt, count in sorted(stats['mounting_types'].items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {mt}: {count}")
    
    print("\n📦 By Category (Top 15):")
    for cat, count in sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True)[:15]:
        if cat:
            print(f"  {cat}: {count}")
    
    # Final database state
    total_in_db = db.products.count_documents({})
    print(f"\n{'='*70}")
    print(f"FINAL DATABASE STATE")
    print(f"{'='*70}")
    print(f"Total products in database: {total_in_db}")
    print(f"Products with variants: {sum(1 for p in products_to_insert if p['has_variants'])}")
    print(f"Total variant SKUs created: {variants_created}")

print("\n✓ COMPREHENSIVE ERP IMPORT COMPLETE!")
