"""
Lumi-Ville FULL Enrichment Script
- Extracts specs from every product page in the PDF
- Normalizes all fields (power_numeric, lumen_numeric, cct_values, cri_numeric, ip_rating_normalized, etc.)
- Builds configurator options per family
- Renders high-quality images from PDF pages
- Assigns application images to specific base_codes only
"""
import fitz
import re
import os
import hashlib
from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict

# ============================================
# CONFIG
# ============================================
PDF_PATH = "/tmp/lumiville-catalogue.pdf"
IMG_DIR = "/app/frontend/public/product-images"
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
DPI = 200  # High-quality rendering

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

doc = fitz.open(PDF_PATH)
print(f"{'='*70}")
print("LUMI-VILLE FULL ENRICHMENT (Specs + HQ Images)")
print(f"{'='*70}")
print(f"PDF: {doc.page_count} pages")

# ============================================
# STEP 1: PARSE ALL PRODUCT SPECS FROM PDF TEXT
# ============================================
print(f"\n{'='*70}")
print("STEP 1: EXTRACTING SPECS FROM PDF TEXT")
print(f"{'='*70}")

LV_CODE = re.compile(r'(LV[LBUATR]+\d{4})', re.IGNORECASE)

def parse_product_block(text, code):
    """Extract specs from a text block near a product code."""
    specs = {}
    
    # Power
    m = re.search(r'(?:POWER|OUTPUT)\s*[:\-]?\s*(\d+\.?\d*)\s*W', text, re.I)
    if m:
        specs['power'] = f"{m.group(1)}W"
        specs['power_numeric'] = float(m.group(1))
    
    # Lumen
    m = re.search(r'(?:OUTPUT|LUMEN|LUMINOUS)\s*[:\-]?\s*(\d+)\s*(?:LM|lm|Lm)', text, re.I)
    if m:
        specs['lumen_output'] = f"{m.group(1)}LM"
        specs['lumen_numeric'] = int(m.group(1))
    
    # Lamp type
    m = re.search(r'LAMP\s*TYPE?\s*[:\-]?\s*([A-Z0-9\s]+?)(?:\n|DIFF|DIM|INPUT|MATERIAL)', text, re.I)
    if m:
        specs['lamp_type'] = m.group(1).strip()
    
    # Dimension
    m = re.search(r'DIMENSION\s*[:\-]?\s*([^\n]+)', text, re.I)
    if m:
        dim = m.group(1).strip()
        if dim != '-':
            specs['body_dimensions'] = dim
    
    # Material
    m = re.search(r'MATERIAL[S]?\s*[:\-]?\s*([^\n]+)', text, re.I)
    if m:
        specs['material'] = m.group(1).strip()
    
    # IP rating
    m = re.search(r'(IP\s*\d+)', text, re.I)
    if m:
        ip = m.group(1).replace(' ', '')
        specs['ip_rating'] = ip
        specs['ip_rating_normalized'] = ip
    
    # Input voltage
    m = re.search(r'INPUT\s*[:\-]?\s*([^\n]+)', text, re.I)
    if m:
        v = m.group(1).strip()
        specs['input_voltage'] = v
        specs['input_voltage_normalized'] = v
    
    # Diffuser
    m = re.search(r'DIFFUSER\s*[:\-]?\s*([^\n]+)', text, re.I)
    if m:
        specs['diffuser'] = m.group(1).strip()
    
    # Beam angle
    m = re.search(r'BEAM\s*(?:ANGLE)?\s*[:\-]?\s*(\d+)\s*°?', text, re.I)
    if m:
        specs['beam_angle_numeric'] = float(m.group(1))
        specs['beam_angle_type'] = f"{m.group(1)}°"
    
    # CRI
    m = re.search(r'CRI\s*[:\->]?\s*(\d+)', text, re.I)
    if m:
        specs['cri_numeric'] = int(m.group(1))
        specs['cri_values'] = [f"CRI {m.group(1)}"]
    
    # CCT values
    ccts_found = re.findall(r'(\d{4})\s*K', text, re.I)
    if ccts_found:
        cct_ints = sorted(set(int(c) for c in ccts_found if 2000 <= int(c) <= 7000))
        if cct_ints:
            specs['cct_values'] = cct_ints
            specs['cct_options'] = [f"{c}K" for c in cct_ints]
    
    # Dimming
    dimmings = []
    if re.search(r'DALI', text, re.I):
        dimmings.append('DALI')
    if re.search(r'TRIAC', text, re.I):
        dimmings.append('Triac')
    if re.search(r'0[\-/]?1[\-/]?10V', text, re.I):
        dimmings.append('0/1-10V')
    if re.search(r'NON[\-\s]*DIM', text, re.I):
        dimmings.append('Non-Dimmable')
    if dimmings:
        specs['dimming_options'] = dimmings
    
    # Colors/Finishes from material/description
    finishes = set()
    for finish_word in ['brass', 'bronze', 'black', 'white', 'graphite', 'silver', 'grey', 'gray', 
                        'stainless steel', 'copper', 'dark grey', 'antique', 'brown', 'aluminium', 'aluminum']:
        if re.search(finish_word, text, re.I):
            finishes.add(finish_word.title())
    if finishes:
        specs['colors'] = sorted(finishes)
        specs['body_finish_normalized'] = sorted(finishes)[0].lower().replace(' ', '-')
    
    return specs

# Parse every page
product_specs = {}  # code -> {specs}
page_category = {}  # page_num -> category string
page_series = {}    # page_num -> series name
page_codes = defaultdict(list)  # page_num -> [codes]

current_category = ""
current_series = ""

for page_num in range(doc.page_count):
    page = doc[page_num]
    text = page.get_text()
    
    # Detect category from page
    for cat in ['GARDEN LIGHT', 'BOLLARD', 'PATH LIGHT', 'INGROUND LIGHT', 'WALL LIGHT', 
                'DECK LIGHT', 'STEP LIGHT', 'HARDSCAPE', 'FLOOD LIGHT', 'CEILING LIGHT',
                'POST LIGHT', 'PENDANT', 'UNDERWATER', 'BOUNDARY LIGHT', 'PILLAR LIGHT',
                'SPIKE LIGHT', 'SURFACE MOUNTED', 'POOL LIGHT', 'LAMP', 'BULB', 'TRANSFORMER',
                'ACCESSORIES']:
        if cat in text.upper():
            current_category = cat
            break
    
    page_category[page_num] = current_category
    
    # Detect series name (usually at top of page)
    series_match = re.search(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*\n\s*Series', text, re.M)
    if series_match:
        current_series = series_match.group(1).upper()
    page_series[page_num] = current_series
    
    # Find all product codes on this page
    codes = list(set(LV_CODE.findall(text.upper())))
    if not codes:
        continue
    
    page_codes[page_num] = codes
    
    # For each code, extract the text block around it
    text_upper = text.upper()
    for code in codes:
        code_upper = code.upper()
        # Find the position of this code in text
        pos = text_upper.find(code_upper)
        if pos < 0:
            continue
        
        # Extract a window of text around the code (before next code or 500 chars)
        block_start = max(0, pos - 50)
        # Find next code after this one
        next_code_pos = len(text_upper)
        for other_code in codes:
            other_upper = other_code.upper()
            if other_upper == code_upper:
                continue
            opos = text_upper.find(other_upper, pos + len(code_upper))
            if opos > pos and opos < next_code_pos:
                next_code_pos = opos
        block_end = min(len(text_upper), next_code_pos, pos + 500)
        block = text[block_start:block_end]
        
        specs = parse_product_block(block, code_upper)
        specs['_page'] = page_num
        specs['_category'] = current_category
        specs['_series'] = current_series
        
        # Merge with existing (keep richer data)
        if code_upper in product_specs:
            existing = product_specs[code_upper]
            for k, v in specs.items():
                if v and (k not in existing or not existing[k]):
                    existing[k] = v
        else:
            product_specs[code_upper] = specs

print(f"Products with specs extracted: {len(product_specs)}")
# Stats
has_power = sum(1 for s in product_specs.values() if s.get('power_numeric'))
has_lumen = sum(1 for s in product_specs.values() if s.get('lumen_numeric'))
has_ip = sum(1 for s in product_specs.values() if s.get('ip_rating_normalized'))
has_dim = sum(1 for s in product_specs.values() if s.get('body_dimensions'))
has_cct = sum(1 for s in product_specs.values() if s.get('cct_values'))
has_mat = sum(1 for s in product_specs.values() if s.get('material'))
print(f"  With power: {has_power}, lumen: {has_lumen}, IP: {has_ip}")
print(f"  With dimensions: {has_dim}, CCT: {has_cct}, material: {has_mat}")

# ============================================
# STEP 2: HIGH-QUALITY IMAGE RENDERING FROM PDF PAGES
# ============================================
print(f"\n{'='*70}")
print("STEP 2: RENDERING HIGH-QUALITY IMAGES FROM PDF PAGES")
print(f"{'='*70}")

seen_hashes = set()
product_images = defaultdict(list)  # code -> [image_paths] (product cutouts)
app_images = defaultdict(list)      # code -> [image_paths] (application scenes)

# First, render product cutout images from embedded images at higher quality
# Use page rendering for images that are too small when extracted directly
for page_num, codes in sorted(page_codes.items()):
    if not codes:
        continue
    
    page = doc[page_num]
    raw_images = page.get_images(full=True)
    
    # Filter meaningful images
    meaningful = []
    for img_info in raw_images:
        xref = img_info[0]
        w, h = img_info[2], img_info[3]
        # Skip tiny logos, lumiville brand mark
        if w < 100 or h < 100:
            continue
        if (w == 146 and h == 185) or (w == 63 and h == 23):
            continue
        meaningful.append((xref, w, h, w * h))
    
    meaningful.sort(key=lambda x: x[3], reverse=True)
    
    # For pages with small embedded images, render the page at high DPI instead
    max_area = max((m[3] for m in meaningful), default=0)
    
    if max_area < 50000 and len(meaningful) > 0:
        # Images are too small - render the page at high DPI
        mat = fitz.Matrix(DPI / 72, DPI / 72)
        pix = page.get_pixmap(matrix=mat)
        
        # Save full page render as a shared image for all codes
        first_code = sorted(codes)[0]
        filename = f"{first_code}_hq_p{page_num}.png"
        filepath = os.path.join(IMG_DIR, filename)
        pix.save(filepath)
        
        img_hash = hashlib.md5(pix.tobytes()[:1000]).hexdigest()[:12]
        if img_hash not in seen_hashes:
            seen_hashes.add(img_hash)
            for code in codes:
                product_images[code.upper()].append(f"/product-images/{filename}")
        continue
    
    # Extract individual images
    extracted_idx = 0
    for xref, w, h, area in meaningful:
        try:
            base_img = doc.extract_image(xref)
            if not base_img:
                continue
            
            img_bytes = base_img["image"]
            img_ext = base_img["ext"]
            
            img_hash = hashlib.md5(img_bytes).hexdigest()[:12]
            if img_hash in seen_hashes:
                continue
            seen_hashes.add(img_hash)
            
            # If image is decent quality (>200px in both dims), save directly
            if w >= 200 and h >= 200:
                target_code = codes[min(extracted_idx, len(codes) - 1)].upper()
                filename = f"{target_code}_hq_p{page_num}.{img_ext}"
                filepath = os.path.join(IMG_DIR, filename)
                with open(filepath, "wb") as f:
                    f.write(img_bytes)
                product_images[target_code].append(f"/product-images/{filename}")
                extracted_idx += 1
            elif w >= 100 and h >= 100:
                # Medium quality - still save but render page region for better quality
                # Get image position on page
                rects = page.get_image_rects(xref)
                if rects:
                    rect = rects[0]
                    # Render just this region at high DPI
                    clip = rect
                    mat = fitz.Matrix(DPI / 72 * 1.5, DPI / 72 * 1.5)  # Even higher DPI for small images
                    pix = page.get_pixmap(matrix=mat, clip=clip)
                    
                    target_code = codes[min(extracted_idx, len(codes) - 1)].upper()
                    filename = f"{target_code}_hq_p{page_num}.png"
                    filepath = os.path.join(IMG_DIR, filename)
                    pix.save(filepath)
                    product_images[target_code].append(f"/product-images/{filename}")
                    extracted_idx += 1
                    
        except Exception as e:
            continue

print(f"Product images rendered: {sum(len(v) for v in product_images.values())}")
print(f"Products with HQ images: {len(product_images)}")

# ============================================
# STEP 3: APPLICATION IMAGES (assigned to specific codes)
# ============================================
print(f"\n{'='*70}")
print("STEP 3: APPLICATION IMAGES (code-specific)")
print(f"{'='*70}")

app_saved = 0
for page_num in range(doc.page_count):
    if page_num in page_codes and page_codes[page_num]:
        continue  # Skip product pages
    
    page = doc[page_num]
    raw_images = page.get_images(full=True)
    
    large_imgs = [(img[0], img[2], img[3]) for img in raw_images if img[2] >= 400 and img[3] >= 400]
    if not large_imgs:
        continue
    
    # Find nearest product codes - look FORWARD only (app image introduces the products after it)
    target_codes = []
    for look in range(page_num + 1, min(page_num + 4, doc.page_count)):
        if look in page_codes and page_codes[look]:
            target_codes = page_codes[look]
            break
    
    # If no forward codes, look backward
    if not target_codes:
        for look in range(page_num - 1, max(page_num - 3, -1), -1):
            if look in page_codes and page_codes[look]:
                target_codes = page_codes[look]
                break
    
    if not target_codes:
        continue
    
    for xref, w, h in large_imgs:
        try:
            base_img = doc.extract_image(xref)
            if not base_img:
                continue
            img_bytes = base_img["image"]
            img_ext = base_img["ext"]
            
            img_hash = hashlib.md5(img_bytes).hexdigest()[:12]
            if img_hash in seen_hashes:
                continue
            seen_hashes.add(img_hash)
            
            # If the extracted image is small, render at high DPI
            if w < 800 or h < 600:
                rects = page.get_image_rects(xref)
                if rects:
                    mat = fitz.Matrix(DPI / 72 * 1.5, DPI / 72 * 1.5)
                    pix = page.get_pixmap(matrix=mat, clip=rects[0])
                    first_code = sorted(target_codes)[0].upper()
                    filename = f"{first_code}_app_hq_p{page_num}.png"
                    filepath = os.path.join(IMG_DIR, filename)
                    pix.save(filepath)
                else:
                    first_code = sorted(target_codes)[0].upper()
                    filename = f"{first_code}_app_hq_p{page_num}.{img_ext}"
                    filepath = os.path.join(IMG_DIR, filename)
                    with open(filepath, "wb") as f:
                        f.write(img_bytes)
            else:
                first_code = sorted(target_codes)[0].upper()
                filename = f"{first_code}_app_hq_p{page_num}.{img_ext}"
                filepath = os.path.join(IMG_DIR, filename)
                with open(filepath, "wb") as f:
                    f.write(img_bytes)
            
            img_path = f"/product-images/{filename}"
            # Assign ONLY to the specific codes on the nearest product page
            for code in target_codes:
                app_images[code.upper()].append(img_path)
            app_saved += 1
            
        except Exception:
            continue

print(f"Application images saved: {app_saved}")
print(f"Products with app images: {len(app_images)}")

doc.close()

# ============================================
# STEP 4: UPDATE MONGODB WITH ENRICHED DATA
# ============================================
print(f"\n{'='*70}")
print("STEP 4: UPDATING MONGODB")
print(f"{'='*70}")

# Get all LV products
all_lv = list(db.products.find(
    {"base_code": {"$regex": "^LV", "$options": "i"}},
    {"_id": 1, "base_code": 1, "family": 1, "is_parent": 1, "parent_id": 1,
     "images": 1, "primary_image": 1, "hero_image": 1, "product_id": 1,
     "configurator": 1}
))

code_to_docs = defaultdict(list)
for d in all_lv:
    code_to_docs[d["base_code"].upper()].append(d)

# Aggregate specs by family for configurator
family_specs = defaultdict(lambda: {
    'cct_values': set(), 'cri_values': set(), 'ip_ratings': set(),
    'finishes': set(), 'dimming_options': set(), 'beam_angles': set(),
    'materials': set(), 'lamp_types': set()
})

for code, specs in product_specs.items():
    docs = code_to_docs.get(code, [])
    for d in docs:
        fam = d.get('family', '')
        fs = family_specs[fam]
        for cct in specs.get('cct_values', []):
            fs['cct_values'].add(cct)
        for cri in specs.get('cri_values', []):
            fs['cri_values'].add(cri)
        if specs.get('ip_rating_normalized'):
            fs['ip_ratings'].add(specs['ip_rating_normalized'])
        for c in specs.get('colors', []):
            fs['finishes'].add(c)
        for d_opt in specs.get('dimming_options', []):
            fs['dimming_options'].add(d_opt)
        if specs.get('beam_angle_type'):
            fs['beam_angles'].add(specs['beam_angle_type'])
        if specs.get('material'):
            fs['materials'].add(specs['material'])
        if specs.get('lamp_type'):
            fs['lamp_types'].add(specs['lamp_type'])

# Update each product
updated = 0
for code, specs in product_specs.items():
    docs = code_to_docs.get(code, [])
    for d in docs:
        fam = d.get('family', '')
        fs = family_specs[fam]
        
        update_fields = {}
        
        # Direct spec fields
        for field in ['power', 'power_numeric', 'lumen_output', 'lumen_numeric',
                      'ip_rating', 'ip_rating_normalized', 'input_voltage', 'input_voltage_normalized',
                      'beam_angle_numeric', 'beam_angle_type', 'cri_numeric',
                      'body_dimensions', 'material', 'diffuser', 'lamp_type']:
            if specs.get(field):
                update_fields[field] = specs[field]
        
        # Array fields
        if specs.get('cct_values'):
            update_fields['cct_values'] = specs['cct_values']
        if specs.get('cct_options'):
            update_fields['cct_options'] = specs['cct_options']
        if specs.get('cri_values'):
            update_fields['cri_values'] = specs['cri_values']
        if specs.get('dimming_options'):
            update_fields['dimming_options'] = specs['dimming_options']
        if specs.get('colors'):
            update_fields['colors'] = specs['colors']
        if specs.get('body_finish_normalized'):
            update_fields['body_finish_normalized'] = specs['body_finish_normalized']
        
        # Build configurator options (family-level)
        configurator = d.get('configurator', {})
        options = configurator.get('options', {}) if configurator else {}
        option_labels = configurator.get('option_labels', {}) if configurator else {}
        
        # CCT
        all_ccts = sorted(fs['cct_values'])
        if all_ccts:
            options['color_temperature'] = [f"{c}K" for c in all_ccts]
            option_labels['color_temperature'] = 'Color Temperature'
        
        # IP Rating
        all_ips = sorted(fs['ip_ratings'])
        if all_ips:
            options['ip_rating'] = all_ips
            option_labels['ip_rating'] = 'IP Rating'
        
        # Finish
        all_finishes = sorted(fs['finishes'])
        if all_finishes:
            options['body_finish'] = all_finishes
            option_labels['body_finish'] = 'Body Finish'
        
        # Dimming
        all_dimmings = sorted(fs['dimming_options'])
        if all_dimmings:
            options['dimming'] = all_dimmings
            option_labels['dimming'] = 'Dimming'
        
        # Material
        all_mats = sorted(fs['materials'])
        if all_mats:
            options['material'] = all_mats
            option_labels['material'] = 'Material'
        
        if options:
            update_fields['configurator'] = {'options': options, 'option_labels': option_labels}
        
        # Images - product first, then app, no duplicates
        existing_imgs = d.get('images', [])
        new_product_imgs = product_images.get(code, [])
        new_app_imgs = app_images.get(code, [])
        
        # Remove old lower-quality images and placeholders
        old_to_remove = set()
        for img in existing_imgs:
            if 'LUMIVILLE.jpg' in img:
                old_to_remove.add(img)
            # Remove old non-HQ extracted images (the _p*.jpeg ones from first run)
            if re.match(r'/product-images/LV.+_p\d+\.jpeg$', img):
                old_to_remove.add(img)
            if re.match(r'/product-images/LV.+_app_p\d+\.jpeg$', img):
                old_to_remove.add(img)
        
        cleaned_existing = [img for img in existing_imgs if img not in old_to_remove]
        
        # Order: HQ product images first, then existing specific images, then app images
        final_images = list(dict.fromkeys(
            new_product_imgs + cleaned_existing + new_app_imgs
        ))
        
        if final_images:
            update_fields['images'] = final_images
            update_fields['primary_image'] = final_images[0]
            if d.get('is_parent') and new_product_imgs:
                update_fields['hero_image'] = new_product_imgs[0]
        
        update_fields['catalogue_enriched'] = True
        update_fields['enriched_at'] = datetime.now(timezone.utc).isoformat()
        
        if update_fields:
            db.products.update_one({"_id": d["_id"]}, {"$set": update_fields})
            updated += 1

print(f"Products updated with specs: {updated}")

# ============================================
# STEP 5: PROPAGATE SPECS TO VARIANTS
# ============================================
print(f"\n{'='*70}")
print("STEP 5: PROPAGATING TO VARIANTS")
print(f"{'='*70}")

# For variants that didn't get direct specs, inherit from parent
variants_updated = 0
for d in all_lv:
    if d.get('is_parent'):
        continue
    
    code = d['base_code'].upper()
    if code in product_specs:
        continue  # Already enriched directly
    
    parent_id = d.get('parent_id')
    if not parent_id:
        continue
    
    parent = db.products.find_one(
        {"product_id": parent_id},
        {"_id": 0, "configurator": 1, "cct_values": 1, "cct_options": 1,
         "ip_rating_normalized": 1, "dimming_options": 1, "colors": 1,
         "body_finish_normalized": 1, "images": 1, "primary_image": 1,
         "material": 1, "diffuser": 1, "lamp_type": 1,
         "cri_values": 1, "cri_numeric": 1}
    )
    
    if not parent:
        continue
    
    update = {}
    # Inherit configurator and array fields from parent
    for field in ['configurator', 'cct_values', 'cct_options', 'ip_rating_normalized',
                  'dimming_options', 'colors', 'body_finish_normalized',
                  'material', 'diffuser', 'lamp_type', 'cri_values', 'cri_numeric']:
        if parent.get(field) and not db.products.find_one({"_id": d["_id"], field: {"$exists": True, "$ne": None, "$ne": []}}):
            update[field] = parent[field]
    
    # If variant still has placeholder image, inherit parent images
    current_imgs = d.get('images', [])
    if not current_imgs or current_imgs == ['/product-images/LUMIVILLE.jpg']:
        parent_imgs = parent.get('images', [])
        if parent_imgs:
            update['images'] = parent_imgs
            update['primary_image'] = parent.get('primary_image')
    
    if update:
        update['catalogue_enriched'] = True
        db.products.update_one({"_id": d["_id"]}, {"$set": update})
        variants_updated += 1

print(f"Variants enriched via parent: {variants_updated}")

# ============================================
# STEP 6: FINAL STATS
# ============================================
print(f"\n{'='*70}")
print("FINAL ENRICHMENT STATS")
print(f"{'='*70}")

total_lv = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}})
enriched = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "catalogue_enriched": True})
with_power = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "power_numeric": {"$exists": True, "$ne": None}})
with_lumen = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "lumen_numeric": {"$exists": True, "$ne": None}})
with_ip = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "ip_rating_normalized": {"$exists": True, "$ne": None}})
with_cct = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "cct_values": {"$exists": True, "$ne": []}})
with_config = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "configurator.options": {"$exists": True}})
with_placeholder = db.products.count_documents({"base_code": {"$regex": "^LV", "$options": "i"}, "images": "/product-images/LUMIVILLE.jpg"})

print(f"Total LV products: {total_lv}")
print(f"Enriched: {enriched}/{total_lv} ({enriched*100//total_lv}%)")
print(f"With power_numeric: {with_power}")
print(f"With lumen_numeric: {with_lumen}")
print(f"With IP normalized: {with_ip}")
print(f"With CCT values: {with_cct}")
print(f"With configurator: {with_config}")
print(f"Still placeholder images: {with_placeholder}")
print("DONE!")
