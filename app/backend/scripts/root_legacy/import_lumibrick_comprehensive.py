import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone
from collections import defaultdict
import argparse

load_dotenv('/app/backend/.env')

mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print(f"{'='*70}")
print("LUMI BRICK - COMPREHENSIVE IMPORT")
print("(Outdoor Brick Lights, Floor/Wall Recessed)")
print(f"{'='*70}\n")

# Parse arguments
parser = argparse.ArgumentParser(description='Import LUMI BRICK products')
parser.add_argument('--limit', type=int, default=None, help='Limit rows for POC testing (e.g., 30)')
parser.add_argument('--dry-run', action='store_true', help='Dry run mode (no DB writes)')
args = parser.parse_args()

POC_LIMIT = args.limit
DRY_RUN = args.dry_run

if POC_LIMIT:
    print(f"🧪 POC MODE: Processing only first {POC_LIMIT} rows\n")
if DRY_RUN:
    print(f"🔍 DRY RUN MODE: No database writes will be performed\n")

def clean_value(value):
    """Clean and normalize string values"""
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def slugify(text):
    """Convert text to URL-safe slug"""
    if not text:
        return None
    text = str(text).lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')

def extract_numeric(value):
    """Extract numeric value from string"""
    if not value:
        return None
    try:
        val_str = str(value).strip()
        val_str = re.sub(r'[Ww](?!\d)|lm|K|°|mm|hrs?|years?', '', val_str, flags=re.IGNORECASE)
        match = re.search(r'(\d+\.?\d*)', val_str)
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def extract_base_code(item_code):
    """Extract base product code from full SKU"""
    if not item_code:
        return None
    # Handle patterns like LBK1041.W.830.FRS.120 → LBK1041
    # or LBK6004.W.730.ALU.120 → LBK6004
    match = re.match(r'([A-Z]+\d+)', str(item_code).upper())
    if match:
        return match.group(1)
    return str(item_code).split('.')[0].split(' ')[0]

def map_mounting_type(mounting, category):
    """Map mounting type to slug"""
    mounting_str = str(mounting).lower() if mounting else ''
    category_str = str(category).lower() if category else ''
    
    combined = f"{mounting_str} {category_str}"
    
    if 'floor recessed' in combined or 'recessed floor' in combined:
        return 'floor-recessed'
    elif 'floor surface' in combined or 'surface floor' in combined:
        return 'floor-surface'
    elif 'wall recessed' in combined or 'recessed wall' in combined:
        return 'wall-recessed'
    elif 'wall surface' in combined or 'surface wall' in combined or 'wall' in combined:
        return 'wall-mounted'
    elif 'recessed' in combined:
        return 'recessed'
    elif 'surface' in combined:
        return 'surface-mounted'
    elif 'floor' in combined:
        return 'floor-recessed'
    
    # Default for brick lights
    return 'floor-recessed'

def map_application(category, range_val, series):
    """Map to application slugs - LUMI BRICK is primarily outdoor/architectural"""
    category_str = str(category).lower() if category else ''
    range_str = str(range_val).lower() if range_val else ''
    series_str = str(series).lower() if series else ''
    
    combined = f"{category_str} {range_str} {series_str}"
    
    # BRICK LIGHTS are outdoor/architectural by default
    applications = ['outdoor']
    
    # Add architectural if it's a design/facade product
    if 'facade' in combined or 'architectural' in combined or 'pavement' in combined:
        applications.append('architectural')
    
    return applications

def extract_specs(row):
    """Extract technical specifications from row"""
    specs = {}
    
    # Power
    power_val = clean_value(row.get('Power'))
    specs['power'] = power_val
    specs['power_numeric'] = extract_numeric(power_val)
    
    # Lumens
    lumen_val = clean_value(row.get('Lumen Output'))
    specs['lumen_output'] = lumen_val
    specs['lumen_numeric'] = extract_numeric(lumen_val)
    
    # Color Temperature
    cct_val = clean_value(row.get('Color Temp '))
    specs['color_temp'] = cct_val
    specs['color_temp_numeric'] = extract_numeric(cct_val)
    
    # CRI
    cri_val = clean_value(row.get('CRI'))
    specs['cri'] = cri_val
    specs['cri_numeric'] = extract_numeric(cri_val) if cri_val and '≥' not in str(cri_val) else None
    
    # Beam Angle
    beam_val = clean_value(row.get('Beam Angle'))
    specs['beam_angle'] = beam_val
    specs['beam_angle_numeric'] = extract_numeric(beam_val)
    
    # IP Rating
    ip_val = clean_value(row.get('IP Rate'))
    specs['ip_rating'] = ip_val
    
    # Input voltage
    input_val = clean_value(row.get('Input'))
    specs['input_voltage'] = input_val
    
    # Material
    material_val = clean_value(row.get('Material'))
    specs['material'] = material_val
    
    # Body Finish
    finish_val = clean_value(row.get('Body Finish'))
    specs['body_finish'] = finish_val
    
    # Dimensions
    dimension_val = clean_value(row.get('Dimension'))
    specs['dimension'] = dimension_val
    
    # Cut Out
    cutout_val = clean_value(row.get('Cut Out'))
    specs['cut_out'] = cutout_val
    
    # Light Source
    light_source_val = clean_value(row.get('Light Source'))
    specs['light_source'] = light_source_val
    
    # Lifetime
    lifetime_val = clean_value(row.get('Life Time'))
    specs['lifetime'] = lifetime_val
    
    # Power Factor
    pf_val = clean_value(row.get('Power Factor'))
    specs['power_factor'] = pf_val
    
    # Working Temperature
    temp_val = clean_value(row.get('Working Temp'))
    specs['working_temp'] = temp_val
    
    # Operating Frequency
    freq_val = clean_value(row.get('Operating Frequency'))
    specs['operating_frequency'] = freq_val
    
    # Output Voltage/Current (for drivers/transformers)
    output_voltage = clean_value(row.get('Output Voltage'))
    output_current = clean_value(row.get('Output Current'))
    if output_voltage:
        specs['output_voltage'] = output_voltage
    if output_current:
        specs['output_current'] = output_current
    
    return specs

# Read Excel
print("Reading LUMI BRICK Excel file...")
df = pd.read_excel('/app/lumibrick_erp_item_list.xlsx')
print(f"Total products in file: {len(df)}")

# Remove disabled
if 'Disabled' in df.columns:
    df = df[df['Disabled'] != 1]
    print(f"After removing disabled: {len(df)} rows")

# Remove duplicates
df = df.drop_duplicates(subset=['Item Code'], keep='first')
print(f"After removing duplicate SKUs: {len(df)} rows\n")

# Apply POC limit if set
if POC_LIMIT:
    df = df.head(POC_LIMIT)
    print(f"POC MODE: Limited to {len(df)} rows\n")

print(f"{'='*70}")
print("PHASE 1: VARIANT DETECTION")
print(f"{'='*70}\n")

# Group by base code to detect variants
base_code_groups = defaultdict(list)
variant_of_map = {}

for idx, row in df.iterrows():
    item_code = clean_value(row.get('Item Code'))
    variant_of = clean_value(row.get('Variant Of'))
    
    if item_code:
        base_code = extract_base_code(item_code)
        base_code_groups[base_code].append(idx)
        
        # Track explicit variant relationships
        if variant_of:
            variant_of_map[item_code] = variant_of

products_with_variants = {base: indices for base, indices in base_code_groups.items() if len(indices) > 1}
print(f"Found {len(products_with_variants)} base codes with multiple variants")
print(f"Total variant products: {sum(len(v) for v in products_with_variants.values())}")
print(f"Explicit 'Variant Of' relationships: {len(variant_of_map)}")
print(f"Single products: {len(df) - sum(len(v) for v in products_with_variants.values())}\n")

# Show sample variant groups
if products_with_variants:
    print("Sample variant groups:")
    for i, (base, indices) in enumerate(list(products_with_variants.items())[:3]):
        skus = [clean_value(df.loc[idx, 'Item Code']) for idx in indices]
        print(f"  {base}: {', '.join(skus[:5])}")
    print()

print(f"{'='*70}")
print("PHASE 2: PROCESSING BRICK LIGHTS")
print(f"{'='*70}\n")

products_to_upsert = []
processed = 0
skipped = 0
variants_created = 0
updated_existing = 0
new_inserts = 0

stats = {
    'mounting_types': defaultdict(int),
    'applications': defaultdict(int),
    'series': defaultdict(int),
    'with_specs': 0,
    'with_images': 0
}

processed_rows = set()

for idx, row in df.iterrows():
    try:
        item_code = clean_value(row.get('Item Code'))
        if not item_code or idx in processed_rows:
            continue
        
        base_code = extract_base_code(item_code)
        is_parent_with_variants = base_code in products_with_variants
        
        # Build variants list if this is a parent
        variant_skus = []
        if is_parent_with_variants:
            variant_indices = products_with_variants[base_code]
            
            for v_idx in variant_indices:
                v_row = df.loc[v_idx]
                v_sku = clean_value(v_row.get('Item Code'))
                
                # Extract variant-specific attributes
                variant_data = {
                    'sku': v_sku,
                    'name': clean_value(v_row.get('Item Name')) or clean_value(v_row.get('Short Description')),
                    'color_temp': clean_value(v_row.get('Color Temp ')),
                    'body_finish': clean_value(v_row.get('Body Finish')),
                    'dimension': clean_value(v_row.get('Dimension')),
                    'power': clean_value(v_row.get('Power')),
                    'beam_angle': clean_value(v_row.get('Beam Angle')),
                    'image_url': clean_value(v_row.get('Image'))
                }
                variant_skus.append(variant_data)
                processed_rows.add(v_idx)
            
            variants_created += len(variant_skus)
            base_row = df.loc[variant_indices[0]]  # Use first variant as base
        else:
            base_row = row
            processed_rows.add(idx)
        
        # Extract core fields
        category = clean_value(base_row.get('Category List'))
        name = clean_value(base_row.get('Item Name')) or clean_value(base_row.get('Short Description')) or item_code
        series = clean_value(base_row.get('Series Name'))
        range_val = clean_value(base_row.get('Range'))
        mounting = clean_value(base_row.get('Mounting'))
        
        # Map to standardized fields
        mounting_type_slug = map_mounting_type(mounting, category)
        application_slugs = map_application(category, range_val, series)
        
        # Extract technical specs
        specs = extract_specs(base_row)
        
        # Update stats
        stats['mounting_types'][mounting_type_slug] += 1
        for app in application_slugs:
            stats['applications'][app] += 1
        if series:
            stats['series'][series] += 1
        if specs.get('power_numeric') or specs.get('lumen_numeric'):
            stats['with_specs'] += 1
        if clean_value(base_row.get('Image')):
            stats['with_images'] += 1
        
        # Build product document
        product = {
            'sku': item_code,
            'base_code': base_code,
            'name': name,
            'short_description': clean_value(base_row.get('Short Description')),
            'description': clean_value(base_row.get('Description')),
            
            # Brand & Collection
            'brand': clean_value(base_row.get('Brand')) or 'LUMIBRIGHT',
            'sub_brand': clean_value(base_row.get('Sub Brand')) or 'LUMI BRICK',
            'collection': 'LUMI BRICK',
            'collection_slug': 'lumi-brick',
            
            # Series & Family
            'series': series,
            'family': series or base_code,
            
            # Category
            'category': category,
            'category_slug': slugify(category),
            
            # Product Type & Variants
            'product_type': 'configurable' if variant_skus else 'simple',
            'has_variants': bool(variant_skus),
            'variant_count': len(variant_skus),
            'variants': variant_skus if variant_skus else [],
            
            # Technical Specifications (both in nested object and top-level for search)
            'technical_specs': specs,
            'power': specs.get('power'),
            'power_numeric': specs.get('power_numeric'),
            'lumen_output': specs.get('lumen_output'),
            'lumen_numeric': specs.get('lumen_numeric'),
            'color_temp': specs.get('color_temp'),
            'color_temp_numeric': specs.get('color_temp_numeric'),
            'cri': specs.get('cri'),
            'beam_angle': specs.get('beam_angle'),
            'beam_angle_numeric': specs.get('beam_angle_numeric'),
            'ip_rating': specs.get('ip_rating'),
            'input_voltage': specs.get('input_voltage'),
            'light_source': specs.get('light_source'),
            'lifetime': specs.get('lifetime'),
            
            # Physical Properties
            'dimension': specs.get('dimension'),
            'cut_out': specs.get('cut_out'),
            'material': specs.get('material'),
            'body_finish': specs.get('body_finish'),
            
            # Mounting & Application
            'mounting_type': mounting,
            'mounting_type_slug': mounting_type_slug,
            'application_slugs': application_slugs,
            
            # Range & Environment
            'range': range_val,
            'working_temp': specs.get('working_temp'),
            
            # Warranty
            'warranty': clean_value(base_row.get('Warranty ')) or '5 Years',
            'warranty_type': clean_value(base_row.get('Warranty Type ')),
            
            # Images
            'image_url': clean_value(base_row.get('Image')),
            'images': [clean_value(base_row.get('Image'))] if clean_value(base_row.get('Image')) else [],
            
            # Additional Info
            'remarks': clean_value(base_row.get('Remarks')),
            'art_no': clean_value(base_row.get('Art No')),
            'lamp_type': clean_value(base_row.get('Lamp Type')),
            
            # Import Tracking
            'source_file': 'lumibrick_erp_item_list.xlsx',
            'import_batch': datetime.now(timezone.utc).isoformat(),
            'import_type': 'lumi_brick_comprehensive',
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'updated_at': datetime.now(timezone.utc)
        }
        
        # Check if product exists
        existing = db.products.find_one({'sku': item_code}) if not DRY_RUN else None
        
        if existing:
            # Preserve existing _id and created_at
            product['_id'] = existing['_id']
            if 'created_at' in existing:
                product['created_at'] = existing['created_at']
            else:
                product['created_at'] = datetime.now(timezone.utc)
            updated_existing += 1
        else:
            # New product
            product['_id'] = str(uuid.uuid4())
            product['created_at'] = datetime.now(timezone.utc)
            new_inserts += 1
        
        products_to_upsert.append(product)
        processed += 1
        
        if processed % 50 == 0:
            print(f"Processed {processed} products...")
    
    except Exception as e:
        print(f"❌ Error processing row {idx} ({row.get('Item Code', 'unknown')}): {str(e)}")
        skipped += 1
        continue

print(f"\nProcessing complete!")
print(f"Total processed: {processed}")
print(f"Total variants created: {variants_created}")
print(f"Total skipped: {skipped}")
print(f"Existing products to update: {updated_existing}")
print(f"New products to insert: {new_inserts}")

# Database Operations
if products_to_upsert and not DRY_RUN:
    print(f"\n{'='*70}")
    print(f"PHASE 3: DATABASE UPSERT")
    print(f"{'='*70}")
    print(f"Upserting {len(products_to_upsert)} BRICK LIGHT products...")
    
    # Bulk upsert by SKU
    for product in products_to_upsert:
        db.products.replace_one(
            {'sku': product['sku']},
            product,
            upsert=True
        )
    
    print(f"✓ Successfully upserted {len(products_to_upsert)} products!")
    
    print(f"\n{'='*70}")
    print("IMPORT STATISTICS")
    print(f"{'='*70}")
    
    print("\n🔧 By Mounting Type:")
    for mt, count in sorted(stats['mounting_types'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {mt}: {count}")
    
    print("\n🎨 By Application:")
    for app, count in sorted(stats['applications'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {app}: {count}")
    
    print("\n📦 By Series:")
    for ser, count in sorted(stats['series'].items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {ser}: {count}")
    
    print(f"\n📊 Quality Metrics:")
    print(f"  Products with technical specs: {stats['with_specs']}")
    print(f"  Products with images: {stats['with_images']}")
    
elif DRY_RUN:
    print(f"\n🔍 DRY RUN - No database changes made")
    print(f"Would have upserted {len(products_to_upsert)} products")

print(f"\n{'='*70}")
print(f"PHASE 4: VARIANT EXPANSION")
print(f"{'='*70}\n")

# Expand variants into individual SKU documents
if not DRY_RUN:
    expanded_count = 0
    
    # Find all parent products with variants
    parents = db.products.find({
        'collection_slug': 'lumi-brick',
        'has_variants': True,
        'variants': {'$exists': True, '$ne': []}
    })
    
    for parent in parents:
        for variant in parent.get('variants', []):
            variant_sku = variant.get('sku')
            if not variant_sku:
                continue
            
            # Check if this variant already exists as a separate product
            existing_variant = db.products.find_one({'sku': variant_sku})
            
            if existing_variant:
                # Update existing variant product
                db.products.update_one(
                    {'sku': variant_sku},
                    {'$set': {
                        'parent_sku': parent['sku'],
                        'base_code': parent['base_code'],
                        'family': parent.get('family'),
                        'series': parent.get('series'),
                        'is_variant': True,
                        'updated_at': datetime.now(timezone.utc)
                    }}
                )
            else:
                # Create new variant product document
                variant_product = {
                    '_id': str(uuid.uuid4()),
                    'sku': variant_sku,
                    'base_code': parent['base_code'],
                    'parent_sku': parent['sku'],
                    'name': variant.get('name') or parent['name'],
                    'short_description': parent.get('short_description'),
                    'description': parent.get('description'),
                    
                    # Inherit from parent
                    'brand': parent.get('brand'),
                    'sub_brand': parent.get('sub_brand'),
                    'collection': parent.get('collection'),
                    'collection_slug': parent.get('collection_slug'),
                    'series': parent.get('series'),
                    'family': parent.get('family'),
                    'category': parent.get('category'),
                    'category_slug': parent.get('category_slug'),
                    'mounting_type': parent.get('mounting_type'),
                    'mounting_type_slug': parent.get('mounting_type_slug'),
                    'application_slugs': parent.get('application_slugs'),
                    'range': parent.get('range'),
                    
                    # Variant-specific overrides
                    'color_temp': variant.get('color_temp') or parent.get('color_temp'),
                    'body_finish': variant.get('body_finish') or parent.get('body_finish'),
                    'dimension': variant.get('dimension') or parent.get('dimension'),
                    'power': variant.get('power') or parent.get('power'),
                    'beam_angle': variant.get('beam_angle') or parent.get('beam_angle'),
                    'image_url': variant.get('image_url') or parent.get('image_url'),
                    'images': [variant.get('image_url')] if variant.get('image_url') else parent.get('images', []),
                    
                    # Inherit technical specs with overrides
                    'technical_specs': parent.get('technical_specs', {}),
                    'lumen_output': parent.get('lumen_output'),
                    'lumen_numeric': parent.get('lumen_numeric'),
                    'ip_rating': parent.get('ip_rating'),
                    'input_voltage': parent.get('input_voltage'),
                    'light_source': parent.get('light_source'),
                    'lifetime': parent.get('lifetime'),
                    'material': parent.get('material'),
                    'cri': parent.get('cri'),
                    'warranty': parent.get('warranty'),
                    
                    # Metadata
                    'product_type': 'variant',
                    'is_variant': True,
                    'has_variants': False,
                    'source_file': parent.get('source_file'),
                    'import_batch': datetime.now(timezone.utc).isoformat(),
                    'stock_status': 'in_stock',
                    'featured': False,
                    'created_at': datetime.now(timezone.utc),
                    'updated_at': datetime.now(timezone.utc)
                }
                
                db.products.insert_one(variant_product)
            
            expanded_count += 1
    
    print(f"✓ Expanded {expanded_count} variant SKUs into individual searchable products")
else:
    print("🔍 DRY RUN - Skipping variant expansion")

print(f"\n{'='*70}")
print(f"PHASE 5: PRODUCT FAMILIES")
print(f"{'='*70}\n")

# Build product families from series
if not DRY_RUN:
    # Group products by series
    series_groups = defaultdict(list)
    
    brick_products = db.products.find({
        'collection_slug': 'lumi-brick',
        'series': {'$exists': True, '$ne': None}
    })
    
    for product in brick_products:
        series = product.get('series')
        if series:
            # Only include parent products or standalone products (not expanded variants)
            if product.get('product_type') in ['configurable', 'simple']:
                series_groups[series].append(product)
    
    # Create/update family documents
    families_updated = 0
    for series_name, products in series_groups.items():
        if not products:
            continue
        
        family_id = f"lumi-brick-{slugify(series_name)}"
        
        family_doc = {
            'family_id': family_id,
            'name': series_name,
            'collection': 'LUMI BRICK',
            'collection_slug': 'lumi-brick',
            'description': f"{series_name} series from LUMI BRICK collection",
            'product_count': len(products),
            'parent_product_ids': [p['_id'] for p in products],
            'parent_skus': [p['sku'] for p in products],
            'image_url': products[0].get('image_url') if products else None,
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
        
        # Upsert family
        db.families.replace_one(
            {'family_id': family_id},
            family_doc,
            upsert=True
        )
        
        # Update products with family_id
        for product in products:
            db.products.update_one(
                {'_id': product['_id']},
                {'$set': {'family_id': family_id}}
            )
        
        families_updated += 1
        print(f"  {series_name}: {len(products)} products")
    
    print(f"\n✓ Created/updated {families_updated} product families")
else:
    print("🔍 DRY RUN - Skipping family creation")

print(f"\n{'='*70}")
print("✓ LUMI BRICK COMPREHENSIVE IMPORT COMPLETE!")
print(f"{'='*70}")

# Final database counts
if not DRY_RUN:
    total_brick = db.products.count_documents({'collection_slug': 'lumi-brick'})
    parent_count = db.products.count_documents({'collection_slug': 'lumi-brick', 'has_variants': True})
    variant_count = db.products.count_documents({'collection_slug': 'lumi-brick', 'is_variant': True})
    family_count = db.families.count_documents({'collection_slug': 'lumi-brick'})
    
    print(f"\n📊 FINAL DATABASE STATE:")
    print(f"  Total LUMI BRICK products: {total_brick:,}")
    print(f"  Parent products (with variants): {parent_count:,}")
    print(f"  Expanded variant SKUs: {variant_count:,}")
    print(f"  Product families: {family_count:,}")
