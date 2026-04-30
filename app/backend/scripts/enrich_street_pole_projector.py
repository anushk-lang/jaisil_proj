"""
Enrichment script for:
1. Street & Pole Light Master (12 products, 2 families: Calgary, Zeballos)
2. Projector Light Master (144 products, 8 families)

Updates existing products with full specs from Excel.
Adds new products if base_code+family not found.
Extracts embedded images from Projector Excel.
"""
import pymongo
import openpyxl
import os
import re
import uuid
import shutil
from datetime import datetime, timezone
from openpyxl.drawing.image import Image as XlImage
from PIL import Image as PILImage
import io

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
client = pymongo.MongoClient(MONGO_URL)
db = client[DB_NAME]
now = datetime.now(timezone.utc)

IMAGE_DIR = "/app/frontend/public/product-images"
os.makedirs(IMAGE_DIR, exist_ok=True)

# ─── Helpers ───
def parse_power(raw):
    """Extract numeric wattage from strings like '72W', '42W/60W', 'COB 16W'"""
    if not raw:
        return None
    raw = str(raw)
    nums = re.findall(r'(\d+(?:\.\d+)?)W', raw, re.IGNORECASE)
    if nums:
        return max(float(n) for n in nums)
    return None

def parse_lumen(raw):
    """Extract numeric lumens from '6458lm', '3200lm'"""
    if not raw:
        return None
    m = re.search(r'([\d,.]+)\s*lm', str(raw), re.IGNORECASE)
    if m:
        return float(m.group(1).replace(',', ''))
    return None

def parse_cct(raw):
    """Parse CCT string into list of numeric values: '3000K/4000K/6000K' -> [3000,4000,6000]"""
    if not raw:
        return []
    raw = str(raw)
    if 'RGBW' in raw.upper() or 'RGB' in raw.upper():
        return []
    nums = re.findall(r'(\d{3,5})\s*K', raw, re.IGNORECASE)
    return sorted(set(int(n) for n in nums))

def parse_cri(raw):
    """Parse CRI value"""
    if not raw or raw == '/':
        return None
    try:
        return int(float(str(raw)))
    except:
        return None

def parse_beam_angles(raw):
    """Parse beam angle string into list"""
    if not raw:
        return []
    raw = str(raw)
    if raw.upper() in ('DIFFUSED', 'RADIAL'):
        return [raw.strip()]
    angles = re.findall(r'(\d+(?:\.\d+)?°(?:x\d+°)?)', raw)
    if not angles:
        parts = [a.strip() for a in raw.replace('/', ',').split(',') if a.strip()]
        return parts
    return angles

def parse_beam_angle_numeric(raw):
    """Get primary beam angle as number"""
    if not raw:
        return None
    raw = str(raw)
    nums = re.findall(r'(\d+)°', raw)
    if nums:
        return int(nums[0])
    return None

def clean_dimension(raw):
    """Clean dimension string"""
    if not raw:
        return None
    return str(raw).strip()

def build_structured_specs(row):
    """Build structured_specs dict from row"""
    specs = {}
    if row.get('LED'):
        specs['led_chip'] = str(row['LED']).strip()
    if row.get('POWER'):
        specs['power'] = str(row['POWER']).strip()
        pw = parse_power(row['POWER'])
        if pw:
            specs['total_watts'] = pw
    if row.get('INPUT'):
        specs['voltage'] = str(row['INPUT']).strip()
    if row.get('CCT'):
        cct_raw = str(row['CCT']).strip()
        specs['cct'] = cct_raw.replace('\n', '/')
        cct_vals = parse_cct(row['CCT'])
        if cct_vals:
            specs['cct_values'] = cct_vals
    if row.get('Lumen'):
        specs['lumen_output'] = str(row['Lumen']).strip()
        lm = parse_lumen(row['Lumen'])
        if lm:
            specs['lumen_numeric'] = lm
    if row.get('BEAM ANGLE'):
        specs['beam_angle'] = str(row['BEAM ANGLE']).strip()
    if row.get('CRI') and row['CRI'] != '/':
        specs['cri'] = str(row['CRI']).strip()
    if row.get('IP RATING'):
        specs['ip_rating'] = str(row['IP RATING']).strip()
    if row.get('FINISH'):
        specs['body_finish'] = str(row['FINISH']).strip()
    if row.get('DIMENSION'):
        specs['dimension'] = clean_dimension(row['DIMENSION'])
    if row.get('OPTICS'):
        specs['optics'] = str(row['OPTICS']).strip()
    if row.get('COVER'):
        specs['cover'] = str(row['COVER']).strip()
    if row.get('HOUSING'):
        specs['housing_material'] = str(row['HOUSING']).strip()
    if row.get('WARRANTY'):
        specs['warranty'] = str(row['WARRANTY']).strip()
    if row.get('LIFETIME'):
        specs['lifetime'] = str(row['LIFETIME']).strip()
    return specs

def normalize_ip(raw):
    if not raw:
        return None
    m = re.search(r'IP\s*(\d+)', str(raw), re.IGNORECASE)
    return f"IP{m.group(1)}" if m else None

def normalize_finish(raw):
    if not raw:
        return None
    raw = str(raw).strip().upper()
    mapping = {'BLACK': 'Black', 'WHITE': 'White', 'GREY': 'Grey', 'SILVER': 'Silver'}
    return mapping.get(raw, raw.title())

# ─── Parse Excel ───
def parse_excel(filepath):
    wb = openpyxl.load_workbook(filepath)
    ws = wb.active
    headers = [ws.cell(1, c).value for c in range(1, ws.max_column+1)]
    rows = []
    for r in range(2, ws.max_row+1):
        row = {}
        for c in range(1, ws.max_column+1):
            v = ws.cell(r, c).value
            if v is not None and headers[c-1]:
                row[headers[c-1]] = v
        if row.get('LB CODE'):
            rows.append(row)
    return rows, wb

# ─── Extract images from Excel ───
def extract_images(wb, prefix, family_map):
    """Extract embedded images, map by row position to product codes"""
    ws = wb.active
    extracted = {}
    
    for idx, img in enumerate(ws._images):
        try:
            # Get the anchor position
            anchor = img.anchor
            if hasattr(anchor, '_from'):
                row = anchor._from.row  # 0-based
                col = anchor._from.col
            elif hasattr(anchor, 'row'):
                row = anchor.row
                col = anchor.col
            else:
                row = idx + 1
                col = 17  # IMAGE column
            
            # Get the LB CODE from that row
            code_cell = ws.cell(row + 1, 1).value  # +1 because anchor is 0-based
            if not code_cell:
                continue
            
            code = str(code_cell).strip()
            
            # Save image
            img_data = img._data()
            if not img_data:
                continue
            
            pil_img = PILImage.open(io.BytesIO(img_data))
            
            # Convert to RGB if needed
            if pil_img.mode in ('RGBA', 'P'):
                pil_img = pil_img.convert('RGB')
            
            filename = f"{code}.png"
            filepath = os.path.join(IMAGE_DIR, filename)
            
            # Save as PNG for quality
            pil_img.save(filepath, 'PNG', optimize=True)
            extracted[code] = f"/product-images/{filename}"
            
        except Exception as e:
            print(f"  Warning: Failed to extract image {idx}: {e}")
    
    return extracted


# ─── Main enrichment ───
def enrich_products(rows, category, image_map=None):
    enriched = 0
    added = 0
    
    for row in rows:
        code = str(row['LB CODE']).strip()
        family = str(row.get('FAMILY', '')).strip().upper()
        
        if not code or not family:
            continue
        
        specs = build_structured_specs(row)
        power_num = parse_power(row.get('POWER'))
        lumen_num = parse_lumen(row.get('Lumen'))
        cct_vals = parse_cct(row.get('CCT'))
        cri_num = parse_cri(row.get('CRI'))
        beam_num = parse_beam_angle_numeric(row.get('BEAM ANGLE'))
        ip_norm = normalize_ip(row.get('IP RATING'))
        finish_norm = normalize_finish(row.get('FINISH'))
        
        update = {
            'structured_specs': specs,
            'updated_at': now.isoformat(),
        }
        if power_num:
            update['power_numeric'] = power_num
            update['power'] = str(row['POWER']).strip()
        if lumen_num:
            update['lumen_numeric'] = lumen_num
            update['lumen_output'] = str(row['Lumen']).strip()
        if cct_vals:
            update['cct_values'] = cct_vals
        if cri_num:
            update['cri_numeric'] = cri_num
        if beam_num:
            update['beam_angle_numeric'] = beam_num
            update['beam_angle'] = str(row['BEAM ANGLE']).strip()
        if ip_norm:
            update['ip_rating_normalized'] = ip_norm
            update['ip_rating'] = str(row['IP RATING']).strip()
        if finish_norm:
            update['body_finish_normalized'] = finish_norm
            update['body_finish'] = str(row.get('FINISH', '')).strip()
        if row.get('INPUT'):
            update['input_voltage'] = str(row['INPUT']).strip()
        if row.get('DIMENSION'):
            update['dimension'] = clean_dimension(row['DIMENSION'])
        if row.get('HOUSING'):
            update['material'] = str(row['HOUSING']).strip()
        if row.get('WARRANTY'):
            update['warranty'] = str(row['WARRANTY']).strip()
        
        # Set image if extracted
        if image_map and code in image_map:
            update['image_url'] = image_map[code]
            update['primary_image'] = image_map[code]
        
        # Smart defaults
        if not cct_vals:
            update.setdefault('cct_values', [3000, 4000, 5000])
        
        # Dimming defaults
        update['dimming_options'] = ['On/Off', 'DALI', '1-10V', '0-10V', 'Phase']
        
        # Try to match by base_code AND family
        existing = db.products.find_one({
            'base_code': code,
            'family': family
        })
        
        if existing:
            db.products.update_one(
                {'base_code': code, 'family': family},
                {'$set': update}
            )
            enriched += 1
        else:
            # Check if code exists with different family case
            existing_alt = db.products.find_one({
                'base_code': code,
                'family': {'$regex': f'^{re.escape(family)}$', '$options': 'i'}
            })
            if existing_alt:
                db.products.update_one(
                    {'_id': existing_alt['_id']},
                    {'$set': update}
                )
                enriched += 1
            else:
                # New product
                new_doc = {
                    'product_id': str(uuid.uuid4()),
                    'base_code': code,
                    'name': f"{family} {category} {code}",
                    'family': family,
                    'category': category,
                    'collection_slug': 'lumi-outdoor',
                    'brand': 'LUMIBRIGHT',
                    'is_parent': True,
                    'public_visible': True,
                    'created_at': now.isoformat(),
                    **update
                }
                db.products.insert_one(new_doc)
                added += 1
    
    return enriched, added

# Also propagate specs to children
def propagate_to_children(rows, category):
    propagated = 0
    for row in rows:
        code = str(row['LB CODE']).strip()
        family = str(row.get('FAMILY', '')).strip().upper()
        
        parent = db.products.find_one({
            'base_code': code,
            'family': {'$regex': f'^{re.escape(family)}$', '$options': 'i'},
            'is_parent': True
        })
        
        if parent:
            pid = parent.get('product_id')
            children = list(db.products.find({'parent_id': pid}))
            if children:
                specs = build_structured_specs(row)
                child_update = {}
                if parse_power(row.get('POWER')):
                    child_update['power_numeric'] = parse_power(row['POWER'])
                if parse_lumen(row.get('Lumen')):
                    child_update['lumen_numeric'] = parse_lumen(row['Lumen'])
                if parse_cri(row.get('CRI')):
                    child_update['cri_numeric'] = parse_cri(row['CRI'])
                if normalize_ip(row.get('IP RATING')):
                    child_update['ip_rating_normalized'] = normalize_ip(row['IP RATING'])
                    child_update['ip_rating'] = str(row['IP RATING']).strip()
                if parse_beam_angle_numeric(row.get('BEAM ANGLE')):
                    child_update['beam_angle_numeric'] = parse_beam_angle_numeric(row['BEAM ANGLE'])
                if parse_cct(row.get('CCT')):
                    child_update['cct_values'] = parse_cct(row['CCT'])
                
                child_update['dimming_options'] = ['On/Off', 'DALI', '1-10V', '0-10V', 'Phase']
                child_update['updated_at'] = now.isoformat()
                
                if child_update:
                    result = db.products.update_many(
                        {'parent_id': pid},
                        {'$set': child_update}
                    )
                    propagated += result.modified_count
    
    return propagated


# ═══════════════════════════════
# EXECUTE
# ═══════════════════════════════
print("=" * 60)
print("STREET & POLE LIGHT MASTER ENRICHMENT")
print("=" * 60)
street_rows, street_wb = parse_excel('/tmp/masters/street_pole.xlsx')
print(f"Parsed {len(street_rows)} rows")

# Street Excel has WMF images (not extractable), skip image extraction
street_enriched, street_added = enrich_products(street_rows, 'STREET LIGHT')
street_propagated = propagate_to_children(street_rows, 'STREET LIGHT')
print(f"  Enriched: {street_enriched}, Added: {street_added}, Children propagated: {street_propagated}")

print()
print("=" * 60)
print("PROJECTOR LIGHT MASTER ENRICHMENT")
print("=" * 60)
proj_rows, proj_wb = parse_excel('/tmp/masters/projector.xlsx')
print(f"Parsed {len(proj_rows)} rows")

# Extract images from Projector Excel
print("  Extracting embedded images...")
proj_image_map = extract_images(proj_wb, 'L07', {})
print(f"  Extracted {len(proj_image_map)} images")
for code, path in sorted(proj_image_map.items())[:5]:
    print(f"    {code} -> {path}")

proj_enriched, proj_added = enrich_products(proj_rows, 'PROJECTOR LIGHT', proj_image_map)
proj_propagated = propagate_to_children(proj_rows, 'PROJECTOR LIGHT')
print(f"  Enriched: {proj_enriched}, Added: {proj_added}, Children propagated: {proj_propagated}")

# ═══════════════════════════════
# SUMMARY
# ═══════════════════════════════
print()
print("=" * 60)
print("SUMMARY")
print("=" * 60)
print(f"Street & Pole: {street_enriched} enriched, {street_added} added, {street_propagated} children")
print(f"Projector: {proj_enriched} enriched, {proj_added} added, {proj_propagated} children")
print(f"Images extracted: {len(proj_image_map)}")
print(f"Total products modified: {street_enriched + street_added + proj_enriched + proj_added}")
print()
print("NEXT STEP: Run python /app/backend/pim/phase2b_index.py to rebuild search index")
