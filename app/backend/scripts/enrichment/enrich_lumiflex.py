"""
Enrich lumiflex products with smart defaults.
Same as lumi-indoor EXCEPT no body finish.
CCT: min 3000K, 4000K, 5000K
Beam Angle: category defaults (strip=120, neon-flex=120, etc.)
IP Rating: IP20 minimum
Dimming: On/Off, DALI, 1-10V, 0-10V, Phase
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MIN_CCT = {3000, 4000, 5000}
DEFAULT_DIMMING = "On/Off, DALI, 1-10V, 0-10V, Phase Dimming"
DIMMING_LIST = ["On/Off", "DALI", "1-10V", "0-10V", "Phase"]

BEAM_DEFAULTS = {
    "neon-flex": 120.0,
    "smd-5050-strip-light": 120.0,
    "smd-3528-strip-light": 120.0,
    "smd-2835-strip-light": 120.0,
    "cob-strip-light": 120.0,
    "lighting-accessories": 120.0,
    "unknown": 120.0,
}

async def enrich_collection(db, collection_slug, skip_finish=False):
    """Enrich both parents and children of a collection."""
    for is_parent_query, label in [
        ({"is_parent": True}, "parents"),
        ({"parent_id": {"$exists": True}}, "children"),
    ]:
        query = {"collection_slug": collection_slug, **is_parent_query}
        total = await db.products.count_documents(query)
        cursor = db.products.find(query)
        stats = {"cct": 0, "beam": 0, "ip": 0, "dimming": 0, "sku_cct": 0}
        processed = 0

        async for doc in cursor:
            processed += 1
            update = {}
            ss = doc.get("structured_specs") or {}
            elec = ss.get("Electrical", {})
            opt = ss.get("Optical", {})
            phys = ss.get("Physical", {})
            config = doc.get("configurator") or {}
            config_opts = config.get("options") or {}
            cat_slug = doc.get("category_slug", "unknown")
            skus = doc.get("skus", [])
            changed = False

            # CCT
            existing_cct = set(doc.get("cct_values") or [])
            merged = existing_cct | MIN_CCT
            if merged != existing_cct:
                update["cct_values"] = sorted(merged)
                opt["CCT Options"] = ", ".join(f"{c}K" for c in sorted(merged))
                stats["cct"] += 1
                changed = True

            # Configurator CCT
            existing_cct_opts = config_opts.get("color_temperature") or []
            merged_strs = sorted(set(existing_cct_opts) | {"3000K", "4000K", "5000K"})
            if set(merged_strs) != set(existing_cct_opts):
                config_opts["color_temperature"] = merged_strs
                changed = True

            # SKU color_temperature
            for s in skus:
                if not s.get("color_temperature"):
                    s["color_temperature"] = "3000K"
                    stats["sku_cct"] += 1
                    changed = True

            # Beam angle
            if not doc.get("beam_angle_numeric"):
                ba = BEAM_DEFAULTS.get(cat_slug, 120.0)
                update["beam_angle_numeric"] = ba
                opt["Beam Angle"] = f"{int(ba)}°"
                if not config_opts.get("beam_angle"):
                    config_opts["beam_angle"] = [f"{int(ba)}°"]
                for s in skus:
                    if not s.get("beam_angle"):
                        s["beam_angle"] = f"{int(ba)}°"
                stats["beam"] += 1
                changed = True

            # IP rating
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
            if not config_opts.get("dimming"):
                config_opts["dimming"] = DIMMING_LIST
                changed = True

            if changed:
                ss["Electrical"] = elec
                ss["Optical"] = opt
                ss["Physical"] = phys
                update["structured_specs"] = ss
                update["skus"] = skus
                config["options"] = config_opts
                update["configurator"] = config
                await db.products.update_one({"_id": doc["_id"]}, {"$set": update})

        print(f"  {label}: {processed}/{total} processed | CCT={stats['cct']} Beam={stats['beam']} IP={stats['ip']} Dimming={stats['dimming']} SKU_CCT={stats['sku_cct']}")

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]
    print("=== Enriching lumi-flex ===")
    await enrich_collection(db, "lumi-flex", skip_finish=True)

asyncio.run(main())
