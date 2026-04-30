import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime, timezone

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]
print(f"Using database: {db_name}")

def clean_value(value):
    """Clean and normalize values"""
    if pd.isna(value) or value == 'NaN' or str(value).strip() == '':
        return None
    return str(value).strip()

def extract_numeric(value):
    """Extract numeric value from string"""
    if not value:
        return None
    try:
        match = re.search(r'(\d+\.?\d*)', str(value))
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def map_mounting_type(category, mounting):
    """Map LUMI DECO products to mounting type"""
    category_str = str(category).lower() if category else ''
    mounting_str = str(mounting).lower() if mounting else ''
    
    combined = f"{category_str} {mounting_str}"
    
    # Suspended/Pendant lights
    if any(x in combined for x in ['suspended lamp', 'pendant light', 'pendant']):
        return 'suspended-pendant'
    
    # Wall lights
    if 'wall light' in category_str or 'wall lamp' in category_str or 'wall mounted' in mounting_str:
        return 'wall-mounted'
    
    # Ceiling lights (check for recessed specifically)
    if 'ceiling' in combined:
        if 'recessed' in combined or 'recess' in combined or 'downlight' in combined:
            return 'recessed-downlight'
        return 'surface-mounted'
    
    # Floor lamps
    if 'floor lamp' in category_str:
        return 'floor-lamp'
    
    # Table lamps
    if 'table lamp' in category_str:
        return 'table-lamp'
    
    # Picture lights
    if 'picture light' in category_str:
        return 'picture-light'
    
    # Modular/Linear systems
    if 'modular' in category_str or 'system' in category_str:
        return 'linear-system'
    
    # Default to surface-mounted for decorative items
    return 'surface-mounted'

def map_application(range_val, ip_rating, category):
    """Determine primary application for decorative lighting"""
    range_str = str(range_val).lower() if range_val else ''
    ip_str = str(ip_rating).lower() if ip_rating else ''
    category_str = str(category).lower() if category else ''
    
    # Outdoor if high IP or explicit outdoor range
    if 'outdoor' in range_str or 'ip6' in ip_str:
        return 'outdoor'
    
    # Hospitality for decorative suspended/pendant lamps
    if any(x in category_str for x in ['suspended lamp', 'pendant light', 'wall light']):
        return 'hospitality'
    
    # Picture lights for museums/galleries
    if 'picture light' in category_str:
        return 'museum-gallery'
    
    # Default to residential for decorative lighting
    return 'residential'

def extract_ip_rating(ip_val):
    """Extract IP rating"""
    if not ip_val:
        return None
    match = re.search(r'IP\s*(\d+)', str(ip_val), re.IGNORECASE)
    if match:
        return f"IP{match.group(1)}"
    return None

# Read Excel file
print("Reading LUMI DECO Excel file...")
df = pd.read_excel('/app/lumideco_products.xlsx')

print(f"Total products in file: {len(df)}")
print("\nProcessing LUMI DECO products...")

products_to_insert = []
processed = 0
skipped = 0

# Statistics
stats = {
    'mounting_types': {},
    'categories': {},
    'series': {}
}

for idx, row in df.iterrows():
    try:
        # Skip disabled products
        if row.get('Disabled', 0) == 1:
            skipped += 1
            continue
        
        item_code = clean_value(row.get('Item Code'))
        if not item_code:
            skipped += 1
            continue
        
        # Extract key specifications
        ip_rating = extract_ip_rating(row.get('IP Rate'))
        power = clean_value(row.get('Power'))
        power_numeric = extract_numeric(power)
        category = clean_value(row.get('Category List'))
        
        # Map mounting type and application
        mounting_type = map_mounting_type(category, row.get('Mounting'))
        application = map_application(row.get('Range'), ip_rating, category)
        
        # Track stats
        stats['mounting_types'][mounting_type] = stats['mounting_types'].get(mounting_type, 0) + 1
        if category:
            stats['categories'][category] = stats['categories'].get(category, 0) + 1
        series = clean_value(row.get('Series Name'))
        if series:
            stats['series'][series] = stats['series'].get(series, 0) + 1
        
        # Build product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'name': clean_value(row.get('Item Name')) or clean_value(row.get('Short Description')) or item_code,
            'short_description': clean_value(row.get('Short Description')),
            'description': clean_value(row.get('Description')),
            'brand': clean_value(row.get('Brand')) or 'LUMIDECO',
            'sub_brand': clean_value(row.get('Sub Brand')),
            'series': series,
            'category': category,
            
            # Product type classification
            'product_type': 'decorative_fixture',
            'is_component': False,
            'is_complete_fixture': True,
            
            # Technical specs
            'power': power,
            'power_numeric': power_numeric,
            'lumen_output': clean_value(row.get('Lumen Output')),
            'lumen_numeric': extract_numeric(row.get('Lumen Output')),
            'color_temp': clean_value(row.get('Color Temp ')),
            'cri': clean_value(row.get('CRI')),
            'beam_angle': clean_value(row.get('Beam Angle')),
            'ip_rating': ip_rating,
            'input_voltage': clean_value(row.get('Input')),
            'light_source': clean_value(row.get('Light Source')),
            'lamp_type': clean_value(row.get('Lamp Type')),
            'life_time': clean_value(row.get('Life Time')),
            'working_temp': clean_value(row.get('Working Temp')),
            'power_factor': clean_value(row.get('Power Factor')),
            'operating_frequency': clean_value(row.get('Operating Frequency')),
            
            # Physical specs
            'dimension': clean_value(row.get('Dimension')),
            'cut_out': clean_value(row.get('Cut Out')),
            'material': clean_value(row.get('Material')),
            'body_finish': clean_value(row.get('Body Finish')),
            'suspended_length': clean_value(row.get('Suspended Length')),
            
            # Decorative-specific specs
            'shade_finish': clean_value(row.get('Shade Finish')),
            'shade_material': clean_value(row.get('Shade Material')),
            'reflector': clean_value(row.get('Reflector')),
            
            # Output specs (for some decorative items)
            'output_voltage': clean_value(row.get('Output Voltage')),
            'output_current': clean_value(row.get('Output Current')),
            
            # Warranty
            'warranty': clean_value(row.get('Warranty ')) or '5 Years',
            'warranty_type': clean_value(row.get('Warranty Type ')),
            
            # Images
            'image_url': clean_value(row.get('Image')),
            'images': [clean_value(row.get('Image'))] if clean_value(row.get('Image')) else [],
            
            # Categorization
            'mounting_type': mounting_type,
            'application': application,
            'collection': 'lumi-deco',  # Force LUMI DECO collection
            'range': clean_value(row.get('Range')),
            
            # Metadata
            'remarks': clean_value(row.get('Remarks')),
            'variant_of': clean_value(row.get('Variant Of')),
            'art_no': clean_value(row.get('Art No')),
            'sub_category': clean_value(row.get('Sub Category (Sub Category multiselect)')),
            'product_type_erp': clean_value(row.get('Product Type')),
            
            # Import metadata
            'source_file': 'lumideco_products.xlsx',
            'import_batch': datetime.now(timezone.utc).isoformat(),
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'is_lumideco': True,
            'created_at': datetime.now(timezone.utc),
            'updated_at': datetime.now(timezone.utc)
        }
        
        products_to_insert.append(product)
        processed += 1
        
        if processed % 200 == 0:
            print(f"Processed {processed} products...")
        
    except Exception as e:
        print(f"Error processing row {idx} ({row.get('Item Code', 'unknown')}): {str(e)}")
        skipped += 1
        continue

print(f"\nProcessing complete!")
print(f"Total processed: {processed}")
print(f"Total skipped: {skipped}")

# Insert into MongoDB
if products_to_insert:
    print(f"\nInserting {len(products_to_insert)} LUMI DECO products...")
    
    # Insert new products (append to catalog, don't delete existing)
    result = db.products.insert_many(products_to_insert)
    print(f"✓ Inserted {len(result.inserted_ids)} products successfully!")
    
    # Print statistics
    print("\n" + "="*70)
    print("LUMI DECO PRODUCT STATISTICS")
    print("="*70)
    
    print("\nBy Mounting Type:")
    for mt, count in sorted(stats['mounting_types'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {mt}: {count}")
    
    print("\nBy Category (Top 10):")
    for cat, count in sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {cat}: {count}")
    
    print("\nBy Series (Top 15):")
    for ser, count in sorted(stats['series'].items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {ser}: {count}")
    
    # Application distribution
    app_counts = {}
    for p in products_to_insert:
        app = p.get('application')
        if app:
            app_counts[app] = app_counts.get(app, 0) + 1
    
    print("\nBy Application:")
    for app, count in sorted(app_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {app}: {count}")

print("\n✓ LUMI DECO IMPORT COMPLETE!")
print("\nDatabase totals:")
print(f"  Total products: {db.products.count_documents({})}")
print(f"  LUMI DECO products: {db.products.count_documents({'collection': 'lumi-deco'})}")
