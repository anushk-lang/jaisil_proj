"""
Fix enriched ceiling recessed products:
1. Populate top-level indexer fields (power_numeric, beam_angle_numeric, cri_numeric, etc.)
   from structured_specs so the search index picks them up.
2. Update SKU entries with wattage/lumen_output from structured_specs.
"""
import asyncio
import re
from motor.motor_asyncio import AsyncIOMotorClient

def extract_number(s):
    """Extract first number from string like '12W' -> 12, '>90' -> 90"""
    if not s:
        return None
    m = re.search(r'[\d.]+', str(s))
    return float(m.group()) if m else None

def extract_beam_angles(s):
    """Extract beam angles from '15°/24°/36°/60°' -> [15, 24, 36, 60]"""
    if not s:
        return []
    return [float(x) for x in re.findall(r'[\d.]+', str(s))]

def extract_cct_values(s):
    """Extract CCT values from '2700K, 3000K, 4000K, 6500K' -> [2700, 3000, 4000, 6500]"""
    if not s:
        return []
    return [int(x) for x in re.findall(r'(\d{4,5})K?', str(s))]

def normalize_finish(s):
    """Normalize finish string"""
    if not s:
        return []
    parts = re.split(r'[/,]+', str(s))
    return [p.strip().title() for p in parts if p.strip()]

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    # Find all products with structured_specs from the enrichment
    cursor = db.products.find(
        {"structured_specs": {"$exists": True, "$ne": {}}},
        {"_id": 1, "base_code": 1, "structured_specs": 1, "skus": 1,
         "power_numeric": 1, "beam_angle_numeric": 1, "cri_numeric": 1,
         "cct_values": 1, "body_finish_normalized": 1, "ip_rating_normalized": 1}
    )
    
    updated = 0
    skus_fixed = 0
    async for doc in cursor:
        ss = doc.get("structured_specs", {})
        elec = ss.get("Electrical", {})
        opt = ss.get("Optical", {})
        phys = ss.get("Physical", {})

        update = {}

        # Power
        wattage_str = elec.get("Wattage")
        power_num = extract_number(wattage_str)
        if power_num and not doc.get("power_numeric"):
            update["power_numeric"] = power_num

        # CRI
        cri_str = opt.get("CRI")
        cri_num = extract_number(cri_str)
        if cri_num and not doc.get("cri_numeric"):
            update["cri_numeric"] = cri_num

        # Beam angle (first one for the parent's own field)
        beam_str = opt.get("Beam Angle")
        beams = extract_beam_angles(beam_str)
        if beams and not doc.get("beam_angle_numeric"):
            update["beam_angle_numeric"] = beams[0]

        # CCT values
        cct_str = opt.get("CCT Options")
        ccts = extract_cct_values(cct_str)
        if ccts and not doc.get("cct_values"):
            update["cct_values"] = ccts

        # IP rating
        ip_str = phys.get("IP Rating")
        if ip_str and not doc.get("ip_rating_normalized"):
            update["ip_rating_normalized"] = ip_str.strip().upper()

        # Body finish
        finish_str = phys.get("Finish Options")
        finishes = normalize_finish(finish_str)
        if finishes and not doc.get("body_finish_normalized"):
            update["body_finish_normalized"] = finishes[0]

        # Update SKUs with wattage and lumen_output
        skus = doc.get("skus", [])
        skus_changed = False
        lumen_str = opt.get("Lumen Output")
        for sku in skus:
            if wattage_str and not sku.get("wattage"):
                sku["wattage"] = wattage_str
                skus_changed = True
            if lumen_str and not sku.get("lumen_output"):
                sku["lumen_output"] = lumen_str
                skus_changed = True

        if skus_changed:
            update["skus"] = skus
            skus_fixed += 1

        if update:
            await db.products.update_one({"_id": doc["_id"]}, {"$set": update})
            updated += 1

    print(f"Updated {updated} products with indexer fields")
    print(f"Fixed SKUs in {skus_fixed} products")

asyncio.run(main())
