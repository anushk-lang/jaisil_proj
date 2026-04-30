"""
LUMISYS Track System Enrichment Script.

Restructures 57 track accessories into 3 logical parent families:
- 3-PHASE TRACK SYSTEM (4-wire, non-dimmable)
- 1-PHASE TRACK SYSTEM (3-wire, non-dimmable)  
- 3-PHASE DALI TRACK SYSTEM (6-wire, DALI dimmable)

Each parent has children: track rails + connectors/accessories.
Compatibility mapped to 100 track light luminaires.
"""
import pymongo
import json
import uuid
import re
import openpyxl
from datetime import datetime, timezone

client = pymongo.MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']
now = datetime.now(timezone.utc).isoformat()

# Load image map
with open('/tmp/lumisys_image_map.json') as f:
    IMAGE_MAP = json.load(f)

# ═══════════════════════════════════════════════════════════════
# Parse Excel into structured data
# ═══════════════════════════════════════════════════════════════
wb = openpyxl.load_workbook('/tmp/lumisys_web.xlsx')
ws = wb.active
headers = [ws.cell(1, c).value for c in range(1, ws.max_column+1)]

rows = []
last_type = None
for r in range(2, ws.max_row+1):
    row = {}
    for c in range(1, ws.max_column+1):
        v = ws.cell(r, c).value
        if v is not None and headers[c-1]:
            row[headers[c-1]] = str(v).strip().replace('\n', ' ')
    if not row.get('SKU (Artnumber)'):
        continue
    # Inherit Type from previous row if blank
    if row.get('Type'):
        last_type = row['Type']
    else:
        row['Type'] = last_type
    rows.append(row)

print(f"Parsed {len(rows)} SKUs from Excel")

# ═══════════════════════════════════════════════════════════════
# Classify each SKU into its track system
# ═══════════════════════════════════════════════════════════════
SYSTEMS = {
    '3-PHASE TRACK SYSTEM': {
        'family': '3-PHASE TRACK SYSTEM',
        'track_type': '3 Phase',
        'wire_count': 4,
        'dimming': 'Non-Dimmable',
        'description': 'LUMISYS 3-Phase 4-Wire Track System for non-dimmable track lights. '
                       'Compatible with all LUMIBRIGHT 3-phase track light luminaires. '
                       'Material: Aluminium + PVC + Pure Copper conductors.',
        'track_skus': [],
        'accessory_skus': [],
        'is_dali': False,
    },
    '1-PHASE TRACK SYSTEM': {
        'family': '1-PHASE TRACK SYSTEM',
        'track_type': '1 Phase',
        'wire_count': 3,
        'dimming': 'Non-Dimmable',
        'description': 'LUMISYS 1-Phase 3-Wire Track System for non-dimmable track lights. '
                       'Includes live end and end cap. '
                       'Material: Aluminium + PVC + Pure Copper conductors.',
        'track_skus': [],
        'accessory_skus': [],
        'is_dali': False,
    },
    '3-PHASE DALI TRACK SYSTEM': {
        'family': '3-PHASE DALI TRACK SYSTEM',
        'track_type': '3 Phase',
        'wire_count': 6,
        'dimming': 'DALI',
        'description': 'LUMISYS 3-Phase 6-Wire DALI Track System for DALI-dimmable track lights. '
                       'Supports individual luminaire addressing and dimming. '
                       'Material: Aluminium + PVC + Pure Copper conductors.',
        'track_skus': [],
        'accessory_skus': [],
        'is_dali': True,
    }
}

def classify_sku(row):
    """Determine which system a SKU belongs to"""
    sku = row['SKU (Artnumber)']
    desc = row.get('Product Description', '')
    track_type = row.get('Track Type', '')
    suitable = row.get('Suitable for', '')
    type_name = row.get('Type', '')
    
    # DALI products
    if 'DALI' in desc.upper() or 'DALI' in type_name.upper() or 'DALI' in suitable.upper():
        return '3-PHASE DALI TRACK SYSTEM'
    
    # 1-Phase products (3 wires)
    if '3 wires' in type_name or '3 circuits' in type_name:
        return '1-PHASE TRACK SYSTEM'
    if track_type == '1 Phase':
        return '1-PHASE TRACK SYSTEM'
    if '1 Phase' in suitable:
        return '1-PHASE TRACK SYSTEM'
    # Check suitable_for references
    if any(s in suitable for s in ['3459711','3459712','3459713','3459731','3459732','3459733']):
        return '1-PHASE TRACK SYSTEM'
    
    # 3-Phase standard (4 wires)
    if '4 wires' in type_name:
        return '3-PHASE TRACK SYSTEM'
    if track_type == '3 Phase':
        return '3-PHASE TRACK SYSTEM'
    if '3 Phase Non' in suitable:
        return '3-PHASE TRACK SYSTEM'
    if any(s in suitable for s in ['3459111','3459112','3459113','3459131','3459132','3459133']):
        return '3-PHASE TRACK SYSTEM'
    
    return '3-PHASE TRACK SYSTEM'  # default

def get_accessory_type(type_name, desc):
    """Classify the accessory sub-type"""
    t = type_name.lower() if type_name else ''
    d = desc.lower() if desc else ''
    combined = t + ' ' + d
    
    if 'track without' in combined or 'track with' in combined:
        return 'TRACK RAIL'
    if 'live end' in combined:
        return 'LIVE END CONNECTOR'
    if 'end cap' in combined:
        return 'END CAP'
    if 'suspension' in combined:
        return 'SUSPENSION KIT'
    if 'x connector' in combined:
        return 'X CONNECTOR'
    if 't connector' in combined:
        return 'T CONNECTOR'
    if 'l connector' in combined:
        return 'L CONNECTOR'
    if 'flexible' in combined:
        return 'FLEXIBLE CONNECTOR'
    if 'straight' in combined or 'middle' in combined:
        return 'STRAIGHT CONNECTOR'
    return 'CONNECTOR'

def build_product_name(row, system_name):
    """Build a clean, descriptive product name"""
    type_name = row.get('Type', '')
    colour = row.get('Colour', '')
    length = row.get('Length (Meter)', '')
    sku = row['SKU (Artnumber)']
    
    # Clean type name
    clean_type = re.sub(r'\s+', ' ', type_name).strip()
    
    parts = ['LUMISYS']
    if clean_type:
        parts.append(clean_type.title())
    if length:
        parts.append(f"- {length}")
    if colour:
        parts.append(f"({colour})")
    
    return ' '.join(parts)

# Classify all SKUs
for row in rows:
    system = classify_sku(row)
    sku = row['SKU (Artnumber)']
    acc_type = get_accessory_type(row.get('Type', ''), row.get('Product Description', ''))
    
    row['_system'] = system
    row['_acc_type'] = acc_type
    
    if acc_type == 'TRACK RAIL':
        SYSTEMS[system]['track_skus'].append(sku)
    else:
        SYSTEMS[system]['accessory_skus'].append(sku)

# Print classification
for sys_name, sys_data in SYSTEMS.items():
    print(f"\n{sys_name}:")
    print(f"  Tracks: {len(sys_data['track_skus'])} | Accessories: {len(sys_data['accessory_skus'])}")

# ═══════════════════════════════════════════════════════════════
# Step 1: Remove old generic entries from LUMISYS family
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 1: Clean up existing generic entries")
print("="*60)

all_skus = [row['SKU (Artnumber)'] for row in rows]
# Delete old generic products with these SKUs
result = db.products.delete_many({
    'base_code': {'$in': all_skus},
    'family': 'LUMISYS',
    'category': 'LIGHTING ACCESSORIES'
})
print(f"  Removed {result.deleted_count} old generic LUMISYS entries")

# ═══════════════════════════════════════════════════════════════
# Step 2: Create parent products for each track system
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 2: Create track system parents")
print("="*60)

parent_ids = {}
for sys_name, sys_data in SYSTEMS.items():
    # Check if parent already exists
    existing = db.products.find_one({'family': sys_data['family'], 'is_parent': True, 'collection_slug': 'lumi-sys'})
    
    if existing:
        parent_ids[sys_name] = existing['product_id']
        # Update it
        db.products.update_one(
            {'_id': existing['_id']},
            {'$set': {
                'name': f"LUMISYS {sys_name}",
                'description': sys_data['description'],
                'category': 'TRACK SYSTEM',
                'brand': 'LUMISYS',
                'updated_at': now,
                'structured_specs': {
                    'System': {
                        'Track Type': sys_data['track_type'],
                        'Wire Count': f"{sys_data['wire_count']} wires",
                        'Dimming': sys_data['dimming'],
                        'Material': 'Aluminium + PVC + Pure Copper',
                    }
                },
                'track_system_type': sys_data['track_type'],
                'wire_count': sys_data['wire_count'],
                'dimming_type': sys_data['dimming'],
                'is_dali': sys_data['is_dali'],
            }}
        )
        print(f"  Updated parent: {sys_name} (id={parent_ids[sys_name]})")
    else:
        pid = str(uuid.uuid4())
        parent_ids[sys_name] = pid
        
        # Use first track image as parent image
        first_track = sys_data['track_skus'][0] if sys_data['track_skus'] else None
        parent_image = IMAGE_MAP.get(str(first_track), '')
        
        doc = {
            'product_id': pid,
            'base_code': f"TRACK-{sys_data['wire_count']}W-{'DALI' if sys_data['is_dali'] else 'STD'}",
            'name': f"LUMISYS {sys_name}",
            'family': sys_data['family'],
            'category': 'TRACK SYSTEM',
            'collection_slug': 'lumi-sys',
            'brand': 'LUMISYS',
            'is_parent': True,
            'public_visible': True,
            'description': sys_data['description'],
            'image_url': parent_image,
            'structured_specs': {
                'System': {
                    'Track Type': sys_data['track_type'],
                    'Wire Count': f"{sys_data['wire_count']} wires",
                    'Dimming': sys_data['dimming'],
                    'Material': 'Aluminium + PVC + Pure Copper',
                }
            },
            'track_system_type': sys_data['track_type'],
            'wire_count': sys_data['wire_count'],
            'dimming_type': sys_data['dimming'],
            'is_dali': sys_data['is_dali'],
            'created_at': now,
            'updated_at': now,
        }
        db.products.insert_one(doc)
        print(f"  Created parent: {sys_name} (id={pid})")

# ═══════════════════════════════════════════════════════════════
# Step 3: Create/update child products
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 3: Create child products (tracks + accessories)")
print("="*60)

created = 0
updated = 0

for row in rows:
    sku = str(row['SKU (Artnumber)'])
    system = row['_system']
    acc_type = row['_acc_type']
    parent_id = parent_ids[system]
    
    colour = row.get('Colour', '')
    length = row.get('Length (Meter)', '')
    desc = row.get('Product Description', '')
    suitable = row.get('Suitable for', '')
    type_name = row.get('Type', '')
    
    # Build proper name
    name = build_product_name(row, system)
    
    # Parse description for material/color
    material = ''
    if 'Material:' in desc:
        m = re.search(r'Material:\s*(.+?)(?:\n|$)', desc)
        if m:
            material = m.group(1).strip()
    
    # Build structured specs
    specs = {
        'Product': {
            'Type': acc_type,
            'Description': re.sub(r'\s+', ' ', type_name).strip(),
        },
        'Physical': {
            'Colour': colour,
        },
        'Compatibility': {
            'Track System': system,
            'Track Type': row.get('Track Type', ''),
            'Suitable For': suitable,
        }
    }
    if length:
        specs['Physical']['Length'] = length
    if material:
        specs['Physical']['Material'] = material
    
    # Image
    image = IMAGE_MAP.get(sku, '')
    
    # Build child document
    child_doc = {
        'name': name,
        'family': SYSTEMS[system]['family'],
        'category': 'TRACK SYSTEM',
        'subcategory': acc_type,
        'collection_slug': 'lumi-sys',
        'brand': 'LUMISYS',
        'parent_id': parent_id,
        'is_parent': False,
        'public_visible': True,
        'sku': sku,
        'description': desc,
        'body_finish': colour,
        'body_finish_normalized': colour.title() if colour else None,
        'structured_specs': specs,
        'accessory_type': acc_type,
        'track_system_type': row.get('Track Type', ''),
        'compatible_with_skus': [s.strip() for s in suitable.split('/') if s.strip()] if '/' in suitable else [],
        'updated_at': now,
    }
    
    if length:
        child_doc['track_length'] = length
    if image:
        child_doc['image_url'] = image
        child_doc['primary_image'] = image
    
    # Check if exists
    existing = db.products.find_one({'base_code': sku, 'family': SYSTEMS[system]['family']})
    
    if existing:
        db.products.update_one({'_id': existing['_id']}, {'$set': child_doc})
        updated += 1
    else:
        child_doc['product_id'] = str(uuid.uuid4())
        child_doc['base_code'] = sku
        child_doc['created_at'] = now
        db.products.insert_one(child_doc)
        created += 1

print(f"  Created: {created} | Updated: {updated}")

# ═══════════════════════════════════════════════════════════════
# Step 4: Map track lights to compatible track systems
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("STEP 4: Map track light luminaires to compatible systems")
print("="*60)

# Get all track light luminaires
track_lights = list(db.products.find(
    {'category': 'TRACK LIGHT', 'is_parent': True},
    {'_id': 0, 'product_id': 1, 'base_code': 1, 'name': 1, 'family': 1, 
     'collection_slug': 1, 'structured_specs': 1}
))

# Determine phase compatibility for each track light
# Logic: Most standard track lights are 3-phase compatible
# DALI-dimmable lights (code pattern LBP/LBT with DDIM/0DIM) also work with DALI system
# Some are 1-phase only (typically smaller/simpler fixtures)

mapped_3phase = 0
mapped_1phase = 0 
mapped_dali = 0

for tl in track_lights:
    name = tl.get('name', '').upper()
    code = tl.get('base_code', '')
    family = tl.get('family', '')
    
    compatible_systems = []
    
    # Check for DALI compatibility
    is_dali = 'DDIM' in name or 'DALI' in name or '.DDIM' in code
    
    # Check for specific phase hints
    is_1phase = '1 PHASE' in name or '1PHASE' in name
    
    if is_dali:
        compatible_systems.append(parent_ids['3-PHASE DALI TRACK SYSTEM'])
        compatible_systems.append(parent_ids['3-PHASE TRACK SYSTEM'])
        mapped_dali += 1
    elif is_1phase:
        compatible_systems.append(parent_ids['1-PHASE TRACK SYSTEM'])
        mapped_1phase += 1
    else:
        # Default: 3-phase standard (most common for commercial track lights)
        compatible_systems.append(parent_ids['3-PHASE TRACK SYSTEM'])
        # Also compatible with 1-phase if adapter available
        compatible_systems.append(parent_ids['1-PHASE TRACK SYSTEM'])
        mapped_3phase += 1
    
    db.products.update_one(
        {'product_id': tl['product_id']},
        {'$set': {
            'compatible_track_systems': compatible_systems,
            'updated_at': now,
        }}
    )

print(f"  3-Phase compatible: {mapped_3phase}")
print(f"  1-Phase compatible: {mapped_1phase}")
print(f"  DALI compatible: {mapped_dali}")
print(f"  Total luminaires mapped: {len(track_lights)}")

# ═══════════════════════════════════════════════════════════════
# Summary
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("SUMMARY")
print("="*60)
for sys_name in SYSTEMS:
    total = db.products.count_documents({'family': SYSTEMS[sys_name]['family']})
    parents = db.products.count_documents({'family': SYSTEMS[sys_name]['family'], 'is_parent': True})
    children = total - parents
    print(f"  {sys_name}: {parents} parent(s) + {children} children = {total} total")

print(f"\n  Images mapped: {len(IMAGE_MAP)}")
print(f"  Track luminaires with compatibility: {len(track_lights)}")
print(f"\n  NEXT: Run python /app/backend/pim/phase2b_index.py")
