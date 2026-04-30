"""
Deep enrichment pass 2: Ensure minimums for ALL lumi-indoor products.
- CCT: merge to ensure at least 3000K, 4000K, 5000K present
- Beam/Finish/IP: fill if empty
- Dimming: ensure present
- Fix SKU-level data (color_temperature, beam_angle, body_finish, ip_rating)
- Fix configurator options
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

BEAM_DEFAULTS = {
    "spot-light": 24.0, "track-light": 36.0, "down-light": 60.0,
    "ceiling-recessed-light": 24.0, "ceiling-surface-light": 120.0,
    "ceiling-suspended-light": 30.0, "panel-light": 120.0,
    "wall-light": 120.0, "linear-light": 120.0, "magnetic-light": 36.0,
    "pendant-light": 30.0, "task-light": 30.0, "combo-light": 48.0,
    "modular": 36.0, "industrial-light": 80.0, "inground-light": 120.0,
}

MIN_CCT = {3000, 4000, 5000}
MIN_CCT_STRS = ["3000K", "4000K", "5000K"]
DEFAULT_DIMMING = "On/Off, DALI, 1-10V, 0-10V, Phase Dimming"
DIMMING_LIST = ["On/Off", "DALI", "1-10V", "0-10V", "Phase"]

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]
    query = {"collection_slug": "lumi-indoor", "is_parent": True}
    cursor = db.products.find(query)

    stats = {"cct_fixed": 0, "beam_fixed": 0, "finish_fixed": 0, "ip_fixed": 0,
             "dimming_fixed": 0, "sku_cct_fixed": 0, "total": 0}

    async for doc in cursor:
        stats["total"] += 1
        update = {}
        ss = doc.get("structured_specs") or {}
        elec = ss.get("Electrical", {})
        opt = ss.get("Optical", {})
        phys = ss.get("Physical", {})
        config = doc.get("configurator") or {}
        config_opts = config.get("options") or {}
        cat_slug = doc.get("category_slug", "")
        skus = doc.get("skus", [])
        changed = False

        # --- CCT: ensure minimum 3 ---
        existing_cct = set(doc.get("cct_values") or [])
        merged_cct = existing_cct | MIN_CCT
        if merged_cct != existing_cct:
            update["cct_values"] = sorted(merged_cct)
            cct_str = ", ".join(f"{c}K" for c in sorted(merged_cct))
            opt["CCT Options"] = cct_str
            stats["cct_fixed"] += 1
            changed = True

        # Ensure configurator has CCT options
        existing_cct_opts = config_opts.get("color_temperature") or []
        merged_cct_strs = sorted(set(existing_cct_opts) | set(MIN_CCT_STRS))
        if set(merged_cct_strs) != set(existing_cct_opts):
            config_opts["color_temperature"] = merged_cct_strs
            changed = True

        # Fix SKU color_temperature
        for s in skus:
            if not s.get("color_temperature"):
                s["color_temperature"] = "3000K"
                stats["sku_cct_fixed"] += 1
                changed = True

        # --- BEAM ANGLE ---
        beam = doc.get("beam_angle_numeric")
        if not beam:
            default_beam = BEAM_DEFAULTS.get(cat_slug, 36.0)
            update["beam_angle_numeric"] = default_beam
            opt["Beam Angle"] = f"{int(default_beam)}°"
            if not config_opts.get("beam_angle"):
                config_opts["beam_angle"] = [f"{int(default_beam)}°"]
            for s in skus:
                if not s.get("beam_angle"):
                    s["beam_angle"] = f"{int(default_beam)}°"
            stats["beam_fixed"] += 1
            changed = True

        # --- BODY FINISH ---
        finish = doc.get("body_finish_normalized")
        if not finish:
            update["body_finish_normalized"] = "White"
            phys["Finish Options"] = "Black, White"
            if not config_opts.get("body_finish"):
                config_opts["body_finish"] = ["Black", "White"]
            for s in skus:
                if not s.get("body_finish"):
                    s["body_finish"] = "White"
            stats["finish_fixed"] += 1
            changed = True
        # Ensure configurator has at least Black+White
        existing_finishes = set(config_opts.get("body_finish") or [])
        if not existing_finishes or (existing_finishes and not ({"Black", "White"} <= existing_finishes)):
            config_opts["body_finish"] = sorted(existing_finishes | {"Black", "White"})
            changed = True

        # --- IP RATING ---
        ip = doc.get("ip_rating_normalized")
        if not ip:
            update["ip_rating_normalized"] = "IP20"
            phys["IP Rating"] = "IP20"
            for s in skus:
                if not s.get("ip_rating"):
                    s["ip_rating"] = "IP20"
            stats["ip_fixed"] += 1
            changed = True

        # --- DIMMING ---
        if not elec.get("Dimming"):
            elec["Dimming"] = DEFAULT_DIMMING
            stats["dimming_fixed"] += 1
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

    print(f"=== Deep Enrichment Complete ===")
    print(f"Total scanned: {stats['total']}")
    print(f"CCT merged/fixed: {stats['cct_fixed']}")
    print(f"SKU CCT fixed: {stats['sku_cct_fixed']}")
    print(f"Beam angle added: {stats['beam_fixed']}")
    print(f"Finish added: {stats['finish_fixed']}")
    print(f"IP rating added: {stats['ip_fixed']}")
    print(f"Dimming added: {stats['dimming_fixed']}")

asyncio.run(main())
