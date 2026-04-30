import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import uuid

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright']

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
        # Extract first number found
        match = re.search(r'(\d+\.?\d*)', str(value))
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def map_mounting_type(mounting, category, series):
    """Map product to mounting type"""
    mounting_str = str(mounting).lower() if mounting else ''
    category_str = str(category).lower() if category else ''
    series_str = str(series).lower() if series else ''
    
    combined = f"{mounting_str} {category_str} {series_str}"
    
    if 'track' in combined or 'spot' in combined:
        return 'track-spot'
    elif 'recess' in combined or 'downlight' in combined:
        return 'recessed-downlight'
    elif 'surface' in combined:
        return 'surface-mounted'
    elif 'pendant' in combined or 'suspend' in combined:
        return 'suspended-pendant'
    elif 'linear' in combined:
        return 'linear-system'
    elif 'magnetic' in combined:
        return 'magnetic-track'
    elif 'panel' in combined:
        return 'panel-light'
    elif 'wall' in combined and 'wash' in combined:
        return 'wall-washer'
    elif 'ground' in combined or 'inground' in combined or 'uplight' in combined:
        return 'ground-inground'
    elif 'pole' in combined or 'street' in combined:
        return 'pole-mounted'
    elif 'strip' in combined or 'tape' in combined or 'flex' in combined:
        return 'strip-tape'
    elif 'retrofit' in combined or 'conversion' in combined:
        return 'retrofit'
    
    return 'surface-mounted'  # default

def map_application(category, range_val, series):
    """Map product to application"""
    category_str = str(category).lower() if category else ''
    range_str = str(range_val).lower() if range_val else ''
    series_str = str(series).lower() if series else ''
    
    combined = f"{category_str} {range_str} {series_str}"
    
    if 'outdoor' in combined or range_str == 'outdoor':
        return 'outdoor'
    elif 'office' in combined or 'commercial' in combined:
        return 'office'
    elif 'retail' in combined or 'shop' in combined:
        return 'retail'
    elif 'hotel' in combined or 'hospitality' in combined or 'restaurant' in combined:
        return 'hospitality'
    elif 'residential' in combined or 'home' in combined:
        return 'residential'
    elif 'education' in combined or 'school' in combined:
        return 'education'
    elif 'healthcare' in combined or 'hospital' in combined:
        return 'healthcare'
    elif 'industrial' in combined or 'warehouse' in combined:
        return 'industrial'
    elif 'museum' in combined or 'gallery' in combined or 'art' in combined:
        return 'museum-gallery'
    
    # Default based on range
    if range_str == 'indoor':
        return 'office'
    elif range_str == 'outdoor':
        return 'outdoor'
    
    return 'office'  # default

def map_collection(sub_brand, series, category):
    """Map product to collection"""
    sub_brand_str = str(sub_brand).lower() if sub_brand else ''
    series_str = str(series).lower() if series else ''
    category_str = str(category).lower() if category else ''
    
    # Direct sub-brand mapping
    if 'pro' in sub_brand_str:
        return 'lumi-pro'
    elif 'outdoor' in sub_brand_str or 'outdoor' in category_str:
        return 'lumi-outdoor'
    elif 'retro' in sub_brand_str or 'retrofit' in category_str:
        return 'lumi-retro'
    elif 'flex' in sub_brand_str or 'strip' in category_str:
        return 'lumi-flex'
    elif 'tronix' in sub_brand_str or 'driver' in category_str:
        return 'lumi-tronix'
    elif 'deco' in sub_brand_str or 'decorative' in category_str:
        return 'lumi-deco'
    elif 'arc' in sub_brand_str or 'architectural' in series_str:
        return 'lumi-arc'
    elif 'sys' in sub_brand_str or 'system' in category_str or 'control' in category_str:
        return 'lumi-sys'
    elif 'ville' in sub_brand_str or 'street' in category_str:
        return 'lumi-ville'
    elif 'brick' in sub_brand_str or 'masonry' in category_str:
        return 'lumi-brick'
    elif 'solar' in sub_brand_str or 'solar' in category_str:
        return 'lumi-solar'
    
    # Default to lumi-indoor
    return 'lumi-indoor'

# Read Excel file
print("Reading Excel file...")
df = pd.read_excel('/app/lumibright_products.xlsx')

print(f"Total products in file: {len(df)}")
print("\nProcessing products...")

products_to_insert = []
processed = 0
skipped = 0

for idx, row in df.iterrows():
    try:
        # Skip disabled products
        if row.get('Disabled', 0) == 1:
            skipped += 1
            continue
        
        # Extract and clean values
        item_code = clean_value(row.get('Item Code'))
        if not item_code:
            skipped += 1
            continue
        
        # Build product document
        product = {
            '_id': str(uuid.uuid4()),
            'sku': item_code,
            'name': clean_value(row.get('Item Name')) or clean_value(row.get('Short Description')) or item_code,
            'short_description': clean_value(row.get('Short Description')),
            'description': clean_value(row.get('Description')),
            'brand': clean_value(row.get('Brand')) or 'LUMIBRIGHT',
            'series': clean_value(row.get('Series Name')),
            'category': clean_value(row.get('Category List')),
            
            # Technical specs
            'power': clean_value(row.get('Power')),
            'power_numeric': extract_numeric(row.get('Power')),
            'lumen_output': clean_value(row.get('Lumen Output')),
            'lumen_numeric': extract_numeric(row.get('Lumen Output')),
            'color_temp': clean_value(row.get('Color Temp ')),
            'cri': clean_value(row.get('CRI')),
            'beam_angle': clean_value(row.get('Beam Angle')),
            'ip_rating': clean_value(row.get('IP Rate')),
            'input_voltage': clean_value(row.get('Input')),
            'power_factor': clean_value(row.get('Power Factor')),
            'life_time': clean_value(row.get('Life Time')),
            'light_source': clean_value(row.get('Light Source')),
            'working_temp': clean_value(row.get('Working Temp')),
            'operating_frequency': clean_value(row.get('Operating Frequency')),
            
            # Physical specs
            'dimension': clean_value(row.get('Dimension')),
            'cut_out': clean_value(row.get('Cut Out')),
            'material': clean_value(row.get('Material')),
            'body_finish': clean_value(row.get('Body Finish')),
            'suspended_length': clean_value(row.get('Suspended Length')),
            
            # Warranty
            'warranty': clean_value(row.get('Warranty ')) or '5 Years',
            'warranty_type': clean_value(row.get('Warranty Type ')),
            
            # Images
            'image_url': clean_value(row.get('Image')),
            'images': [clean_value(row.get('Image'))] if clean_value(row.get('Image')) else [],
            
            # Categorization
            'mounting_type': map_mounting_type(
                row.get('Mounting'), 
                row.get('Category List'), 
                row.get('Series Name')
            ),
            'application': map_application(
                row.get('Category List'), 
                row.get('Range'), 
                row.get('Series Name')
            ),
            'collection': map_collection(
                row.get('Sub Brand'), 
                row.get('Series Name'), 
                row.get('Category List')
            ),
            'range': clean_value(row.get('Range')),
            
            # Metadata
            'sub_brand': clean_value(row.get('Sub Brand')),
            'variant_of': clean_value(row.get('Variant Of')),
            'remarks': clean_value(row.get('Remarks')),
            
            # Status
            'stock_status': 'in_stock',
            'featured': False,
            'created_at': None,
            'updated_at': None
        }
        
        products_to_insert.append(product)
        processed += 1
        
        if processed % 1000 == 0:
            print(f"Processed {processed} products...")
        
    except Exception as e:
        print(f"Error processing row {idx}: {str(e)}")
        skipped += 1
        continue

print(f"\nProcessing complete!")
print(f"Total processed: {processed}")
print(f"Total skipped: {skipped}")

# Insert into MongoDB
if products_to_insert:
    print(f"\nInserting {len(products_to_insert)} products into MongoDB...")
    
    # Clear existing products first
    result = db.products.delete_many({})
    print(f"Deleted {result.deleted_count} existing products")
    
    # Insert new products
    result = db.products.insert_many(products_to_insert)
    print(f"✓ Inserted {len(result.inserted_ids)} products successfully!")
    
    # Print distribution
    print("\n" + "="*60)
    print("PRODUCT DISTRIBUTION")
    print("="*60)
    
    # By mounting type
    mounting_counts = {}
    for p in products_to_insert:
        mt = p.get('mounting_type', 'unknown')
        mounting_counts[mt] = mounting_counts.get(mt, 0) + 1
    
    print("\nBy Mounting Type:")
    for mt, count in sorted(mounting_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {mt}: {count}")
    
    # By application
    app_counts = {}
    for p in products_to_insert:
        app = p.get('application', 'unknown')
        app_counts[app] = app_counts.get(app, 0) + 1
    
    print("\nBy Application:")
    for app, count in sorted(app_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {app}: {count}")
    
    # By collection
    col_counts = {}
    for p in products_to_insert:
        col = p.get('collection', 'unknown')
        col_counts[col] = col_counts.get(col, 0) + 1
    
    print("\nBy Collection:")
    for col, count in sorted(col_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {col}: {count}")

print("\n✓ IMPORT COMPLETE!")
