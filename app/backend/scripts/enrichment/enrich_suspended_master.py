"""
Enrich ceiling SUSPENDED light products from master Excel.
Same logic: parse, compare DB, enrich existing, add missing, fix indexer fields.
"""
import asyncio, re, uuid, openpyxl
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

def clean(v):
    if v is None: return None
    s = str(v).strip().replace("\n", ", ")
    return s if s and s.lower() != "none" else None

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

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]
    wb = openpyxl.load_workbook("master_suspended.xlsx", data_only=True)
    ws = wb["Sheet1"]

    master = {}
    cur_fam = None
    for r in range(2, ws.max_row + 1):
        art = ws.cell(r,1).value; fam = ws.cell(r,2).value
        if fam: cur_fam = str(fam).strip()
        if not art: continue
        art = str(art).strip()
        if not art.startswith("L"): continue
        master[art] = {
            "sku": art, "family": cur_fam,
            "led_chip": clean(ws.cell(r,3).value), "power": clean(ws.cell(r,4).value),
            "voltage": clean(ws.cell(r,5).value), "cct": clean(ws.cell(r,6).value),
            "lumen": clean(ws.cell(r,7).value), "beam_angle": clean(ws.cell(r,8).value),
            "cri": clean(ws.cell(r,9).value), "ip_rating": clean(ws.cell(r,10).value),
            "finish": clean(ws.cell(r,11).value), "dimension": clean(ws.cell(r,12).value),
            "optics": clean(ws.cell(r,13).value), "cover": clean(ws.cell(r,14).value),
            "housing": clean(ws.cell(r,15).value), "reflector": clean(ws.cell(r,16).value),
        }
    print(f"Parsed {len(master)} products across {len(set(m['family'] for m in master.values()))} families")

    missing, found, enriched, added = [], [], 0, 0
    for art in master:
        if await db.products.find_one({"base_code": art}, {"_id": 1}):
            found.append(art)
        else:
            missing.append(art)
    print(f"Found: {len(found)}, Missing: {len(missing)}")
    if missing:
        by_f = {}
        for c in missing:
            by_f.setdefault(master[c]["family"], []).append(c)
        for f in sorted(by_f): print(f"  MISSING {f}: {by_f[f]}")

    # Enrich existing
    for art in found:
        mp = master[art]
        doc = await db.products.find_one({"base_code": art}, {"_id": 1, "structured_specs": 1, "skus": 1})
        if not doc: continue
        ss = doc.get("structured_specs") or {}
        e = ss.get("Electrical", {})
        if mp["voltage"]: e["Input Voltage"] = mp["voltage"]
        if mp["power"]: e["Wattage"] = mp["power"]
        if e: ss["Electrical"] = e
        o = ss.get("Optical", {})
        if mp["cri"]: o["CRI"] = f">{mp['cri']}" if str(mp["cri"]).isdigit() else mp["cri"]
        if mp["cct"]: o["CCT Options"] = mp["cct"]
        if mp["beam_angle"]: o["Beam Angle"] = mp["beam_angle"]
        if mp["lumen"]: o["Lumen Output"] = mp["lumen"]
        if mp["optics"]: o["Optics"] = mp["optics"]
        if o: ss["Optical"] = o
        p = ss.get("Physical", {})
        if mp["housing"]: p["Housing Material"] = mp["housing"]
        if mp["cover"]: p["Cover Material"] = mp["cover"]
        if mp["reflector"]: p["Reflector Finish"] = mp["reflector"]
        if mp["ip_rating"]: p["IP Rating"] = mp["ip_rating"]
        if mp["dimension"]: p["Dimensions"] = mp["dimension"]
        if mp["finish"]: p["Finish Options"] = mp["finish"]
        if p: ss["Physical"] = p
        led = ss.get("LED", {})
        if mp["led_chip"]: led["LED Chip"] = mp["led_chip"]
        if led: ss["LED"] = led

        upd = {"structured_specs": ss}
        for k, v in [("LED Chip", mp["led_chip"]), ("Housing", mp["housing"]), ("Cover", mp["cover"]), ("Optics", mp["optics"]), ("Reflector", mp["reflector"])]:
            if v: upd[f"specs.{k}"] = v
        pn = extract_number(mp["power"])
        if pn: upd["power_numeric"] = pn
        cn = extract_number(mp["cri"])
        if cn: upd["cri_numeric"] = cn
        ba = extract_beam_angles(mp["beam_angle"])
        if ba: upd["beam_angle_numeric"] = ba[0]
        cc = extract_cct_values(mp["cct"])
        if cc: upd["cct_values"] = cc
        if mp["ip_rating"]: upd["ip_rating_normalized"] = mp["ip_rating"].strip().upper()
        fi = normalize_finish(mp["finish"])
        if fi: upd["body_finish_normalized"] = fi[0]
        skus = doc.get("skus", [])
        sc = False
        for s in skus:
            if mp["power"] and not s.get("wattage"): s["wattage"] = mp["power"]; sc = True
            if mp["lumen"] and not s.get("lumen_output"): s["lumen_output"] = mp["lumen"]; sc = True
        if sc: upd["skus"] = skus
        await db.products.update_one({"_id": doc["_id"]}, {"$set": upd})
        enriched += 1

    # Add missing
    for code in missing:
        mp = master[code]
        if await db.products.find_one({"base_code": code}): continue
        fu = mp["family"].upper()
        sib = await db.products.find_one({"family": {"$regex": f"^{re.escape(mp['family'])}$", "$options": "i"}},
            {"_id": 0, "collection_slug": 1, "category": 1, "category_slug": 1, "application_slugs": 1, "mounting_types": 1})
        cl = [c.strip() for c in mp["cct"].split(",")] if mp["cct"] else []
        bl = [b.strip() for b in mp["beam_angle"].replace("/", ",").split(",")] if mp["beam_angle"] else []
        fl = [f.strip() for f in mp["finish"].replace("/", ",").split(",")] if mp["finish"] else []
        pn = extract_number(mp["power"]); cn = extract_number(mp["cri"])
        ba = extract_beam_angles(mp["beam_angle"]); cc = extract_cct_values(mp["cct"])
        fi = normalize_finish(mp["finish"])
        np = {
            "product_id": str(uuid.uuid4()), "base_code": code,
            "name": f"{fu} {code} - CEILING SUSPENDED LIGHT", "family": fu,
            "category": sib.get("category", "CEILING SUSPENDED LIGHT") if sib else "CEILING SUSPENDED LIGHT",
            "category_slug": sib.get("category_slug", "ceiling-suspended-light") if sib else "ceiling-suspended-light",
            "collection_slug": sib.get("collection_slug", "lumi-indoor") if sib else "lumi-indoor",
            "primary_image": f"/product-images/{code}.jpg", "images": [f"/product-images/{code}.jpg"],
            "description": f"{fu} {mp['power'] or ''} ceiling suspended light with {mp['led_chip'] or 'LED'} chip".strip(),
            "skus": [{"sku_code": code, "color_temperature": cl[0] if cl else None, "beam_angle": bl[0] if bl else None,
                      "body_finish": fl[0] if fl else None, "cri": f"CRI {mp['cri']}" if mp["cri"] else None,
                      "ip_rating": mp["ip_rating"], "dimension": mp["dimension"], "wattage": mp["power"], "lumen_output": mp["lumen"], "price": None}],
            "sku_count": 1,
            "configurator": {"options": {k: v for k, v in {"color_temperature": cl, "beam_angle": bl, "body_finish": [x for x in fl if x]}.items() if v}},
            "base_specifications": {"category": "CEILING SUSPENDED LIGHT", "series": fu, "ip_rating": mp["ip_rating"] or "IP20"},
            "structured_specs": {k: v for k, v in {
                "Electrical": {k2: v2 for k2, v2 in {"Input Voltage": mp["voltage"], "Wattage": mp["power"]}.items() if v2},
                "Optical": {k2: v2 for k2, v2 in {"CRI": f">{mp['cri']}" if mp["cri"] and str(mp["cri"]).isdigit() else mp.get("cri"), "CCT Options": mp["cct"], "Beam Angle": mp["beam_angle"], "Lumen Output": mp["lumen"], "Optics": mp["optics"]}.items() if v2},
                "Physical": {k2: v2 for k2, v2 in {"Housing Material": mp["housing"], "Cover Material": mp["cover"], "Reflector Finish": mp["reflector"], "IP Rating": mp["ip_rating"], "Dimensions": mp["dimension"], "Finish Options": mp["finish"]}.items() if v2},
                "LED": {"LED Chip": mp["led_chip"]} if mp["led_chip"] else {},
            }.items() if v},
            "specs": {k: v for k, v in {"LED Chip": mp["led_chip"], "Housing": mp["housing"], "Cover": mp["cover"], "Optics": mp["optics"], "Reflector": mp["reflector"]}.items() if v},
            "mounting_types": sib.get("mounting_types", ["suspended"]) if sib else ["suspended"],
            "application_slugs": sib.get("application_slugs", []) if sib else [],
            "is_parent": True, "public_visible": True,
            "power_numeric": pn, "cri_numeric": cn, "beam_angle_numeric": ba[0] if ba else None,
            "cct_values": cc, "ip_rating_normalized": mp["ip_rating"].strip().upper() if mp["ip_rating"] else None,
            "body_finish_normalized": fi[0] if fi else None,
            "status": "published", "created_at": datetime.now(timezone.utc).isoformat(), "source": "master_excel_2025",
        }
        await db.products.insert_one(np)
        added += 1
        print(f"  ADDED: {code} ({fu})")

    print(f"\nEnriched {enriched}, Added {added} = {enriched+added} total processed")

asyncio.run(main())
