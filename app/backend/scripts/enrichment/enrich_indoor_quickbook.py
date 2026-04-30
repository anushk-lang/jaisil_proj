"""
Enrich indoor products from NEW INDOOR QUICKBOOK 2023.pdf catalogue.
- Extract product specs (power, voltage, lumen, beam, CRI, IP, dimensions, CCT)
- Extract high-quality product images from each page
- Map images to product codes using page position
- Enrich existing DB records, add missing products
- Update child variants
"""
import asyncio, re, uuid, os, fitz
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from PIL import Image
from io import BytesIO

OUTPUT_DIR = "/app/frontend/public/product-images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

MIN_CCT = {3000, 4000, 5000}
DEFAULT_DIMMING = "On/Off, DALI, 1-10V, 0-10V, Phase Dimming"
DIMMING_LIST = ["On/Off", "DALI", "1-10V", "0-10V", "Phase"]
MIN_IMG_AREA = 10000  # min pixel area for useful images

def clean(v):
    if v is None: return None
    s = str(v).strip().replace("\n", ", ")
    return s if s and s.lower() not in ("none", "") else None

def extract_number(s):
    if not s: return None
    m = re.search(r'[\d.]+', str(s))
    return float(m.group()) if m else None

def extract_beam_angles(s):
    return [float(x) for x in re.findall(r'[\d.]+', str(s))] if s else []

def extract_cct_values(s):
    return [int(x) for x in re.findall(r'(\d{4,5})K?', str(s))] if s else []

def normalize_finish(s):
    return [p.strip().title() for p in re.split(r'[/,]+', str(s)) if p.strip()] if s else []


def parse_pdf(pdf_path):
    """Parse the entire PDF for product data and image positions."""
    doc = fitz.open(pdf_path)
    products = {}
    current_family = None
    page_codes = {}  # page_num -> [codes]
    page_images = {}  # page_num -> [(xref, width, height, bbox)]

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        lines = [l.strip() for l in text.split('\n') if l.strip()]

        # Detect family name from heading
        for l in lines[:5]:
            if (l.isupper() and 2 < len(l) < 30
                and not any(kw in l for kw in ['POWER','INPUT','LUMEN','DIM:','BEAM','CRI','IP ','RATING','FINISH','AVAILABLE','APPLICATION','CCT','BLACK','WHITE','GOLD'])
                and not any(c.isdigit() for c in l)):
                current_family = l.strip()

        # Find product codes
        full_text = '\n'.join(lines)
        code_matches = list(re.finditer(r'\b(LBP?\d{4,5})\b', full_text))
        codes_on_page = list(dict.fromkeys([m.group(1) for m in code_matches]))  # unique, ordered
        page_codes[page_num] = codes_on_page

        for idx, match in enumerate(code_matches):
            code = match.group(1)
            if code in products:
                continue
            start = match.start()
            before_start = code_matches[idx-1].end() if idx > 0 else 0
            after_end = code_matches[idx+1].start() if idx < len(code_matches)-1 else len(full_text)
            context = full_text[before_start:after_end]

            specs = {}
            pw = re.search(r'POWER[:\s]*(\d+W)', context, re.I)
            if pw: specs['power'] = pw.group(1)
            inp = re.search(r'INPUT[:\s]*([\w\d\-,./\s]+?(?:VAC|V(?:\s|,|$)))', context, re.I)
            if inp: specs['voltage'] = inp.group(1).strip().rstrip(',')
            lm = re.search(r'LUMEN\s*[:]\s*([\d\-/lmLM\s.]+)', context, re.I)
            if lm: specs['lumen'] = lm.group(1).strip()
            dim = re.search(r'DIM[:\s]*([\w\dØΦx×X\s\-\.]+?(?:mm|MM))', context, re.I)
            if dim: specs['dimension'] = dim.group(1).strip()
            beam = re.search(r'BEAM[:\s]*([\d°/\-\s]+)', context, re.I)
            if beam: specs['beam_angle'] = beam.group(1).strip().rstrip('/')
            cri_m = re.search(r'CRI[:\s>＞]*([\d+/]+)', context, re.I)
            if cri_m: specs['cri'] = cri_m.group(1).strip()
            ip_m = re.search(r'IP\s*(?:RATING)?[:\s]*(IP\s*\d+)', context, re.I)
            if ip_m: specs['ip_rating'] = ip_m.group(1).replace(' ', '')
            cct_m = re.search(r'(?:CCT|Available\s+CCT)[:\s]*([\dK/\s,]+)', context, re.I)
            if cct_m: specs['cct'] = cct_m.group(1).strip()

            products[code] = {
                'page': page_num,
                'family': current_family,
                'specs': specs
            }

        # Extract images on this page
        imgs = page.get_images(full=True)
        page_images[page_num] = []
        for img_info in imgs:
            xref = img_info[0]
            w = img_info[2]
            h = img_info[3]
            if w * h >= MIN_IMG_AREA:
                page_images[page_num].append((xref, w, h))

    return doc, products, page_codes, page_images


def extract_best_image(doc, xref):
    """Extract image data from PDF by xref."""
    try:
        base_image = doc.extract_image(xref)
        if not base_image:
            return None
        img_data = base_image["image"]
        if len(img_data) < 1000:
            return None
        pil_img = Image.open(BytesIO(img_data))
        if pil_img.width < 80 or pil_img.height < 80:
            return None
        return pil_img
    except:
        return None


def save_image(pil_img, base_code):
    """Save image as JPEG."""
    out_path = os.path.join(OUTPUT_DIR, f"{base_code}.jpg")
    if pil_img.mode in ('RGBA', 'P', 'LA'):
        bg = Image.new('RGB', pil_img.size, (255, 255, 255))
        if pil_img.mode == 'P':
            pil_img = pil_img.convert('RGBA')
        bg.paste(pil_img, mask=pil_img.split()[-1] if 'A' in pil_img.mode else None)
        pil_img = bg
    elif pil_img.mode != 'RGB':
        pil_img = pil_img.convert('RGB')
    pil_img.save(out_path, 'JPEG', quality=90, optimize=True)
    return out_path


async def main():
    mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get("DB_NAME", "lumibright_cms")]

    print("=== STEP 1: Parsing PDF ===")
    doc, products, page_codes, page_images = parse_pdf("/app/backend/indoor_quickbook_2023.pdf")
    families = set(p['family'] for p in products.values() if p['family'])
    print(f"Parsed {len(products)} products across {len(families)} families")

    # --- STEP 2: DB cross-reference ---
    print("\n=== STEP 2: DB Cross-reference ===")
    found_codes = []
    missing_codes = []
    for code in products:
        if await db.products.find_one({"base_code": code}, {"_id": 1}):
            found_codes.append(code)
        else:
            missing_codes.append(code)
    print(f"Found in DB: {len(found_codes)}, Missing: {len(missing_codes)}")
    if missing_codes:
        print(f"  Missing: {missing_codes}")

    # --- STEP 3: Extract images and map to products ---
    print("\n=== STEP 3: Extracting images ===")
    img_extracted = 0
    img_updated_db = 0
    code_to_best_img = {}  # code -> pil_img

    for page_num, codes in page_codes.items():
        imgs = page_images.get(page_num, [])
        if not codes or not imgs:
            continue
        # Sort images by area (largest = most likely product photo)
        imgs_sorted = sorted(imgs, key=lambda x: x[1]*x[2], reverse=True)
        # Pick the best (largest) product image, skip very small ones
        best_product_imgs = []
        for xref, w, h in imgs_sorted:
            pil = extract_best_image(doc, xref)
            if pil and pil.width >= 100 and pil.height >= 100:
                best_product_imgs.append((pil, pil.width * pil.height))
        if not best_product_imgs:
            continue

        # Map: if 1 code on page, assign best image; if multiple, distribute
        if len(codes) == 1:
            code_to_best_img[codes[0]] = best_product_imgs[0][0]
        elif len(codes) <= len(best_product_imgs):
            for i, code in enumerate(codes):
                if i < len(best_product_imgs):
                    code_to_best_img[code] = best_product_imgs[i][0]
        else:
            # More codes than images - assign best to first, rest share
            for i, code in enumerate(codes):
                idx = min(i, len(best_product_imgs) - 1)
                if code not in code_to_best_img:
                    code_to_best_img[code] = best_product_imgs[idx][0]

    # Save images and update DB
    for code, pil_img in code_to_best_img.items():
        out_path = os.path.join(OUTPUT_DIR, f"{code}.jpg")
        existing_size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
        new_area = pil_img.width * pil_img.height

        # Only replace if new image is better quality (larger area or no existing)
        if existing_size > 0:
            try:
                existing_img = Image.open(out_path)
                existing_area = existing_img.width * existing_img.height
                if existing_area >= new_area * 0.9:
                    continue  # Existing is comparable or better
            except:
                pass

        save_image(pil_img, code)
        img_extracted += 1

        # Update DB
        prod = await db.products.find_one({"base_code": code}, {"_id": 1, "images": 1})
        if prod:
            img_path = f"/product-images/{code}.jpg"
            cur_imgs = prod.get("images", [])
            new_imgs = [img_path] + [i for i in cur_imgs if i != img_path]
            await db.products.update_one({"_id": prod["_id"]}, {"$set": {"primary_image": img_path, "images": new_imgs}})
            img_updated_db += 1

    print(f"Extracted/replaced {img_extracted} images, updated {img_updated_db} DB records")

    # --- STEP 4: Enrich existing products ---
    print("\n=== STEP 4: Enriching existing products ===")
    enriched = 0
    for code in found_codes:
        mp = products[code]
        specs = mp['specs']
        if not specs:
            continue
        doc_prod = await db.products.find_one({"base_code": code}, {"_id": 1, "structured_specs": 1, "skus": 1, "configurator": 1, "family": 1})
        if not doc_prod:
            continue

        ss = doc_prod.get("structured_specs") or {}
        e = ss.get("Electrical", {})
        o = ss.get("Optical", {})
        p = ss.get("Physical", {})
        config = doc_prod.get("configurator") or {}
        config_opts = config.get("options") or {}

        upd = {}
        changed = False

        if specs.get('voltage') and not e.get('Input Voltage'):
            e['Input Voltage'] = specs['voltage']; changed = True
        if specs.get('power') and not e.get('Wattage'):
            e['Wattage'] = specs['power']; changed = True
        if not e.get('Dimming'):
            e['Dimming'] = DEFAULT_DIMMING; changed = True

        if specs.get('cri') and not o.get('CRI'):
            cri_val = specs['cri'].replace('+', '')
            o['CRI'] = f">{cri_val}" if cri_val.isdigit() else specs['cri']; changed = True
        if specs.get('beam_angle') and not o.get('Beam Angle'):
            o['Beam Angle'] = specs['beam_angle']; changed = True
        if specs.get('lumen') and not o.get('Lumen Output'):
            o['Lumen Output'] = specs['lumen']; changed = True

        if specs.get('ip_rating') and not p.get('IP Rating'):
            p['IP Rating'] = specs['ip_rating']; changed = True
        if specs.get('dimension') and not p.get('Dimensions'):
            p['Dimensions'] = specs['dimension']; changed = True

        if changed:
            ss['Electrical'] = e; ss['Optical'] = o; ss['Physical'] = p
            upd['structured_specs'] = ss

        # Numeric fields
        pn = extract_number(specs.get('power'))
        if pn and not doc_prod.get('power_numeric'):
            upd['power_numeric'] = pn
        cn = extract_number(specs.get('cri'))
        if cn and not doc_prod.get('cri_numeric'):
            upd['cri_numeric'] = cn
        ba = extract_beam_angles(specs.get('beam_angle'))
        if ba and not doc_prod.get('beam_angle_numeric'):
            upd['beam_angle_numeric'] = ba[0]

        # CCT merge
        ccts = extract_cct_values(specs.get('cct', ''))
        existing_cct = set(doc_prod.get('cct_values') or [])
        merged_cct = sorted(existing_cct | set(ccts) | MIN_CCT)
        if set(merged_cct) != existing_cct:
            upd['cct_values'] = merged_cct

        # IP rating
        if specs.get('ip_rating') and not doc_prod.get('ip_rating_normalized'):
            upd['ip_rating_normalized'] = specs['ip_rating'].upper()

        # Configurator
        if merged_cct:
            config_opts['color_temperature'] = sorted(set(config_opts.get('color_temperature', [])) | {f"{c}K" for c in merged_cct})
        if ba and not config_opts.get('beam_angle'):
            config_opts['beam_angle'] = [f"{int(b)}°" for b in ba[:5]]
        config_opts['dimming'] = DIMMING_LIST
        config['options'] = config_opts
        upd['configurator'] = config

        # SKU enrichment
        skus = doc_prod.get("skus", [])
        for s in skus:
            if specs.get('power') and not s.get('wattage'):
                s['wattage'] = specs['power']
            if specs.get('lumen') and not s.get('lumen_output'):
                s['lumen_output'] = specs['lumen']
            if not s.get('color_temperature'):
                s['color_temperature'] = '3000K'
            if ba and not s.get('beam_angle'):
                s['beam_angle'] = f"{int(ba[0])}°"
            if specs.get('ip_rating') and not s.get('ip_rating'):
                s['ip_rating'] = specs['ip_rating']
        upd['skus'] = skus

        if upd:
            await db.products.update_one({"_id": doc_prod["_id"]}, {"$set": upd})
            enriched += 1

    print(f"Enriched {enriched} existing products with catalogue data")

    # --- STEP 5: Add missing products ---
    print("\n=== STEP 5: Adding missing products ===")
    added = 0
    for code in missing_codes:
        if await db.products.find_one({"base_code": code}):
            continue
        mp = products[code]
        specs = mp['specs']
        fam = (mp['family'] or 'INDOOR').upper()

        # Find sibling for collection/category info
        sib = await db.products.find_one(
            {"family": {"$regex": f"^{re.escape(fam)}$", "$options": "i"}, "is_parent": True},
            {"_id": 0, "collection_slug": 1, "category": 1, "category_slug": 1, "application_slugs": 1, "mounting_types": 1}
        )

        ba = extract_beam_angles(specs.get('beam_angle', ''))
        ccts = extract_cct_values(specs.get('cct', ''))
        merged_cct = sorted(set(ccts) | MIN_CCT)

        np_doc = {
            "product_id": str(uuid.uuid4()), "base_code": code,
            "name": f"{fam} {code}", "family": fam,
            "category": sib.get("category", "SPOT LIGHT") if sib else "SPOT LIGHT",
            "category_slug": sib.get("category_slug", "spot-light") if sib else "spot-light",
            "collection_slug": sib.get("collection_slug", "lumibright-pro") if sib else "lumibright-pro",
            "primary_image": f"/product-images/{code}.jpg",
            "images": [f"/product-images/{code}.jpg"],
            "description": f"{fam} {specs.get('power','')} indoor light".strip(),
            "skus": [{"sku_code": code, "color_temperature": "3000K",
                      "beam_angle": f"{int(ba[0])}°" if ba else None,
                      "wattage": specs.get('power'), "lumen_output": specs.get('lumen'),
                      "ip_rating": specs.get('ip_rating', 'IP20'), "price": None}],
            "sku_count": 1,
            "configurator": {"options": {
                "color_temperature": sorted({f"{c}K" for c in merged_cct}),
                "beam_angle": [f"{int(b)}°" for b in ba[:5]] if ba else [],
                "dimming": DIMMING_LIST}},
            "structured_specs": {
                "Electrical": {k: v for k, v in {"Input Voltage": specs.get('voltage'), "Wattage": specs.get('power'), "Dimming": DEFAULT_DIMMING}.items() if v},
                "Optical": {k: v for k, v in {"CRI": f">{specs['cri']}" if specs.get('cri') else None, "Beam Angle": specs.get('beam_angle'), "Lumen Output": specs.get('lumen')}.items() if v},
                "Physical": {k: v for k, v in {"IP Rating": specs.get('ip_rating', 'IP20'), "Dimensions": specs.get('dimension')}.items() if v},
            },
            "mounting_types": sib.get("mounting_types", ["recessed"]) if sib else ["recessed"],
            "application_slugs": sib.get("application_slugs", []) if sib else [],
            "is_parent": True, "public_visible": True,
            "power_numeric": extract_number(specs.get('power')),
            "cri_numeric": extract_number(specs.get('cri')),
            "beam_angle_numeric": ba[0] if ba else None,
            "cct_values": merged_cct,
            "ip_rating_normalized": specs.get('ip_rating', 'IP20').upper(),
            "status": "published",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "indoor_quickbook_2023",
        }
        await db.products.insert_one(np_doc)
        added += 1
    print(f"Added {added} new products")

    # --- STEP 6: Enrich child variants ---
    print("\n=== STEP 6: Enriching child variants ===")
    families_in_catalogue = set(p['family'].upper() for p in products.values() if p['family'])
    child_query = {"family": {"$in": list(families_in_catalogue)}, "parent_id": {"$exists": True}}
    child_count = await db.products.count_documents(child_query)
    print(f"Found {child_count} child variants to check...")
    cursor = db.products.find(child_query)
    child_updated = 0
    async for cdoc in cursor:
        update = {}
        ss = cdoc.get("structured_specs") or {}
        elec = ss.get("Electrical", {})
        opt = ss.get("Optical", {})
        phys = ss.get("Physical", {})
        skus = cdoc.get("skus", [])
        changed = False

        existing_cct = set(cdoc.get("cct_values") or [])
        merged = existing_cct | MIN_CCT
        if merged != existing_cct:
            update["cct_values"] = sorted(merged)
            opt["CCT Options"] = ", ".join(f"{c}K" for c in sorted(merged))
            changed = True
        for s in skus:
            if not s.get("color_temperature"):
                s["color_temperature"] = "3000K"
                changed = True
        if not elec.get("Dimming"):
            elec["Dimming"] = DEFAULT_DIMMING
            changed = True
        if not cdoc.get("ip_rating_normalized"):
            update["ip_rating_normalized"] = "IP20"
            phys["IP Rating"] = "IP20"
            changed = True
        if changed:
            ss["Electrical"] = elec
            ss["Optical"] = opt
            ss["Physical"] = phys
            update["structured_specs"] = ss
            update["skus"] = skus
            await db.products.update_one({"_id": cdoc["_id"]}, {"$set": update})
            child_updated += 1

    print(f"Child variants updated: {child_updated}")
    print(f"\n=== SUMMARY ===")
    print(f"Products parsed: {len(products)}")
    print(f"Enriched: {enriched}, Added: {added}")
    print(f"Images extracted: {img_extracted}, DB updated: {img_updated_db}")
    print(f"Children updated: {child_updated}")

asyncio.run(main())
