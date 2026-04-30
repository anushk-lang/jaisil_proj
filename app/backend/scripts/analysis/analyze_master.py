import asyncio
import openpyxl
from motor.motor_asyncio import AsyncIOMotorClient
import json

async def analyze():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]
    
    wb = openpyxl.load_workbook("master_ceiling.xlsx", data_only=True)
    ws = wb["Sheet1"]
    
    # Parse master file - collect all products
    master_products = []
    current_family = None
    for row_num in range(2, ws.max_row + 1):
        art = ws.cell(row_num, 1).value  # A - ART NUMBER
        family = ws.cell(row_num, 2).value  # B - FAMILY
        led = ws.cell(row_num, 3).value  # C - LED
        power = ws.cell(row_num, 4).value  # D - POWER
        voltage = ws.cell(row_num, 5).value  # E - VOLTAGE
        cct = ws.cell(row_num, 6).value  # F - CCT
        lumen = ws.cell(row_num, 7).value  # G - LUMEN
        beam = ws.cell(row_num, 8).value  # H - BEAM ANGLE
        cri = ws.cell(row_num, 9).value  # I - CRI
        ip = ws.cell(row_num, 10).value  # J - IP RATING
        finish = ws.cell(row_num, 11).value  # K - FINISH
        dimension = ws.cell(row_num, 12).value  # L - DIMENSION
        cutout = ws.cell(row_num, 13).value  # M - Cut Out
        optics = ws.cell(row_num, 14).value  # N - OPTICS
        cover = ws.cell(row_num, 15).value  # O - COVER
        housing = ws.cell(row_num, 16).value  # P - HOUSING
        reflector = ws.cell(row_num, 17).value  # Q - REFLECTOR FINISH
        remark = ws.cell(row_num, 20).value  # T - Remark
        
        if family:
            current_family = str(family).strip()
        
        if not art:
            continue
        art = str(art).strip()
        if not art.startswith("L"):
            continue
        
        master_products.append({
            "sku": art,
            "family": current_family,
            "led_chip": str(led).strip() if led else None,
            "power": str(power).strip() if power else None,
            "voltage": str(voltage).strip() if voltage else None,
            "cct": str(cct).strip().replace("\n", ", ") if cct else None,
            "lumen": str(lumen).strip() if lumen else None,
            "beam_angle": str(beam).strip() if beam else None,
            "cri": str(cri).strip() if cri else None,
            "ip_rating": str(ip).strip() if ip else None,
            "finish": str(finish).strip().replace("\n", ", ") if finish else None,
            "dimension": str(dimension).strip() if dimension else None,
            "cutout": str(cutout).strip() if cutout else None,
            "optics": str(optics).strip() if optics else None,
            "cover": str(cover).strip() if cover else None,
            "housing": str(housing).strip() if housing else None,
            "reflector": str(reflector).strip() if reflector else None,
            "remark": str(remark).strip() if remark else None,
        })
    
    print(f"Master file: {len(master_products)} products across {len(set(p['family'] for p in master_products))} families")
    
    # Check each master product against DB
    missing_skus = []
    found_skus = []
    needs_enrichment = []
    
    for mp in master_products:
        # Try exact SKU match first
        db_prod = await db.products.find_one({"sku": mp["sku"]}, {"_id": 0})
        if not db_prod:
            # Try case-insensitive
            db_prod = await db.products.find_one(
                {"sku": {"$regex": f"^{mp['sku']}$", "$options": "i"}},
                {"_id": 0}
            )
        if not db_prod:
            # Try with LBP prefix
            db_prod = await db.products.find_one(
                {"sku": {"$regex": f"^LBP.*{mp['sku']}", "$options": "i"}},
                {"_id": 0}
            )
        if not db_prod:
            # Try name/order_code contains
            db_prod = await db.products.find_one(
                {"$or": [
                    {"order_code": mp["sku"]},
                    {"name": {"$regex": mp["sku"], "$options": "i"}}
                ]},
                {"_id": 0}
            )
        
        if db_prod:
            found_skus.append(mp["sku"])
            # Check what's missing in specs
            specs = db_prod.get("specs", {}) or {}
            structured = db_prod.get("structured_specs", {}) or {}
            all_specs = {**specs, **structured}
            
            missing_fields = []
            if mp["led_chip"] and not any("led" in k.lower() or "chip" in k.lower() for k in all_specs):
                missing_fields.append("led_chip")
            if mp["lumen"] and not any("lumen" in k.lower() or "lm" in k.lower() for k in all_specs):
                missing_fields.append("lumen")
            if mp["beam_angle"] and not any("beam" in k.lower() or "angle" in k.lower() for k in all_specs):
                missing_fields.append("beam_angle")
            if mp["cutout"] and not any("cut" in k.lower() for k in all_specs):
                missing_fields.append("cutout")
            if mp["housing"] and not any("housing" in k.lower() or "body" in k.lower() or "material" in k.lower() for k in all_specs):
                missing_fields.append("housing")
            if mp["optics"] and not any("optic" in k.lower() for k in all_specs):
                missing_fields.append("optics")
            if mp["cover"] and not any("cover" in k.lower() or "diffuser" in k.lower() for k in all_specs):
                missing_fields.append("cover")
            
            if missing_fields:
                needs_enrichment.append({"sku": mp["sku"], "family": mp["family"], "missing": missing_fields})
        else:
            missing_skus.append(mp)
    
    print(f"\n=== RESULTS ===")
    print(f"Found in DB: {len(found_skus)}")
    print(f"MISSING from DB: {len(missing_skus)}")
    print(f"Need enrichment: {len(needs_enrichment)}")
    
    # Show missing by family
    if missing_skus:
        print(f"\n=== MISSING PRODUCTS ({len(missing_skus)}) ===")
        by_family = {}
        for m in missing_skus:
            fam = m["family"]
            if fam not in by_family:
                by_family[fam] = []
            by_family[fam].append(m["sku"])
        for fam in sorted(by_family.keys()):
            print(f"  {fam}: {by_family[fam]}")
    
    # Show enrichment needs summary
    if needs_enrichment:
        print(f"\n=== ENRICHMENT NEEDED (sample) ===")
        field_counts = {}
        for ne in needs_enrichment:
            for f in ne["missing"]:
                field_counts[f] = field_counts.get(f, 0) + 1
        for field, count in sorted(field_counts.items(), key=lambda x: -x[1]):
            print(f"  {field}: {count} products missing this")
    
    # Save full report to file
    report = {
        "total_master": len(master_products),
        "found_in_db": len(found_skus),
        "missing_from_db": len(missing_skus),
        "needs_enrichment": len(needs_enrichment),
        "missing_products": missing_skus,
        "enrichment_summary": {f: c for f, c in sorted(field_counts.items(), key=lambda x: -x[1])} if needs_enrichment else {},
    }
    with open("master_analysis_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print(f"\nFull report saved to master_analysis_report.json")

asyncio.run(analyze())
