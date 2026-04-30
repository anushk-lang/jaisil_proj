"""
Comprehensive enrichment for ALL lumi-indoor products.
Rules:
  CCT: min 3000K, 4000K, 5000K if missing
  Beam Angle: most common for category type if missing
  Body Finish: Black, White minimum if missing
  IP Rating: IP20 minimum if missing
  Dimming: On/Off, DALI, 1-10V, 0-10V, Phase Dimming for all
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

# Default beam angles per category (most common from analysis)
BEAM_DEFAULTS = {
    "spot-light": 24.0,
    "track-light": 36.0,
    "down-light": 60.0,
    "ceiling-recessed-light": 24.0,
    "ceiling-surface-light": 120.0,
    "ceiling-suspended-light": 30.0,
    "panel-light": 120.0,
    "wall-light": 120.0,
    "linear-light": 120.0,
    "magnetic-light": 36.0,
    "pendant-light": 30.0,
    "task-light": 30.0,
    "combo-light": 48.0,
    "modular": 36.0,
    "industrial-light": 80.0,
    "inground-light": 120.0,
}

DEFAULT_CCT = [3000, 4000, 5000]
DEFAULT_CCT_STR = "3000K, 4000K, 5000K"
DEFAULT_FINISH = ["Black", "White"]
DEFAULT_IP = "IP20"
DEFAULT_DIMMING = "On/Off, DALI, 1-10V, 0-10V, Phase Dimming"

async def main():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["lumibright_cms"]

    query = {"collection_slug": "lumi-indoor", "is_parent": True}
    cursor = db.products.find(query)

    stats = {"cct": 0, "beam": 0, "finish": 0, "ip": 0, "dimming": 0, "total": 0}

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

        changed = False

        # --- CCT ---
        cct_vals = doc.get("cct_values") or []
        if not cct_vals:
            cct_vals = DEFAULT_CCT
            update["cct_values"] = cct_vals
            opt["CCT Options"] = DEFAULT_CCT_STR
            config_opts["color_temperature"] = ["3000K", "4000K", "5000K"]
            # Update SKUs
            skus = doc.get("skus", [])
            for s in skus:
                if not s.get("color_temperature"):
                    s["color_temperature"] = "3000K"
            update["skus"] = skus
            stats["cct"] += 1
            changed = True

        # --- BEAM ANGLE ---
        beam = doc.get("beam_angle_numeric")
        if not beam:
            default_beam = BEAM_DEFAULTS.get(cat_slug, 36.0)
            update["beam_angle_numeric"] = default_beam
            opt["Beam Angle"] = f"{int(default_beam)}°"
            if "beam_angle" not in config_opts or not config_opts["beam_angle"]:
                config_opts["beam_angle"] = [f"{int(default_beam)}°"]
            skus = update.get("skus") or doc.get("skus", [])
            for s in skus:
                if not s.get("beam_angle"):
                    s["beam_angle"] = f"{int(default_beam)}°"
            update["skus"] = skus
            stats["beam"] += 1
            changed = True

        # --- BODY FINISH ---
        finish = doc.get("body_finish_normalized")
        if not finish:
            update["body_finish_normalized"] = "White"
            phys["Finish Options"] = "Black, White"
            if "body_finish" not in config_opts or not config_opts["body_finish"]:
                config_opts["body_finish"] = DEFAULT_FINISH
            skus = update.get("skus") or doc.get("skus", [])
            for s in skus:
                if not s.get("body_finish"):
                    s["body_finish"] = "White"
            update["skus"] = skus
            stats["finish"] += 1
            changed = True

        # --- IP RATING ---
        ip = doc.get("ip_rating_normalized")
        if not ip:
            update["ip_rating_normalized"] = DEFAULT_IP
            phys["IP Rating"] = DEFAULT_IP
            skus = update.get("skus") or doc.get("skus", [])
            for s in skus:
                if not s.get("ip_rating"):
                    s["ip_rating"] = DEFAULT_IP
            update["skus"] = skus
            stats["ip"] += 1
            changed = True

        # --- DIMMING (always add) ---
        if not elec.get("Dimming"):
            elec["Dimming"] = DEFAULT_DIMMING
            if "dimming" not in config_opts or not config_opts["dimming"]:
                config_opts["dimming"] = ["On/Off", "DALI", "1-10V", "0-10V", "Phase"]
            stats["dimming"] += 1
            changed = True

        if changed:
            ss["Electrical"] = elec
            ss["Optical"] = opt
            ss["Physical"] = phys
            update["structured_specs"] = ss
            config["options"] = config_opts
            update["configurator"] = config
            await db.products.update_one({"_id": doc["_id"]}, {"$set": update})

    print(f"=== Enrichment Complete ===")
    print(f"Total products scanned: {stats['total']}")
    print(f"CCT added: {stats['cct']}")
    print(f"Beam angle added: {stats['beam']}")
    print(f"Body finish added: {stats['finish']}")
    print(f"IP rating added: {stats['ip']}")
    print(f"Dimming added: {stats['dimming']}")

asyncio.run(main())
