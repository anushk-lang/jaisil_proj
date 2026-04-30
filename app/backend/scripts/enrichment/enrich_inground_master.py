"""
Enrich inground light products from master Excel.
- Parse & enrich existing products
- Add missing families/products
- Extract images: prefer images WITHOUT 'lumibright' logo (check file size & quality)
- Apply smart defaults (CCT, beam, IP, dimming)
- Enrich child variants
"""
import asyncio, re, uuid, os, openpyxl
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from PIL import Image
from io import BytesIO

OUTPUT_DIR = "/app/frontend/public/product-images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

MIN_CCT = {3000, 4000, 5000}
DEFAULT_DIMMING = "On/Off, DALI, 1-10V, 0-10V, Phase Dimming"
DIMMING_LIST = ["On/Off", "DALI", "1-10V", "0-10V", "Phase"]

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

def has_logo_text(pil_img):
    """Heuristic: images with logo tend to have specific patterns.
    We compare image brightness/variance in bottom strip where logos usually sit."""
    try:
        # Check if image has a text-heavy bottom band (logo area)
        w, h = pil_img.size
        if h < 100 or w < 100:
            return False
        # Sample bottom 15% of the image
        bottom = pil_img.crop((0, int(h * 0.85), w, h))
        from PIL import ImageStat
        stat = ImageStat.Stat(bottom.convert('L'))
        # High contrast in bottom = likely has text/logo
        # Low mean with high stddev = dark text on light bg or logo overlay
        if stat.stddev[0] > 60 and stat.mean[0] > 200:
            return True  # Likely white bg with dark text/logo
        if stat.stddev[0] > 50 and stat.mean[0] < 50:
            return True  # Dark bg with bright text/logo
    except:
        pass
    return False

async def main():
    mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get("DB_NAME", "lumibright_cms")]
    wb = openpyxl.load_workbook("/app/backend/master_inground.xlsx", data_only=True)
    ws = wb["Sheet1"]

    # --- STEP 1: Parse ---
    master = {}; cur_fam = None; row_to_code = {}
    for r in range(2, ws.max_row + 1):
        art = ws.cell(r, 3).value; fam = ws.cell(r, 4).value
        if fam: cur_fam = str(fam).strip()
        if not art: continue
        art = str(art).strip()
        if not art.startswith("L"): continue
        row_to_code[r] = art
        master[art] = {
            "sku": art, "family": cur_fam,
            "led_chip": clean(ws.cell(r, 5).value), "power": clean(ws.cell(r, 6).value),
            "voltage": clean(ws.cell(r, 7).value), "cct": clean(ws.cell(r, 8).value),
            "lumen": clean(ws.cell(r, 9).value), "beam_angle": clean(ws.cell(r, 10).value),
            "cri": clean(ws.cell(r, 11).value), "ip_rating": clean(ws.cell(r, 12).value),
            "finish": clean(ws.cell(r, 13).value), "dimension": clean(ws.cell(r, 14).value),
            "optics": clean(ws.cell(r, 15).value), "cover": clean(ws.cell(r, 16).value),
            "housing": clean(ws.cell(r, 17).value), "warranty": clean(ws.cell(r, 18).value),
            "lifetime": clean(ws.cell(r, 19).value),
        }
    print(f"Parsed {len(master)} products across {len(set(m['family'] for m in master.values()))} families")

    # --- STEP 2: Compare DB ---
    missing, found = [], []
    for art in master:
        if await db.products.find_one({"base_code": art}, {"_id": 1}):
            found.append(art)
        else:
            missing.append(art)
    print(f"Found: {len(found)}, Missing: {len(missing)}")
    if missing:
        by_f = {}
        for c in missing: by_f.setdefault(master[c]["family"], []).append(c)
        for f in sorted(by_f): print(f"  MISSING {f}: {len(by_f[f])} products - {by_f[f][:5]}{'...' if len(by_f[f])>5 else ''}")

    # --- STEP 3: Enrich existing ---
    enriched = 0
    for art in found:
        mp = master[art]
        doc = await db.products.find_one({"base_code": art}, {"_id": 1, "structured_specs": 1, "skus": 1, "configurator": 1})
        if not doc: continue
        ss = doc.get("structured_specs") or {}
        e = ss.get("Electrical", {}); o = ss.get("Optical", {}); p = ss.get("Physical", {}); led = ss.get("LED", {})
        config = doc.get("configurator") or {}; config_opts = config.get("options") or {}
        if mp["voltage"]: e["Input Voltage"] = mp["voltage"]
        if mp["power"]: e["Wattage"] = mp["power"]
        e["Dimming"] = DEFAULT_DIMMING
        if mp["cri"]: o["CRI"] = f">{mp['cri']}" if str(mp["cri"]).replace("+","").isdigit() else mp["cri"]
        if mp["cct"]: o["CCT Options"] = mp["cct"]
        if mp["beam_angle"]: o["Beam Angle"] = mp["beam_angle"]
        if mp["lumen"]: o["Lumen Output"] = mp["lumen"]
        if mp["optics"]: o["Optics"] = mp["optics"]
        if mp["housing"]: p["Housing Material"] = mp["housing"]
        if mp["cover"]: p["Cover Material"] = mp["cover"]
        if mp["ip_rating"]: p["IP Rating"] = mp["ip_rating"]
        if mp["dimension"]: p["Dimensions"] = mp["dimension"]
        if mp["finish"]: p["Finish Options"] = mp["finish"]
        if mp["lifetime"]: p["Lifetime"] = mp["lifetime"]
        if mp["led_chip"]: led["LED Chip"] = mp["led_chip"]
        ss["Electrical"] = e; ss["Optical"] = o; ss["Physical"] = p
        if led: ss["LED"] = led
        upd = {"structured_specs": ss}
        for k, v in [("LED Chip", mp["led_chip"]), ("Housing", mp["housing"]), ("Cover", mp["cover"]), ("Optics", mp["optics"])]:
            if v: upd[f"specs.{k}"] = v
        pn = extract_number(mp["power"])
        if pn: upd["power_numeric"] = pn
        cn = extract_number(mp["cri"])
        if cn: upd["cri_numeric"] = cn
        ba = extract_beam_angles(mp["beam_angle"])
        if ba: upd["beam_angle_numeric"] = ba[0]
        ccts = extract_cct_values(mp["cct"])
        merged_cct = sorted(set(ccts) | MIN_CCT)
        upd["cct_values"] = merged_cct
        if mp["ip_rating"]: upd["ip_rating_normalized"] = mp["ip_rating"].strip().upper()
        fi = normalize_finish(mp["finish"])
        if fi: upd["body_finish_normalized"] = fi[0]
        config_opts["color_temperature"] = sorted(set(config_opts.get("color_temperature", [])) | {f"{c}K" for c in merged_cct})
        if ba and not config_opts.get("beam_angle"):
            config_opts["beam_angle"] = [f"{int(b)}°" for b in ba[:5]]
        if fi: config_opts["body_finish"] = sorted(set(config_opts.get("body_finish", [])) | set(fi))
        config_opts["dimming"] = DIMMING_LIST
        config["options"] = config_opts; upd["configurator"] = config
        skus = doc.get("skus", [])
        for s in skus:
            if mp["power"] and not s.get("wattage"): s["wattage"] = mp["power"]
            if mp["lumen"] and not s.get("lumen_output"): s["lumen_output"] = mp["lumen"]
            if not s.get("color_temperature"): s["color_temperature"] = "3000K"
            if ba and not s.get("beam_angle"): s["beam_angle"] = f"{int(ba[0])}°"
            if fi and not s.get("body_finish"): s["body_finish"] = fi[0]
            if mp["ip_rating"] and not s.get("ip_rating"): s["ip_rating"] = mp["ip_rating"]
        upd["skus"] = skus
        await db.products.update_one({"_id": doc["_id"]}, {"$set": upd})
        enriched += 1
    print(f"Enriched {enriched} existing products")

    # --- STEP 4: Add missing ---
    added = 0
    for code in missing:
        mp = master[code]
        if await db.products.find_one({"base_code": code}): continue
        fu = mp["family"].upper()
        sib = await db.products.find_one({"family": {"$regex": f"^{re.escape(mp['family'])}$", "$options": "i"}},
            {"_id": 0, "collection_slug": 1, "category": 1, "category_slug": 1, "application_slugs": 1, "mounting_types": 1})
        cl = [c.strip() for c in mp["cct"].split(",")] if mp["cct"] else ["3000K","4000K","5000K"]
        bl = [b.strip() for b in mp["beam_angle"].replace("/", ",").split(",")] if mp["beam_angle"] else []
        fi = normalize_finish(mp["finish"]) or ["Stainless Steel"]
        pn = extract_number(mp["power"]); cn = extract_number(mp["cri"])
        ba = extract_beam_angles(mp["beam_angle"]); ccts = extract_cct_values(mp["cct"])
        merged_cct = sorted(set(ccts) | MIN_CCT)
        np_doc = {
            "product_id": str(uuid.uuid4()), "base_code": code,
            "name": f"{fu} {code} - INGROUND LIGHT", "family": fu,
            "category": sib.get("category", "INGROUND LIGHT") if sib else "INGROUND LIGHT",
            "category_slug": sib.get("category_slug", "inground-light") if sib else "inground-light",
            "collection_slug": sib.get("collection_slug", "lumi-outdoor") if sib else "lumi-outdoor",
            "primary_image": f"/product-images/{code}.jpg", "images": [f"/product-images/{code}.jpg"],
            "description": f"{fu} {mp['power'] or ''} inground light with {mp['led_chip'] or 'LED'} chip, {mp['ip_rating'] or 'IP67'}".strip(),
            "skus": [{"sku_code": code, "color_temperature": cl[0], "beam_angle": bl[0] if bl else None,
                      "body_finish": fi[0], "cri": f"CRI {mp['cri']}" if mp["cri"] else None,
                      "ip_rating": mp["ip_rating"] or "IP67", "dimension": mp["dimension"],
                      "wattage": mp["power"], "lumen_output": mp["lumen"], "price": None}],
            "sku_count": 1,
            "configurator": {"options": {k: v for k, v in {
                "color_temperature": sorted({f"{c}K" for c in merged_cct}),
                "beam_angle": [f"{int(b)}°" for b in ba[:5]] if ba else [],
                "body_finish": fi, "dimming": DIMMING_LIST}.items() if v}},
            "structured_specs": {k: v for k, v in {
                "Electrical": {k2: v2 for k2, v2 in {"Input Voltage": mp["voltage"], "Wattage": mp["power"], "Dimming": DEFAULT_DIMMING}.items() if v2},
                "Optical": {k2: v2 for k2, v2 in {"CRI": f">{mp['cri']}" if mp["cri"] else None, "CCT Options": mp["cct"] or "3000K, 4000K, 5000K", "Beam Angle": mp["beam_angle"], "Lumen Output": mp["lumen"], "Optics": mp["optics"]}.items() if v2},
                "Physical": {k2: v2 for k2, v2 in {"Housing Material": mp["housing"], "Cover Material": mp["cover"], "IP Rating": mp["ip_rating"] or "IP67", "Dimensions": mp["dimension"], "Finish Options": mp["finish"], "Lifetime": mp["lifetime"]}.items() if v2},
                "LED": {"LED Chip": mp["led_chip"]} if mp["led_chip"] else {},
            }.items() if v},
            "specs": {k: v for k, v in {"LED Chip": mp["led_chip"], "Housing": mp["housing"], "Cover": mp["cover"], "Optics": mp["optics"]}.items() if v},
            "mounting_types": sib.get("mounting_types", ["inground"]) if sib else ["inground"],
            "application_slugs": sib.get("application_slugs", []) if sib else [],
            "is_parent": True, "public_visible": True,
            "power_numeric": pn, "cri_numeric": cn, "beam_angle_numeric": ba[0] if ba else 30.0,
            "cct_values": merged_cct,
            "ip_rating_normalized": (mp["ip_rating"] or "IP67").strip().upper(),
            "body_finish_normalized": fi[0] if fi else "Stainless Steel",
            "status": "published", "created_at": datetime.now(timezone.utc).isoformat(), "source": "master_excel_2025",
        }
        await db.products.insert_one(np_doc)
        added += 1
    print(f"Added {added} new products")

    # --- STEP 5: Extract images (prefer non-logo) ---
    images = ws._images
    img_extracted = 0; img_skipped_logo = 0
    # Group images by product code to pick best one
    code_images = {}  # base_code -> [(data, size, has_logo)]
    for img in images:
        try:
            anchor = img.anchor
            if not hasattr(anchor, '_from'): continue
            excel_row = anchor._from.row + 1
            base_code = row_to_code.get(excel_row) or row_to_code.get(excel_row-1) or row_to_code.get(excel_row+1)
            if not base_code: continue
            data = img._data()
            if not data or len(data) < 500: continue
            pil_img = Image.open(BytesIO(data))
            if pil_img.width < 50 or pil_img.height < 50: continue
            logo = has_logo_text(pil_img)
            if base_code not in code_images:
                code_images[base_code] = []
            code_images[base_code].append((data, len(data), logo, pil_img.width * pil_img.height))
        except: continue

    for base_code, imgs_list in code_images.items():
        # Prefer: no-logo first, then largest by pixel area
        no_logo = [i for i in imgs_list if not i[2]]
        with_logo = [i for i in imgs_list if i[2]]
        
        if no_logo:
            # Pick highest quality (largest pixel area) without logo
            best = max(no_logo, key=lambda x: x[3])
        elif with_logo:
            # All have logos, pick largest anyway
            best = max(with_logo, key=lambda x: x[3])
            img_skipped_logo += 1
        else:
            continue
        
        data = best[0]
        try:
            pil_img = Image.open(BytesIO(data))
            out_path = os.path.join(OUTPUT_DIR, f"{base_code}.jpg")
            
            # Check existing image quality
            if os.path.exists(out_path):
                existing_size = os.path.getsize(out_path)
                # Only replace if new is significantly better (>20% larger data)
                if existing_size > len(data) * 0.8 and not best[2]:
                    continue  # Existing is comparable or better
            
            if pil_img.mode in ('RGBA', 'P', 'LA'):
                bg = Image.new('RGB', pil_img.size, (255,255,255))
                if pil_img.mode == 'P': pil_img = pil_img.convert('RGBA')
                bg.paste(pil_img, mask=pil_img.split()[-1] if 'A' in pil_img.mode else None)
                pil_img = bg
            elif pil_img.mode != 'RGB': pil_img = pil_img.convert('RGB')
            pil_img.save(out_path, 'JPEG', quality=85, optimize=True)
            img_extracted += 1
            
            # Update DB
            prod = await db.products.find_one({"base_code": base_code}, {"_id": 1, "images": 1})
            if prod:
                img_path = f"/product-images/{base_code}.jpg"
                cur_imgs = prod.get("images", [])
                new_imgs = [img_path] + [i for i in cur_imgs if i != img_path]
                await db.products.update_one({"_id": prod["_id"]}, {"$set": {"primary_image": img_path, "images": new_imgs}})
        except: continue
    
    print(f"Extracted {img_extracted} images ({img_skipped_logo} had logos, used anyway as no alternative)")

    # --- STEP 6: Enrich child variants ---
    families_in_master = set(m["family"].upper() for m in master.values())
    child_query = {"family": {"$in": list(families_in_master)}, "parent_id": {"$exists": True}}
    child_count = await db.products.count_documents(child_query)
    print(f"\nEnriching {child_count} child variants...")
    cursor = db.products.find(child_query)
    child_updated = 0
    async for doc in cursor:
        update = {}; ss = doc.get("structured_specs") or {}
        elec = ss.get("Electrical", {}); opt = ss.get("Optical", {}); phys = ss.get("Physical", {})
        skus = doc.get("skus", []); changed = False
        existing_cct = set(doc.get("cct_values") or [])
        merged = existing_cct | MIN_CCT
        if merged != existing_cct:
            update["cct_values"] = sorted(merged); opt["CCT Options"] = ", ".join(f"{c}K" for c in sorted(merged)); changed = True
        for s in skus:
            if not s.get("color_temperature"): s["color_temperature"] = "3000K"; changed = True
        if not doc.get("beam_angle_numeric"):
            update["beam_angle_numeric"] = 30.0; opt["Beam Angle"] = "30°"; changed = True
            for s in skus:
                if not s.get("beam_angle"): s["beam_angle"] = "30°"
        if not doc.get("ip_rating_normalized"):
            update["ip_rating_normalized"] = "IP67"; phys["IP Rating"] = "IP67"; changed = True
            for s in skus:
                if not s.get("ip_rating"): s["ip_rating"] = "IP67"
        if not elec.get("Dimming"):
            elec["Dimming"] = DEFAULT_DIMMING; changed = True
        if changed:
            ss["Electrical"] = elec; ss["Optical"] = opt; ss["Physical"] = phys
            update["structured_specs"] = ss; update["skus"] = skus
            await db.products.update_one({"_id": doc["_id"]}, {"$set": update})
            child_updated += 1
    print(f"Child variants updated: {child_updated}")
    print(f"\nTOTAL: {enriched} enriched + {added} added + {img_extracted} images + {child_updated} children")

asyncio.run(main())
