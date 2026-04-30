"""
Enrich ceiling recessed light products from master Excel file.
- Updates structured_specs for all 278 matched products
- Adds 5 missing products (Miseno L01043/L01044, Palermo L01100/L01102/L01105)
"""
import asyncio
import openpyxl
import uuid
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    wb = openpyxl.load_workbook("master_ceiling.xlsx", data_only=True)
    ws = wb["Sheet1"]

    # Parse all products from master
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

        def clean(v):
            if v is None:
                return None
            s = str(v).strip().replace("\n", ", ")
            return s if s and s.lower() != "none" else None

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
            "cutout": clean(ws.cell(row_num, 13).value),
            "optics": clean(ws.cell(row_num, 14).value),
            "cover": clean(ws.cell(row_num, 15).value),
            "housing": clean(ws.cell(row_num, 16).value),
            "reflector": clean(ws.cell(row_num, 17).value),
            "remark": clean(ws.cell(row_num, 20).value),
        }

    print(f"Parsed {len(master)} products from master file")

    # --- STEP 1: Enrich existing products ---
    enriched = 0
    for art, mp in master.items():
        db_prod = await db.products.find_one({"base_code": art}, {"_id": 1, "structured_specs": 1, "specs": 1})
        if not db_prod:
            continue

        # Build structured_specs update
        structured = db_prod.get("structured_specs") or {}

        # Electrical
        elec = structured.get("Electrical", {})
        if mp["voltage"]:
            elec["Input Voltage"] = mp["voltage"]
        if mp["power"]:
            elec["Wattage"] = mp["power"]
        if elec:
            structured["Electrical"] = elec

        # Optical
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

        # Physical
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
        if mp["cutout"]:
            phys["Cut-out Size"] = mp["cutout"]
        if mp["finish"]:
            phys["Finish Options"] = mp["finish"]
        if phys:
            structured["Physical"] = phys

        # LED
        led_info = structured.get("LED", {})
        if mp["led_chip"]:
            led_info["LED Chip"] = mp["led_chip"]
        if led_info:
            structured["LED"] = led_info

        # Build flat specs update
        specs_update = {}
        if mp["led_chip"]:
            specs_update["LED Chip"] = mp["led_chip"]
        if mp["housing"]:
            specs_update["Housing"] = mp["housing"]
        if mp["cover"]:
            specs_update["Cover"] = mp["cover"]
        if mp["optics"]:
            specs_update["Optics"] = mp["optics"]
        if mp["cutout"]:
            specs_update["Cut-out Size"] = mp["cutout"]
        if mp["reflector"]:
            specs_update["Reflector"] = mp["reflector"]

        update_doc = {"$set": {"structured_specs": structured}}
        if specs_update:
            for k, v in specs_update.items():
                update_doc["$set"][f"specs.{k}"] = v

        await db.products.update_one({"_id": db_prod["_id"]}, update_doc)
        enriched += 1

    print(f"Enriched {enriched} existing products")

    # --- STEP 2: Add missing products ---
    missing_codes = ["L01043", "L01044", "L01100", "L01102", "L01105"]
    added = 0
    for code in missing_codes:
        if code not in master:
            print(f"  SKIP {code} - not in master")
            continue
        mp = master[code]

        # Check not already added
        exists = await db.products.find_one({"base_code": code})
        if exists:
            print(f"  SKIP {code} - already exists")
            continue

        # Find a sibling product for reference (same family)
        sibling = await db.products.find_one(
            {"family": {"$regex": f"^{mp['family']}$", "$options": "i"}},
            {"_id": 0, "collection_slug": 1, "category": 1, "category_slug": 1,
             "primary_image": 1, "images": 1, "application_slugs": 1, "mounting_types": 1}
        )

        family_upper = mp["family"].upper()
        cct_list = [c.strip() for c in mp["cct"].split(",")] if mp["cct"] else []
        beam_list = [b.strip() for b in mp["beam_angle"].replace("/", ",").split(",")] if mp["beam_angle"] else []
        finish_list = [f.strip() for f in mp["finish"].replace("/", ",").split(",")] if mp["finish"] else []

        new_product = {
            "product_id": str(uuid.uuid4()),
            "base_code": code,
            "name": f"{family_upper} {code} - CEILING RECESSED LIGHT",
            "family": family_upper,
            "category": sibling.get("category", "CEILING RECESSED LIGHT") if sibling else "CEILING RECESSED LIGHT",
            "category_slug": sibling.get("category_slug", "ceiling-recessed-light") if sibling else "ceiling-recessed-light",
            "collection_slug": sibling.get("collection_slug", "lumi-indoor") if sibling else "lumi-indoor",
            "primary_image": f"/product-images/{code}.jpg",
            "images": [f"/product-images/{code}.jpg"],
            "description": f"{family_upper} {mp['power'] or ''} ceiling recessed downlight with {mp['led_chip'] or 'LED'} chip".strip(),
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
                "options": {
                    k: v for k, v in {
                        "color_temperature": cct_list,
                        "beam_angle": beam_list,
                        "body_finish": [f.strip() for f in finish_list if f.strip()],
                    }.items() if v
                }
            },
            "base_specifications": {
                "category": "CEILING RECESSED LIGHT",
                "series": family_upper,
                "ip_rating": mp["ip_rating"] or "IP20",
            },
            "structured_specs": {
                "Electrical": {
                    k: v for k, v in {
                        "Input Voltage": mp["voltage"],
                        "Wattage": mp["power"],
                    }.items() if v
                },
                "Optical": {
                    k: v for k, v in {
                        "CRI": f">{mp['cri']}" if mp["cri"] and str(mp["cri"]).isdigit() else mp.get("cri"),
                        "CCT Options": mp["cct"],
                        "Beam Angle": mp["beam_angle"],
                        "Lumen Output": mp["lumen"],
                        "Optics": mp["optics"],
                    }.items() if v
                },
                "Physical": {
                    k: v for k, v in {
                        "Housing Material": mp["housing"],
                        "Cover Material": mp["cover"],
                        "Reflector Finish": mp["reflector"],
                        "IP Rating": mp["ip_rating"],
                        "Dimensions": mp["dimension"],
                        "Cut-out Size": mp["cutout"],
                        "Finish Options": mp["finish"],
                    }.items() if v
                },
                "LED": {"LED Chip": mp["led_chip"]} if mp["led_chip"] else {},
            },
            "specs": {
                k: v for k, v in {
                    "LED Chip": mp["led_chip"],
                    "Housing": mp["housing"],
                    "Cover": mp["cover"],
                    "Optics": mp["optics"],
                    "Cut-out Size": mp["cutout"],
                    "Reflector": mp["reflector"],
                }.items() if v
            },
            "mounting_types": sibling.get("mounting_types", ["recessed-downlight"]) if sibling else ["recessed-downlight"],
            "application_slugs": sibling.get("application_slugs", []) if sibling else [],
            "status": "published",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "master_excel_2025",
        }

        # Clean empty dicts
        new_product["structured_specs"] = {k: v for k, v in new_product["structured_specs"].items() if v}

        await db.products.insert_one(new_product)
        added += 1
        print(f"  ADDED: {code} ({family_upper})")

    print(f"\nAdded {added} new products")
    print(f"\nTotal: {enriched} enriched + {added} added = {enriched + added} products processed")

asyncio.run(main())
