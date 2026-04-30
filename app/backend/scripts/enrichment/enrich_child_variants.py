"""
Fix child variant documents for lumi-indoor products.
Ensures child/variant products also get minimum CCTs, beam, finish, IP, dimming.
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MIN_CCT = {3000, 4000, 5000}
DEFAULT_DIMMING = "On/Off, DALI, 1-10V, 0-10V, Phase Dimming"

BEAM_DEFAULTS = {
    "spot-light": 24.0, "track-light": 36.0, "down-light": 60.0,
    "ceiling-recessed-light": 24.0, "ceiling-surface-light": 120.0,
    "ceiling-suspended-light": 30.0, "panel-light": 120.0,
    "wall-light": 120.0, "linear-light": 120.0, "magnetic-light": 36.0,
    "pendant-light": 30.0, "task-light": 30.0, "combo-light": 48.0,
    "modular": 36.0, "industrial-light": 80.0, "inground-light": 120.0,
}

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    # Find ALL child variants of lumi-indoor products
    query = {"collection_slug": "lumi-indoor", "parent_id": {"$exists": True}}
    total = await db.products.count_documents(query)
    print(f"Total child variants to process: {total}")

    cursor = db.products.find(query)
    stats = {"cct": 0, "beam": 0, "finish": 0, "ip": 0, "dimming": 0, "sku_cct": 0}
    processed = 0

    async for doc in cursor:
        processed += 1
        update = {}
        ss = doc.get("structured_specs") or {}
        elec = ss.get("Electrical", {})
        opt = ss.get("Optical", {})
        phys = ss.get("Physical", {})
        cat_slug = doc.get("category_slug", "")
        skus = doc.get("skus", [])
        changed = False

        # CCT: merge to min 3
        existing_cct = set(doc.get("cct_values") or [])
        merged = existing_cct | MIN_CCT
        if merged != existing_cct:
            update["cct_values"] = sorted(merged)
            opt["CCT Options"] = ", ".join(f"{c}K" for c in sorted(merged))
            stats["cct"] += 1
            changed = True

        # Fix SKU color_temperature
        for s in skus:
            if not s.get("color_temperature"):
                s["color_temperature"] = "3000K"
                stats["sku_cct"] += 1
                changed = True

        # Beam angle
        if not doc.get("beam_angle_numeric"):
            ba = BEAM_DEFAULTS.get(cat_slug, 36.0)
            update["beam_angle_numeric"] = ba
            opt["Beam Angle"] = f"{int(ba)}°"
            for s in skus:
                if not s.get("beam_angle"):
                    s["beam_angle"] = f"{int(ba)}°"
            stats["beam"] += 1
            changed = True

        # Finish
        if not doc.get("body_finish_normalized"):
            update["body_finish_normalized"] = "White"
            phys["Finish Options"] = "Black, White"
            for s in skus:
                if not s.get("body_finish"):
                    s["body_finish"] = "White"
            stats["finish"] += 1
            changed = True

        # IP
        if not doc.get("ip_rating_normalized"):
            update["ip_rating_normalized"] = "IP20"
            phys["IP Rating"] = "IP20"
            for s in skus:
                if not s.get("ip_rating"):
                    s["ip_rating"] = "IP20"
            stats["ip"] += 1
            changed = True

        # Dimming
        if not elec.get("Dimming"):
            elec["Dimming"] = DEFAULT_DIMMING
            stats["dimming"] += 1
            changed = True

        if changed:
            ss["Electrical"] = elec
            ss["Optical"] = opt
            ss["Physical"] = phys
            update["structured_specs"] = ss
            update["skus"] = skus
            await db.products.update_one({"_id": doc["_id"]}, {"$set": update})

    print(f"\n=== Child Variant Enrichment Complete ===")
    print(f"Processed: {processed}")
    print(f"CCT merged: {stats['cct']}")
    print(f"SKU CCT fixed: {stats['sku_cct']}")
    print(f"Beam added: {stats['beam']}")
    print(f"Finish added: {stats['finish']}")
    print(f"IP added: {stats['ip']}")
    print(f"Dimming added: {stats['dimming']}")

asyncio.run(main())
