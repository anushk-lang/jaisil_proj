"""
Analyze + Enrich + Fix ceiling SURFACE light products from master Excel.
Same logic as ceiling recessed: parse master, compare DB, enrich existing, add missing, fix indexer fields, rebuild index.
"""
import asyncio
import re
import uuid
import openpyxl
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

def clean(v):
    if v is None:
        return None
    s = str(v).strip().replace("\n", ", ")
    return s if s and s.lower() != "none" else None

def extract_number(s):
    if not s:
        return None
    m = re.search(r'[\d.]+', str(s))
    return float(m.group()) if m else None

def extract_beam_angles(s):
    if not s:
        return []
    return [float(x) for x in re.findall(r'[\d.]+', str(s))]

def extract_cct_values(s):
    if not s:
        return []
    return [int(x) for x in re.findall(r'(\d{4,5})K?', str(s))]

def normalize_finish(s):
    if not s:
        return []
    parts = re.split(r'[/,]+', str(s))
    return [p.strip().title() for p in parts if p.strip()]

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    wb = openpyxl.load_workbook("master_surface.xlsx", data_only=True)
    ws = wb["Surface Mounted"]

    # --- STEP 1: Parse master ---
    master = {}
    current_family = None
    for row_num in range(2, ws.max_row + 1):
        art = ws.cell(row_num, 1).value
        family = ws.cell(row_num, 2).value
        if family:
            current_family = str(family).strip()
        if not art:
            continue
        art = str(art).strip()
        if not art.startswith("L"):
            continue

        master[art] = {
            "sku": art,
            "family": current_family,
            "led_chip": clean(ws.cell(row_num, 3).value),
            "power": clean(ws.cell(row_num, 4).value),
            "voltage": clean(ws.cell(row_num, 5).value),
            "cct": clean(ws.cell(row_num, 6).value),
            "lumen": clean(ws.cell(row_num, 7).value),
            "beam_angle": clean(ws.cell(row_num, 8).value),
            "cri": clean(ws.cell(row_num, 9).value),
            "ip_rating": clean(ws.cell(row_num, 10).value),
            "finish": clean(ws.cell(row_num, 11).value),
            "dimension": clean(ws.cell(row_num, 12).value),
            "optics": clean(ws.cell(row_num, 13).value),
            "cover": clean(ws.cell(row_num, 14).value),
            "housing": clean(ws.cell(row_num, 15).value),
            "reflector": clean(ws.cell(row_num, 16).value),
        }

    print(f"Parsed {len(master)} products from master file across {len(set(m['family'] for m in master.values()))} families")

    # --- STEP 2: Compare with DB ---
    missing_codes = []
    found_codes = []
    for art in master:
        exists = await db.products.find_one({"base_code": art}, {"_id": 1})
        if exists:
            found_codes.append(art)
        else:
            missing_codes.append(art)
    print(f"Found in DB: {len(found_codes)}, Missing: {len(missing_codes)}")
    if missing_codes:
        by_fam = {}
        for c in missing_codes:
            f = master[c]["family"]
            by_fam.setdefault(f, []).append(c)
        for f in sorted(by_fam):
            print(f"  MISSING {f}: {by_fam[f]}")

    # --- STEP 3: Enrich existing products ---
    enriched = 0
    for art in found_codes:
        mp = master[art]
        db_prod = await db.products.find_one({"base_code": art}, {"_id": 1, "structured_specs": 1, "specs": 1, "skus": 1})
        if not db_prod:
            continue

        structured = db_prod.get("structured_specs") or {}

        elec = structured.get("Electrical", {})
        if mp["voltage"]:
            elec["Input Voltage"] = mp["voltage"]
        if mp["power"]:
            elec["Wattage"] = mp["power"]
        if elec:
            structured["Electrical"] = elec

        opt = structured.get("Optical", {})
        if mp["cri"]:
            opt["CRI"] = f">{mp['cri']}" if str(mp["cri"]).isdigit() else mp["cri"]
        if mp["cct"]:
            opt["CCT Options"] = mp["cct"]
        if mp["beam_angle"]:
            opt["Beam Angle"] = mp["beam_angle"]
        if mp["lumen"]:
            opt["Lumen Output"] = mp["lumen"]
        if mp["optics"]:
            opt["Optics"] = mp["optics"]
        if opt:
            structured["Optical"] = opt

        phys = structured.get("Physical", {})
        if mp["housing"]:
            phys["Housing Material"] = mp["housing"]
        if mp["cover"]:
            phys["Cover Material"] = mp["cover"]
        if mp["reflector"]:
            phys["Reflector Finish"] = mp["reflector"]
        if mp["ip_rating"]:
            phys["IP Rating"] = mp["ip_rating"]
        if mp["dimension"]:
            phys["Dimensions"] = mp["dimension"]
        if mp["finish"]:
            phys["Finish Options"] = mp["finish"]
        if phys:
            structured["Physical"] = phys

        led_info = structured.get("LED", {})
        if mp["led_chip"]:
            led_info["LED Chip"] = mp["led_chip"]
        if led_info:
            structured["LED"] = led_info

        specs_update = {}
        for key, val in [("LED Chip", mp["led_chip"]), ("Housing", mp["housing"]),
                         ("Cover", mp["cover"]), ("Optics", mp["optics"]),
                         ("Reflector", mp["reflector"])]:
            if val:
                specs_update[key] = val

        # Fix indexer fields
        indexer_update = {}
        power_num = extract_number(mp["power"])
        if power_num:
            indexer_update["power_numeric"] = power_num
        cri_num = extract_number(mp["cri"])
        if cri_num:
            indexer_update["cri_numeric"] = cri_num
        beams = extract_beam_angles(mp["beam_angle"])
        if beams:
            indexer_update["beam_angle_numeric"] = beams[0]
        ccts = extract_cct_values(mp["cct"])
        if ccts:
            indexer_update["cct_values"] = ccts
        if mp["ip_rating"]:
            indexer_update["ip_rating_normalized"] = mp["ip_rating"].strip().upper()
        finishes = normalize_finish(mp["finish"])
        if finishes:
            indexer_update["body_finish_normalized"] = finishes[0]

        # Update SKUs wattage/lumen
        skus = db_prod.get("skus", [])
        skus_changed = False
        for sku in skus:
            if mp["power"] and not sku.get("wattage"):
                sku["wattage"] = mp["power"]
                skus_changed = True
            if mp["lumen"] and not sku.get("lumen_output"):
                sku["lumen_output"] = mp["lumen"]
                skus_changed = True

        update_doc = {"structured_specs": structured, **indexer_update}
        for k, v in specs_update.items():
            update_doc[f"specs.{k}"] = v
        if skus_changed:
            update_doc["skus"] = skus

        await db.products.update_one({"_id": db_prod["_id"]}, {"$set": update_doc})
        enriched += 1

    print(f"Enriched {enriched} existing products")

    # --- STEP 4: Add missing products ---
    added = 0
    for code in missing_codes:
        mp = master[code]
        exists = await db.products.find_one({"base_code": code})
        if exists:
            continue

        family_upper = mp["family"].upper()
        sibling = await db.products.find_one(
            {"family": {"$regex": f"^{re.escape(mp['family'])}$", "$options": "i"}},
            {"_id": 0, "collection_slug": 1, "category": 1, "category_slug": 1,
             "primary_image": 1, "application_slugs": 1, "mounting_types": 1}
        )

        cct_list = [c.strip() for c in mp["cct"].split(",")] if mp["cct"] else []
        beam_list = [b.strip() for b in mp["beam_angle"].replace("/", ",").split(",")] if mp["beam_angle"] else []
        finish_list = [f.strip() for f in mp["finish"].replace("/", ",").split(",")] if mp["finish"] else []

        power_num = extract_number(mp["power"])
        cri_num = extract_number(mp["cri"])
        beams = extract_beam_angles(mp["beam_angle"])
        ccts = extract_cct_values(mp["cct"])
        finishes = normalize_finish(mp["finish"])

        new_product = {
            "product_id": str(uuid.uuid4()),
            "base_code": code,
            "name": f"{family_upper} {code} - CEILING SURFACE LIGHT",
            "family": family_upper,
            "category": sibling.get("category", "CEILING SURFACE LIGHT") if sibling else "CEILING SURFACE LIGHT",
            "category_slug": sibling.get("category_slug", "ceiling-surface-light") if sibling else "ceiling-surface-light",
            "collection_slug": sibling.get("collection_slug", "lumi-indoor") if sibling else "lumi-indoor",
            "primary_image": f"/product-images/{code}.jpg",
            "images": [f"/product-images/{code}.jpg"],
            "description": f"{family_upper} {mp['power'] or ''} ceiling surface mounted light with {mp['led_chip'] or 'LED'} chip".strip(),
            "skus": [{
                "sku_code": code,
                "color_temperature": cct_list[0] if cct_list else None,
                "beam_angle": beam_list[0] if beam_list else None,
                "body_finish": finish_list[0] if finish_list else None,
                "cri": f"CRI {mp['cri']}" if mp["cri"] else None,
                "ip_rating": mp["ip_rating"],
                "dimension": mp["dimension"],
                "wattage": mp["power"],
                "lumen_output": mp["lumen"],
                "price": None,
            }],
            "sku_count": 1,
            "configurator": {
                "options": {k: v for k, v in {
                    "color_temperature": cct_list,
                    "beam_angle": beam_list,
                    "body_finish": [f.strip() for f in finish_list if f.strip()],
                }.items() if v}
            },
            "base_specifications": {
                "category": "CEILING SURFACE LIGHT",
                "series": family_upper,
                "ip_rating": mp["ip_rating"] or "IP20",
            },
            "structured_specs": {k: v for k, v in {
                "Electrical": {k2: v2 for k2, v2 in {"Input Voltage": mp["voltage"], "Wattage": mp["power"]}.items() if v2},
                "Optical": {k2: v2 for k2, v2 in {"CRI": f">{mp['cri']}" if mp["cri"] and str(mp["cri"]).isdigit() else mp.get("cri"), "CCT Options": mp["cct"], "Beam Angle": mp["beam_angle"], "Lumen Output": mp["lumen"], "Optics": mp["optics"]}.items() if v2},
                "Physical": {k2: v2 for k2, v2 in {"Housing Material": mp["housing"], "Cover Material": mp["cover"], "Reflector Finish": mp["reflector"], "IP Rating": mp["ip_rating"], "Dimensions": mp["dimension"], "Finish Options": mp["finish"]}.items() if v2},
                "LED": {"LED Chip": mp["led_chip"]} if mp["led_chip"] else {},
            }.items() if v},
            "specs": {k: v for k, v in {"LED Chip": mp["led_chip"], "Housing": mp["housing"], "Cover": mp["cover"], "Optics": mp["optics"], "Reflector": mp["reflector"]}.items() if v},
            "mounting_types": sibling.get("mounting_types", ["surface-mounted"]) if sibling else ["surface-mounted"],
            "application_slugs": sibling.get("application_slugs", []) if sibling else [],
            "is_parent": True,
            "public_visible": True,
            "power_numeric": power_num,
            "cri_numeric": cri_num,
            "beam_angle_numeric": beams[0] if beams else None,
            "cct_values": ccts,
            "ip_rating_normalized": mp["ip_rating"].strip().upper() if mp["ip_rating"] else None,
            "body_finish_normalized": finishes[0] if finishes else None,
            "status": "published",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "master_excel_2025",
        }

        await db.products.insert_one(new_product)
        added += 1
        print(f"  ADDED: {code} ({family_upper})")

    print(f"\nAdded {added} new products")
    print(f"TOTAL: {enriched} enriched + {added} added = {enriched + added} processed")

asyncio.run(main())
