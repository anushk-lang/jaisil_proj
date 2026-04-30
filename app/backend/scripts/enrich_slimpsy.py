"""
SLIMPSY Magnetic Light Series Enrichment.

Restructures 54 products (33 luminaires + 21 accessories) into proper families:
- Luminaires grouped by type: Spot Light, Linear Light, Pendant Light, Strip Light
- Accessories: Tracks (Trimless Recessed, Surface), Connectors, End Caps, Arc Tracks

Updates existing products with:
- Proper parsed specs from description field
- RAR + Excel images mapped (RAR priority for higher quality)
- Application images mapped
- Accessory compatibility links
"""
import pymongo
import re
import uuid
import openpyxl
import os
from datetime import datetime, timezone

client = pymongo.MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']
now = datetime.now(timezone.utc).isoformat()

IMG_DIR = "/app/frontend/public/product-images/slimpsy"

# ═══════════════════════════════════════════════════════════════
# Build image map (prefer RAR jpg > Excel png)
# ═══════════════════════════════════════════════════════════════
IMAGE_MAP = {}
for f in os.listdir(IMG_DIR):
    if f.startswith('app_'):
        continue  # application images handled separately
    code = f.split('.')[0].replace('_excel', '')
    path = f"/product-images/slimpsy/{f}"
    # Prefer .jpg (RAR) over _excel.png
    if code not in IMAGE_MAP or f.endswith('.jpg'):
        IMAGE_MAP[code] = path

print(f"Image map: {len(IMAGE_MAP)} products with images")

# Application images
APP_IMAGES = []
for f in os.listdir(IMG_DIR):
    if f.startswith('app_'):
        APP_IMAGES.append(f"/product-images/slimpsy/{f}")

print(f"Application images: {len(APP_IMAGES)}")

# ═══════════════════════════════════════════════════════════════
# Parse Excel descriptions into structured specs
# ═══════════════════════════════════════════════════════════════
def parse_description(desc_text):
    """Parse multi-line description into structured specs"""
    specs = {}
    if not desc_text:
        return specs, ''
    
    lines = str(desc_text).split('\n')
    product_type = lines[0].strip() if lines else ''
    
    for line in lines[1:]:
        line = line.strip()
        if ':' in line:
            key, val = line.split(':', 1)
            key = key.strip()
            val = val.strip()
            if val and val != '//' and val != '//':
                specs[key] = val
    
    return specs, product_type

def classify_luminaire_type(product_type):
    """Classify into proper product subcategory"""
    pt = product_type.lower()
    if 'strip' in pt or 'silicone' in pt:
        return 'MAGNETIC STRIP LIGHT'
    elif 'pendant' in pt or 'hanging' in pt:
        return 'MAGNETIC PENDANT LIGHT'
    elif 'liner' in pt or 'linear' in pt:
        return 'MAGNETIC LINEAR LIGHT'
    elif 'spot' in pt:
        return 'MAGNETIC SPOT LIGHT'
    return 'MAGNETIC LIGHT'

def classify_accessory_type(category, desc):
    """Classify accessory sub-type"""
    cat = (category or '').lower()
    desc_low = (desc or '').lower()
    combined = cat + ' ' + desc_low
    
    if 'trimless' in combined and 'track' in combined:
        return 'TRIMLESS RECESSED TRACK'
    elif 'surface' in combined and 'track' in combined and 'arc' not in combined:
        return 'SURFACE TRACK'
    elif 'arc' in combined:
        return 'SURFACE ARC TRACK'
    elif 'end cap' in combined or 'closer' in combined:
        return 'END CAP'
    elif 'connector' in combined or 'connection' in combined:
        if 'plane' in combined:
            return 'PLANE CONNECTOR'
        elif 'front side' in combined:
            return 'FRONT SIDE CONNECTOR'
        elif 'track connect' in combined:
            return 'TRACK CONNECTOR'
        return 'CONNECTOR'
    elif 'accessory' in combined:
        return 'CONNECTION ACCESSORY'
    return 'TRACK ACCESSORY'

# ═══════════════════════════════════════════════════════════════
# Parse Excel
# ═══════════════════════════════════════════════════════════════
wb = openpyxl.load_workbook('/tmp/slimpsy_excel.xlsx')

# Sheet 1: Luminaires
ws1 = wb['MAGNETO']
headers1 = [ws1.cell(1, c).value for c in range(1, ws1.max_column+1)]
luminaires = []
for r in range(2, ws1.max_row+1):
    row = {}
    for c in range(1, ws1.max_column+1):
        v = ws1.cell(r, c).value
        if v is not None and headers1[c-1]:
            row[headers1[c-1]] = v
    if row.get('ART NO'):
        luminaires.append(row)

# Sheet 2: Accessories
ws2 = wb['Magnetic Acessories']
headers2 = [ws2.cell(1, c).value for c in range(1, ws2.max_column+1)]
accessories = []
for r in range(2, ws2.max_row+1):
    row = {}
    for c in range(1, ws2.max_column+1):
        v = ws2.cell(r, c).value
        if v is not None and headers2[c-1]:
            row[headers2[c-1]] = v
    if row.get('ART NO'):
        accessories.append(row)

print(f"\nParsed: {len(luminaires)} luminaires + {len(accessories)} accessories")

# ═══════════════════════════════════════════════════════════════
# Update luminaire products
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("UPDATING LUMINAIRES")
print("="*60)

lum_updated = 0
lum_missing = 0

for row in luminaires:
    code = str(row['ART NO']).strip()
    desc_raw = row.get('SHORT DESCRIPTION_New', '')
    rrp = row.get('RRP')
    
    parsed_specs, product_type = parse_description(desc_raw)
    subcategory = classify_luminaire_type(product_type)
    
    # Build structured specs
    power = parsed_specs.get('Power', '')
    power_num = None
    m = re.search(r'(\d+)W', power)
    if m:
        power_num = float(m.group(1))
    
    cct = parsed_specs.get('CCT', '')
    cct_vals = []
    cct_nums = re.findall(r'(\d{3,4})K', cct)
    if cct_nums:
        cct_vals = sorted(set(int(n) for n in cct_nums))
    
    dimension = parsed_specs.get('Dimension', '')
    finish = parsed_specs.get('Finish', '')
    if finish in ('//', '', None):
        finish = 'Black'  # default
    
    update = {
        'category': subcategory,
        'subcategory': subcategory,
        'product_type_label': product_type,
        'description': desc_raw.replace('\n', ' | '),
        'updated_at': now,
        'structured_specs': {
            'Electrical': {
                'Power': power,
                'Input': parsed_specs.get('Input', 'DC24V'),
                'CCT': cct or '3000K',
            },
            'Physical': {
                'IP Rating': parsed_specs.get('IP rating', 'IP20'),
                'Material': parsed_specs.get('Material', 'Diecasting aluminum'),
                'Finish': finish,
                'Dimension': dimension,
            },
            'General': {
                'Warranty': parsed_specs.get('Warranty', '5 years'),
            }
        },
        'ip_rating': parsed_specs.get('IP rating', 'IP20'),
        'ip_rating_normalized': 'IP20',
        'body_finish': finish,
        'body_finish_normalized': finish.title().replace('+', ' + '),
        'material': parsed_specs.get('Material', 'Diecasting aluminum'),
        'input_voltage': parsed_specs.get('Input', 'DC24V'),
        'warranty': '5 years',
    }
    
    if power_num:
        update['power_numeric'] = power_num
        update['power'] = power
    if cct_vals:
        update['cct_values'] = cct_vals
    elif cct:
        update['cct_values'] = [3000]
    if dimension and dimension != '//':
        update['dimension'] = dimension
    if rrp:
        update['rrp_price'] = float(rrp)
    
    # Image from RAR/Excel
    if code in IMAGE_MAP:
        update['image_url'] = IMAGE_MAP[code]
        update['primary_image'] = IMAGE_MAP[code]
    
    # Add application images
    if APP_IMAGES:
        update['application_images'] = APP_IMAGES
    
    # Update parent product
    result = db.products.update_many(
        {'base_code': code, 'family': 'SLIMPSY', 'is_parent': True},
        {'$set': update}
    )
    
    if result.modified_count > 0:
        lum_updated += result.modified_count
    else:
        # Try updating any product with this code in SLIMPSY
        result2 = db.products.update_many(
            {'base_code': code, 'family': 'SLIMPSY'},
            {'$set': update}
        )
        if result2.modified_count > 0:
            lum_updated += result2.modified_count
        else:
            lum_missing += 1
            print(f"  MISSING: {code} - not found in DB")

    # Also add images to children
    if code in IMAGE_MAP:
        db.products.update_many(
            {'base_code': code, 'family': 'SLIMPSY', 'is_parent': {'$ne': True}},
            {'$set': {'image_url': IMAGE_MAP[code], 'updated_at': now}}
        )

print(f"  Updated: {lum_updated} | Missing: {lum_missing}")

# ═══════════════════════════════════════════════════════════════
# Update/Create accessory products
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("UPDATING ACCESSORIES")
print("="*60)

acc_updated = 0
acc_created = 0

# All accessory track SKUs for compatibility linking
track_skus = [a['ART NO'] for a in accessories if 'Track' in str(a.get('CATEGORY', ''))]

for row in accessories:
    code = str(row['ART NO']).strip()
    category = row.get('CATEGORY', '').strip()
    desc_raw = row.get('SHORT DESCRIPTION_New', '')
    rrp = row.get('RRP')
    
    parsed_specs, product_type = parse_description(desc_raw)
    acc_type = classify_accessory_type(category, product_type)
    
    dimension = parsed_specs.get('Dimension', '')
    
    # Parse track dimensions for length
    length = ''
    if 'L1000' in str(dimension):
        length = '1m'
    elif 'L2000' in str(dimension):
        length = '2m'
    
    # Build proper name
    name_parts = ['SLIMPSY', acc_type.title()]
    if length:
        name_parts.append(length)
    name_parts.append(f"({code})")
    clean_name = ' '.join(name_parts)
    
    update = {
        'name': clean_name,
        'family': 'SLIMPSY',
        'category': 'MAGNETIC TRACK ACCESSORIES',
        'subcategory': acc_type,
        'collection_slug': 'lumi-sys',
        'brand': 'LUMIBRIGHT',
        'description': desc_raw.replace('\n', ' | '),
        'accessory_type': acc_type,
        'ip_rating': 'IP20',
        'ip_rating_normalized': 'IP20',
        'body_finish': 'Black',
        'body_finish_normalized': 'Black',
        'material': parsed_specs.get('Material', 'Diecasting aluminum+plastic'),
        'input_voltage': parsed_specs.get('Input', ''),
        'warranty': '5 years',
        'structured_specs': {
            'Product': {
                'Type': acc_type,
                'Category': category,
            },
            'Physical': {
                'Dimension': dimension,
                'Material': parsed_specs.get('Material', 'Diecasting aluminum+plastic'),
                'Finish': 'Black',
                'IP Rating': 'IP20',
            },
            'Compatibility': {
                'System': 'SLIMPSY Magnetic Track System',
                'Input': parsed_specs.get('Input', 'DC24V'),
            }
        },
        'updated_at': now,
        'public_visible': True,
    }
    
    if length:
        update['track_length'] = length
    if dimension and dimension != '//':
        update['dimension'] = dimension
    if rrp:
        update['rrp_price'] = float(rrp)
    
    # Image
    if code in IMAGE_MAP:
        update['image_url'] = IMAGE_MAP[code]
        update['primary_image'] = IMAGE_MAP[code]
    
    # Check if exists
    existing = db.products.find_one({'base_code': code, 'family': 'SLIMPSY'})
    
    if existing:
        db.products.update_one({'_id': existing['_id']}, {'$set': update})
        acc_updated += 1
    else:
        # Also check in TRACK ACCESSORIES family
        existing2 = db.products.find_one({'base_code': code})
        if existing2:
            update['is_parent'] = existing2.get('is_parent', True)
            db.products.update_one({'_id': existing2['_id']}, {'$set': update})
            acc_updated += 1
        else:
            update['product_id'] = str(uuid.uuid4())
            update['base_code'] = code
            update['is_parent'] = True
            update['created_at'] = now
            db.products.insert_one(update)
            acc_created += 1

print(f"  Updated: {acc_updated} | Created: {acc_created}")

# ═══════════════════════════════════════════════════════════════
# Link accessories to luminaires (compatibility)
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("LINKING ACCESSORIES TO LUMINAIRES")
print("="*60)

# All SLIMPSY luminaire parents
lum_parents = list(db.products.find(
    {'family': 'SLIMPSY', 'is_parent': True, 'category': {'$regex': 'MAGNETIC', '$options': 'i'}, 
     'category': {'$ne': 'MAGNETIC TRACK ACCESSORIES'}},
    {'_id': 0, 'product_id': 1, 'base_code': 1}
))

# All accessory product_ids
acc_ids = [p['product_id'] for p in db.products.find(
    {'family': 'SLIMPSY', 'category': 'MAGNETIC TRACK ACCESSORIES'},
    {'_id': 0, 'product_id': 1}
)]

linked = 0
for lum in lum_parents:
    r = db.products.update_one(
        {'product_id': lum['product_id']},
        {'$set': {'compatible_accessories': acc_ids, 'compatible_track_system': 'SLIMPSY'}}
    )
    linked += r.modified_count

print(f"  Linked {linked} luminaires to {len(acc_ids)} accessories")

# ═══════════════════════════════════════════════════════════════
# Summary
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("SUMMARY")
print("="*60)

# Count by subcategory
from collections import Counter
cats = list(db.products.find(
    {'family': 'SLIMPSY'},
    {'_id': 0, 'category': 1, 'subcategory': 1}
))
cat_counts = Counter(c.get('subcategory', c.get('category', '?')) for c in cats)
for cat, count in sorted(cat_counts.items()):
    print(f"  {cat}: {count}")

total = db.products.count_documents({'family': 'SLIMPSY'})
with_img = db.products.count_documents({'family': 'SLIMPSY', 'image_url': {'$exists': True, '$ne': None, '$ne': ''}})
print(f"\n  Total SLIMPSY: {total}")
print(f"  With images: {with_img}")
print(f"\n  NEXT: Run python /app/backend/pim/phase2b_index.py")
