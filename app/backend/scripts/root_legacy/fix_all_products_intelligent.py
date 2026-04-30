import pandas as pd
import re
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from datetime import datetime, timezone
from collections import defaultdict

load_dotenv('/app/backend/.env')

# Connect to MongoDB
mongo_url = os.getenv('MONGO_URL')
client = MongoClient(mongo_url)
db_name = os.getenv('DB_NAME', 'lumibright_cms')
db = client[db_name]

print(f"{'='*70}")
print("INTELLIGENT PRODUCT FIX & ENHANCEMENT")
print(f"{'='*70}\n")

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
        val_str = str(value).strip()
        val_str = val_str.replace('W', '').replace('w', '').replace('lm', '').replace('K', '')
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

def extract_ip_rating(ip_val):
    """Extract IP rating"""
    if not ip_val:
        return None
    match = re.search(r'IP\s*(\d+)', str(ip_val), re.IGNORECASE)
    if match:
        return f"IP{match.group(1)}"
    return None

def intelligent_application_mapping(category, range_val, ip_rating, mounting_type, keywords):
    """
    Intelligent application mapping using multiple signals
    """
    category_lower = str(category).lower() if category else ''
    range_lower = str(range_val).lower() if range_val else ''
    ip_str = str(ip_rating).lower() if ip_rating else ''
    mounting_lower = str(mounting_type).lower() if mounting_type else ''
    keywords_lower = keywords.lower() if keywords else ''
    
    combined = f"{category_lower} {range_lower} {mounting_lower} {keywords_lower}"
    
    # OUTDOOR applications
    if 'outdoor' in range_lower or 'ip6' in ip_str:
        # Specific outdoor subcategories
        if any(x in combined for x in ['garden', 'bollard', 'landscape', 'path']):
            return 'landscape'
        elif any(x in combined for x in ['inground', 'uplight', 'ground']):
            return 'landscape'
        elif any(x in combined for x in ['flood', 'projector', 'facade', 'wall washer']):
            return 'facade'
        elif any(x in combined for x in ['underwater', 'pool', 'fountain']):
            return 'landscape'
        elif any(x in combined for x in ['street', 'pole', 'industrial']):
            return 'industrial'
        else:
            return 'outdoor'
    
    # EDUCATION - classrooms, schools, universities
    if any(x in combined for x in ['school', 'classroom', 'university', 'education', 'library']):
        return 'education'
    
    # HEALTHCARE - hospitals, clinics, medical
    if any(x in combined for x in ['hospital', 'medical', 'clinic', 'healthcare', 'surgery']):
        return 'healthcare'
    
    # INDUSTRIAL - warehouses, factories
    if any(x in combined for x in ['industrial', 'warehouse', 'factory', 'high bay']):
        return 'industrial'
    
    # RETAIL - shops, showrooms, track lighting
    if any(x in combined for x in ['retail', 'shop', 'showroom', 'display', 'track', 'spot']):
        return 'retail'
    
    # HOSPITALITY - hotels, restaurants, bars
    if any(x in combined for x in ['hotel', 'restaurant', 'bar', 'hospitality', 'pendant', 'decorative', 'chandelier']):
        return 'hospitality'
    
    # MUSEUM/GALLERY - art, exhibition
    if any(x in combined for x in ['museum', 'gallery', 'art', 'exhibition', 'picture light']):
        return 'museum-gallery'
    
    # RESIDENTIAL - homes, apartments
    if any(x in combined for x in ['residential', 'home', 'apartment', 'bedroom', 'living']):
        return 'residential'
    
    # OFFICE - commercial, workspace (default for many indoor downlights/panels)
    if any(x in combined for x in ['office', 'commercial', 'workspace', 'down light', 'panel', 'ceiling']):
        return 'office'
    
    # ARCHITECTURAL - feature lighting, wall washers
    if any(x in combined for x in ['architectural', 'feature', 'accent', 'cove']):
        return 'architectural'
    
    # Default based on category
    if 'down light' in category_lower or 'panel' in category_lower:
        return 'office'
    elif 'wall light' in category_lower or 'suspended' in category_lower:
        return 'hospitality'
    elif 'track' in category_lower or 'spot' in category_lower:
        return 'retail'
    
    # Final fallback
    return 'office'

def intelligent_mounting_type(category, mounting):
    """Map to mounting type slug"""
    category_str = str(category).lower() if category else ''
    mounting_str = str(mounting).lower() if mounting else ''
    combined = f"{category_str} {mounting_str}"
    
    if 'track light' in category_str or 'spot light' in category_str:
        return 'track-spot'
    elif 'down light' in category_str or 'downlight' in category_str or 'recessed' in combined:
        return 'recessed-downlight'
    elif 'surface' in combined or 'ceiling' in combined:
        return 'surface-mounted'
    elif 'pendant' in category_str or 'suspended' in combined or 'suspend' in mounting_str:
        return 'suspended-pendant'
    elif 'linear' in combined or 'modular' in category_str:
        return 'linear-system'
    elif 'magnetic' in category_str:
        return 'magnetic-track'
    elif 'panel' in category_str:
        return 'panel-light'
    elif 'wall washer' in category_str:
        return 'wall-washer'
    elif 'inground' in category_str or 'in-ground' in category_str or 'ground' in combined:
        return 'ground-inground'
    elif 'bollard' in category_str or 'pole' in combined or 'garden' in category_str:
        return 'pole-mounted'
    elif 'wall light' in category_str or 'wall lamp' in category_str:
        return 'wall-mounted'
    elif 'flood' in category_str:
        return 'outdoor-flood'
    elif 'task' in category_str:
        return 'task-light'
    elif 'strip' in category_str or 'tape' in category_str or 'flex' in category_str:
        return 'strip-tape'
    elif 'accessor' in category_str or 'driver' in category_str:
        return 'accessory'
    elif 'floor lamp' in category_str:
        return 'floor-lamp'
    elif 'table lamp' in category_str:
        return 'table-lamp'
    elif 'picture light' in category_str:
        return 'picture-light'
    
    return 'surface-mounted'

# PHASE 1: Fix products with NO application
print(f"{'='*70}")
print("PHASE 1: FIXING MISSING APPLICATIONS")
print(f"{'='*70}\n")

products_no_app = list(db.products.find({
    '$or': [
        {'application': {'$exists': False}},
        {'application': None},
        {'application': ''}
    ]
}, {
    'category': 1, 'range': 1, 'ip_rating': 1,
    'mounting_type': 1, 'mounting_type_slug': 1,
    'name': 1, 'description': 1, 'remarks': 1
}))

print(f"Found {len(products_no_app)} products without application")

updated_apps = 0
for product in products_no_app:
    # Build keywords from name, description, remarks
    keywords = ' '.join(filter(None, [
        product.get('name', ''),
        product.get('description', ''),
        product.get('remarks', '')
    ]))
    
    new_app = intelligent_application_mapping(
        product.get('category'),
        product.get('range'),
        product.get('ip_rating'),
        product.get('mounting_type') or product.get('mounting_type_slug'),
        keywords
    )
    
    db.products.update_one(
        {'_id': product['_id']},
        {'$set': {
            'application': new_app,
            'application_slugs': [new_app],
            'updated_at': datetime.now(timezone.utc)
        }}
    )
    updated_apps += 1
    
    if updated_apps % 500 == 0:
        print(f"  Updated {updated_apps} products...")

print(f"✓ Updated applications for {updated_apps} products\n")

# PHASE 2: Fix products with NO mounting_type_slug
print(f"{'='*70}")
print("PHASE 2: FIXING MISSING MOUNTING TYPES")
print(f"{'='*70}\n")

products_no_mounting = list(db.products.find({
    '$or': [
        {'mounting_type_slug': {'$exists': False}},
        {'mounting_type_slug': None},
        {'mounting_type_slug': ''}
    ]
}, {
    'category': 1, 'mounting': 1, 'mounting_type': 1
}))

print(f"Found {len(products_no_mounting)} products without mounting_type_slug")

updated_mounting = 0
for product in products_no_mounting:
    new_mounting = intelligent_mounting_type(
        product.get('category'),
        product.get('mounting') or product.get('mounting_type')
    )
    
    db.products.update_one(
        {'_id': product['_id']},
        {'$set': {
            'mounting_type': new_mounting,
            'mounting_type_slug': new_mounting,
            'updated_at': datetime.now(timezone.utc)
        }}
    )
    updated_mounting += 1
    
    if updated_mounting % 500 == 0:
        print(f"  Updated {updated_mounting} products...")

print(f"✓ Updated mounting types for {updated_mounting} products\n")

# PHASE 3: Enhance technical specs from Excel for products that are missing data
print(f"{'='*70}")
print("PHASE 3: ENHANCING TECHNICAL SPECS FROM EXCEL")
print(f"{'='*70}\n")

# Load Excel files
df_main = pd.read_excel('/app/lumibright_items_erp_file.xlsx')
df_lumideco = pd.read_excel('/app/lumideco_products.xlsx')

# Combine into lookup dictionary by Item Code
excel_lookup = {}

for df, source in [(df_main, 'main'), (df_lumideco, 'lumideco')]:
    for _, row in df.iterrows():
        item_code = clean_value(row.get('Item Code'))
        if item_code:
            excel_lookup[item_code] = {
                'power': clean_value(row.get('Power')),
                'power_numeric': extract_numeric(row.get('Power')),
                'lumen_output': clean_value(row.get('Lumen Output')),
                'lumen_numeric': extract_numeric(row.get('Lumen Output')),
                'color_temp': clean_value(row.get('Color Temp ')),
                'cct_value': extract_cct_value(row.get('Color Temp ')),
                'cri': clean_value(row.get('CRI')),
                'beam_angle': clean_value(row.get('Beam Angle')),
                'ip_rating': extract_ip_rating(row.get('IP Rate')),
                'input_voltage': clean_value(row.get('Input')),
                'dimension': clean_value(row.get('Dimension')),
                'source': source
            }

print(f"Built lookup table with {len(excel_lookup)} SKUs from Excel files")

# Find products with missing specs
products_missing_specs = list(db.products.find({
    '$or': [
        {'power_numeric': None},
        {'lumen_numeric': None},
        {'cct_value': None},
        {'ip_rating': None}
    ]
}, {'sku': 1, 'power_numeric': 1, 'lumen_numeric': 1, 'cct_value': 1, 'ip_rating': 1}))

print(f"Found {len(products_missing_specs)} products with incomplete specs")

enhanced = 0
for product in products_missing_specs:
    sku = product.get('sku')
    if sku and sku in excel_lookup:
        excel_data = excel_lookup[sku]
        
        # Build update - only update fields that are currently empty/None
        update_fields = {}
        
        if not product.get('power_numeric') and excel_data.get('power_numeric'):
            update_fields['power'] = excel_data['power']
            update_fields['power_numeric'] = excel_data['power_numeric']
        
        if not product.get('lumen_numeric') and excel_data.get('lumen_numeric'):
            update_fields['lumen_output'] = excel_data['lumen_output']
            update_fields['lumen_numeric'] = excel_data['lumen_numeric']
        
        if not product.get('cct_value') and excel_data.get('cct_value'):
            update_fields['color_temp'] = excel_data['color_temp']
            update_fields['cct_value'] = excel_data['cct_value']
        
        if not product.get('ip_rating') and excel_data.get('ip_rating'):
            update_fields['ip_rating'] = excel_data['ip_rating']
        
        if update_fields:
            update_fields['updated_at'] = datetime.now(timezone.utc)
            db.products.update_one(
                {'_id': product['_id']},
                {'$set': update_fields}
            )
            enhanced += 1
            
            if enhanced % 500 == 0:
                print(f"  Enhanced {enhanced} products...")

print(f"✓ Enhanced technical specs for {enhanced} products\n")

# PHASE 4: Final Statistics
print(f"{'='*70}")
print("FINAL DATABASE STATE")
print(f"{'='*70}\n")

total = db.products.count_documents({})
with_app = db.products.count_documents({'application': {'$ne': None, '$exists': True}})
with_mounting = db.products.count_documents({'mounting_type_slug': {'$ne': None, '$exists': True}})
with_power = db.products.count_documents({'power_numeric': {'$ne': None, '$exists': True}})
with_lumens = db.products.count_documents({'lumen_numeric': {'$ne': None, '$exists': True}})
with_cct = db.products.count_documents({'cct_value': {'$ne': None, '$exists': True}})
with_ip = db.products.count_documents({'ip_rating': {'$ne': None, '$exists': True}})

print(f"Total products: {total}")
print(f"\nCompleteness:")
print(f"  Application:        {with_app:5d} / {total} ({with_app/total*100:.1f}%)")
print(f"  Mounting Type:      {with_mounting:5d} / {total} ({with_mounting/total*100:.1f}%)")
print(f"  Power (numeric):    {with_power:5d} / {total} ({with_power/total*100:.1f}%)")
print(f"  Lumens (numeric):   {with_lumens:5d} / {total} ({with_lumens/total*100:.1f}%)")
print(f"  CCT (numeric):      {with_cct:5d} / {total} ({with_cct/total*100:.1f}%)")
print(f"  IP Rating:          {with_ip:5d} / {total} ({with_ip/total*100:.1f}%)")

# Application distribution
from collections import Counter
all_prods = list(db.products.find({}, {'application': 1}))
app_dist = Counter(p.get('application') for p in all_prods if p.get('application'))

print(f"\nApplication Distribution:")
for app, count in sorted(app_dist.items(), key=lambda x: x[1], reverse=True):
    print(f"  {app:25s}: {count:5d} products")

print(f"\n✓ INTELLIGENT FIX COMPLETE!")
