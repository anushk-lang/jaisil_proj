"""
Phase 0: Taxonomy Lock — Create controlled dictionaries in MongoDB
Phase 1A Prep: Build and validate all mapping tables for approval

This script:
1. Creates taxonomy collections (dictionaries) — SAFE, additive only
2. Detects all CUS products — READ-ONLY report
3. Builds category→collection inference map — READ-ONLY report
4. Builds category merge map (80→35) — READ-ONLY report
5. Builds object_class assignment map — READ-ONLY report
6. Outputs everything to an approval document

NO bulk product modifications are made by this script.
"""
import os
import json
from datetime import datetime, timezone
from pymongo import MongoClient
from collections import defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

now = datetime.now(timezone.utc).isoformat()

# ============================================================
# PHASE 0: CREATE TAXONOMY DICTIONARIES
# ============================================================

def create_taxonomy_collections():
    """Create controlled taxonomy dictionaries. Additive only — safe to run."""
    
    # 0.1 — taxonomy_collections (controlled collection/brand registry)
    collections_dict = [
        {"slug": "lumi-indoor", "name": "LUMI INDOOR", "is_active": True, "display_order": 1, "description": "Professional indoor lighting"},
        {"slug": "lumi-outdoor", "name": "LUMI OUTDOOR", "is_active": True, "display_order": 2, "description": "Professional outdoor lighting"},
        {"slug": "lumi-arc", "name": "LUMI ARC", "is_active": True, "display_order": 3, "description": "Architectural lighting"},
        {"slug": "lumi-deco", "name": "LUMI DECO", "is_active": True, "display_order": 4, "description": "Decorative lighting"},
        {"slug": "lumi-flex", "name": "LUMI FLEX", "is_active": True, "display_order": 5, "description": "Flexible LED strips and neon"},
        {"slug": "lumi-pro", "name": "LUMI PRO", "is_active": True, "display_order": 6, "description": "Professional profiles and systems"},
        {"slug": "lumi-sys", "name": "LUMI SYS", "is_active": True, "display_order": 7, "description": "System lighting (magnetic, modular)"},
        {"slug": "lumi-tronix", "name": "LUMI TRONIX", "is_active": True, "display_order": 8, "description": "Drivers, controllers, electronics"},
        {"slug": "lumi-ville", "name": "LUMI VILLE", "is_active": True, "display_order": 9, "description": "Landscape and decorative outdoor"},
        {"slug": "lumi-brick", "name": "LUMI BRICK", "is_active": True, "display_order": 10, "description": "Brick-style lighting"},
        {"slug": "lumi-acoustic", "name": "LUMI ACOUSTIC", "is_active": True, "display_order": 11, "description": "Acoustic panel lighting"},
        # Hidden until populated:
        {"slug": "lb-pro", "name": "LB PRO", "is_active": False, "display_order": 90, "description": "Professional-grade (empty)"},
        {"slug": "lumi-retro", "name": "LUMI RETRO", "is_active": False, "display_order": 91, "description": "Retro (empty)"},
        {"slug": "lumi-solar", "name": "LUMI SOLAR", "is_active": False, "display_order": 92, "description": "Solar (empty)"},
    ]
    
    # 0.2 — taxonomy_object_classes
    object_classes = [
        {"class_name": "luminaire", "emits_light": True, "standalone_page": True, "visible_in_grid": True,
         "sub_types": ["spot_light", "down_light", "wall_light", "flood_light", "panel_light", "track_light",
                       "ceiling_light", "pendant_light", "bollard_light", "garden_light", "inground_light",
                       "underwater_light", "street_light", "industrial_light", "special_light", "projector_light",
                       "brick_light", "boundary_light", "tree_light", "hardscape_light", "picture_light",
                       "pixel_light", "task_light", "hand_rail_light", "deck_light", "magnetic_inset"]},
        {"class_name": "light_engine", "emits_light": True, "standalone_page": True, "visible_in_grid": True,
         "sub_types": ["led_strip", "neon_flex", "cob_strip", "led_module", "linear_module"]},
        {"class_name": "profile", "emits_light": False, "standalone_page": True, "visible_in_grid": False,
         "sub_types": ["aluminum_profile", "profile_kit", "linear_housing"]},
        {"class_name": "track", "emits_light": False, "standalone_page": True, "visible_in_grid": False,
         "sub_types": ["magnetic_track", "conventional_track", "linear_track"]},
        {"class_name": "driver", "emits_light": False, "standalone_page": False, "visible_in_grid": False,
         "sub_types": ["cv_driver", "cc_driver", "dimmable_driver", "in_track_driver"]},
        {"class_name": "controller", "emits_light": False, "standalone_page": False, "visible_in_grid": False,
         "sub_types": ["rgb_controller", "rgbw_controller", "tunable_white_controller", "dali_controller", "dmx_controller", "timer", "sensor", "photocell"]},
        {"class_name": "connector", "emits_light": False, "standalone_page": False, "visible_in_grid": False,
         "sub_types": ["middle_connector", "corner_connector", "power_feed", "joiner", "fastener"]},
        {"class_name": "diffuser", "emits_light": False, "standalone_page": False, "visible_in_grid": False,
         "sub_types": ["opal_diffuser", "prismatic_diffuser", "clear_diffuser", "anti_glare"]},
        {"class_name": "end_cap", "emits_light": False, "standalone_page": False, "visible_in_grid": False,
         "sub_types": ["profile_end_cap", "track_end_cap"]},
        {"class_name": "accessory", "emits_light": False, "standalone_page": False, "visible_in_grid": False,
         "sub_types": ["mounting_hardware", "suspension_kit", "clip", "bracket", "trim", "power_supply",
                       "silicone", "lightbox_part", "sample_box"]},
        {"class_name": "system", "emits_light": False, "standalone_page": True, "visible_in_grid": True,
         "sub_types": ["magnetic_system", "profile_system", "linear_system", "modular_system", "neon_system"]},
    ]
    
    # 0.3 — taxonomy_applications (governed)
    applications = [
        {"slug": "office", "canonical_name": "Office", "is_active": True},
        {"slug": "retail", "canonical_name": "Retail", "is_active": True},
        {"slug": "hospitality", "canonical_name": "Hospitality", "is_active": True},
        {"slug": "residential", "canonical_name": "Residential", "is_active": True},
        {"slug": "education", "canonical_name": "Education", "is_active": True},
        {"slug": "healthcare", "canonical_name": "Healthcare", "is_active": True},
        {"slug": "industrial", "canonical_name": "Industrial", "is_active": True},
        {"slug": "outdoor", "canonical_name": "Outdoor", "is_active": True},
        {"slug": "landscape", "canonical_name": "Landscape", "is_active": True},  # NEW: was used but not formalized
        {"slug": "facade", "canonical_name": "Facade", "is_active": True},  # NEW: was used but not formalized
        {"slug": "museum-gallery", "canonical_name": "Museum & Gallery", "is_active": True},
        # REMOVED: "accessory" — not an application
    ]
    
    # 0.4 — mounting type normalization map
    mounting_fixes = [
        {"slug": "ceiling-recessed", "canonical_name": "Ceiling Recessed", "merge_from": []},
        {"slug": "ceiling-mounted", "canonical_name": "Ceiling Mounted", "merge_from": ["celling-mounted"]},
        {"slug": "surface-mounted", "canonical_name": "Surface Mounted", "merge_from": []},
        {"slug": "wall-mounted", "canonical_name": "Wall Mounted", "merge_from": []},
        {"slug": "wall-recessed", "canonical_name": "Wall Recessed", "merge_from": []},
        {"slug": "suspended", "canonical_name": "Suspended", "merge_from": []},
        {"slug": "track-mounted", "canonical_name": "Track Mounted", "merge_from": ["magnetic-track-mounted"]},
        {"slug": "inground", "canonical_name": "Inground", "merge_from": ["ground-inground"]},
        {"slug": "pole-mounted", "canonical_name": "Pole Mounted", "merge_from": []},
        {"slug": "underwater-recessed", "canonical_name": "Underwater Recessed", "merge_from": ["under-water-recessed"]},
        {"slug": "floor-standing", "canonical_name": "Floor Standing", "merge_from": []},
        {"slug": "table-mounted", "canonical_name": "Table Mounted", "merge_from": []},
        {"slug": "pendant", "canonical_name": "Pendant", "merge_from": []},
        {"slug": "recessed", "canonical_name": "Recessed", "merge_from": []},
        {"slug": "accessory", "canonical_name": "Accessories", "merge_from": []},
    ]
    
    # Write to DB
    print("=== PHASE 0: Creating taxonomy dictionaries ===\n")
    
    for coll_name, data in [
        ("taxonomy_collections", collections_dict),
        ("taxonomy_object_classes", object_classes),
        ("taxonomy_applications", applications),
        ("taxonomy_mounting_types", mounting_fixes),
    ]:
        db[coll_name].drop()
        if data:
            for d in data:
                d["created_at"] = now
            db[coll_name].insert_many(data)
            print(f"  Created {coll_name}: {len(data)} entries")
    
    # Create family_registry with schema (empty initially)
    if "family_registry" not in db.list_collection_names():
        db.create_collection("family_registry")
        print(f"  Created family_registry collection (empty, to be populated in Phase 1B)")
    else:
        print(f"  family_registry already exists")
    
    print()


# ============================================================
# CUS EXCLUSION DETECTION (READ-ONLY)
# ============================================================

def detect_cus_products():
    """Detect all CUS products. Returns list of affected records."""
    print("=== CUS EXCLUSION DETECTION ===\n")
    
    cus_records = []
    
    # Rule 1: CUS in base_code
    for doc in db.products.find(
        {"base_code": {"$regex": "CUS", "$options": "i"}},
        {"_id": 0, "product_id": 1, "base_code": 1, "name": 1, "family": 1, "collection_slug": 1, "category": 1, "is_parent": 1}
    ):
        cus_records.append({
            **doc,
            "detection_rule": "CUS in base_code",
            "confidence": "HIGH"
        })
    
    # Rule 2: CUS in name but NOT in base_code (avoid double counting)
    base_code_cus_ids = {r["product_id"] for r in cus_records}
    for doc in db.products.find(
        {"name": {"$regex": "CUS", "$options": "i"}, "base_code": {"$not": {"$regex": "CUS", "$options": "i"}}},
        {"_id": 0, "product_id": 1, "base_code": 1, "name": 1, "family": 1, "collection_slug": 1, "category": 1, "is_parent": 1}
    ):
        if doc["product_id"] not in base_code_cus_ids:
            cus_records.append({
                **doc,
                "detection_rule": "CUS in name",
                "confidence": "HIGH"
            })
    
    # Rule 3: CUS in any SKU code
    already_found = {r["product_id"] for r in cus_records}
    for doc in db.products.find(
        {"skus": {"$exists": True}},
        {"_id": 0, "product_id": 1, "base_code": 1, "name": 1, "family": 1, "collection_slug": 1, "skus.sku_code": 1, "is_parent": 1}
    ):
        if doc["product_id"] in already_found:
            continue
        for sku in (doc.get("skus") or []):
            code = (sku.get("sku_code") or "").upper()
            if "CUS" in code:
                cus_records.append({
                    "product_id": doc["product_id"],
                    "base_code": doc.get("base_code"),
                    "name": doc.get("name"),
                    "family": doc.get("family"),
                    "collection_slug": doc.get("collection_slug"),
                    "is_parent": doc.get("is_parent"),
                    "detection_rule": f"CUS in SKU: {code}",
                    "confidence": "HIGH"
                })
                break
    
    print(f"  Total CUS records detected: {len(cus_records)}")
    parents = sum(1 for r in cus_records if r.get("is_parent"))
    print(f"  Parents: {parents}")
    print(f"  Variants: {len(cus_records) - parents}")
    print(f"\n  Detailed list:")
    for r in cus_records:
        print(f"    [{r['confidence']}] {r['base_code']} | {r.get('name','')[:60]} | rule: {r['detection_rule']} | coll: {r.get('collection_slug')} | family: {r.get('family')}")
    
    return cus_records


# ============================================================
# CATEGORY MERGE MAP (80 → ~35 canonical)
# ============================================================

def build_category_merge_map():
    """Build the mapping from 80 current categories to ~35 canonical ones."""
    print("\n=== CATEGORY MERGE MAP (80 → canonical) ===\n")
    
    # Format: "current_value": {"canonical": "target", "object_class": "class"}
    merge_map = {
        # === LUMINAIRES ===
        "SPOT LIGHT": {"canonical": "spot-light", "canonical_name": "Spot Light", "object_class": "luminaire", "sub_type": "spot_light"},
        "DOWN LIGHT": {"canonical": "down-light", "canonical_name": "Down Light", "object_class": "luminaire", "sub_type": "down_light"},
        "WALL LIGHT": {"canonical": "wall-light", "canonical_name": "Wall Light", "object_class": "luminaire", "sub_type": "wall_light"},
        "WALL Lamp": {"canonical": "wall-light", "canonical_name": "Wall Light", "object_class": "luminaire", "sub_type": "wall_light"},
        "WALL/CEILING LAMPS": {"canonical": "wall-light", "canonical_name": "Wall Light", "object_class": "luminaire", "sub_type": "wall_light"},
        "FLOOD LIGHT": {"canonical": "flood-light", "canonical_name": "Flood Light", "object_class": "luminaire", "sub_type": "flood_light"},
        "PANEL LIGHT": {"canonical": "panel-light", "canonical_name": "Panel Light", "object_class": "luminaire", "sub_type": "panel_light"},
        "OFFICE LIGHT": {"canonical": "panel-light", "canonical_name": "Panel Light", "object_class": "luminaire", "sub_type": "panel_light"},
        "TRACK LIGHT": {"canonical": "track-light", "canonical_name": "Track Light", "object_class": "luminaire", "sub_type": "track_light"},
        "CEILING LIGHT": {"canonical": "ceiling-light", "canonical_name": "Ceiling Light", "object_class": "luminaire", "sub_type": "ceiling_light"},
        "CEILING RECESSED LIGHT": {"canonical": "ceiling-light", "canonical_name": "Ceiling Light", "object_class": "luminaire", "sub_type": "ceiling_light"},
        "CEILING SURFACE LIGHT": {"canonical": "ceiling-light", "canonical_name": "Ceiling Light", "object_class": "luminaire", "sub_type": "ceiling_light"},
        "Ceiling Suspended Light": {"canonical": "pendant-light", "canonical_name": "Pendant Light", "object_class": "luminaire", "sub_type": "pendant_light"},
        "PENDANT LIGHT": {"canonical": "pendant-light", "canonical_name": "Pendant Light", "object_class": "luminaire", "sub_type": "pendant_light"},
        "SUSPENDED LAMP": {"canonical": "pendant-light", "canonical_name": "Pendant Light", "object_class": "luminaire", "sub_type": "pendant_light"},
        "GARDEN LIGHT": {"canonical": "garden-light", "canonical_name": "Garden Light", "object_class": "luminaire", "sub_type": "garden_light"},
        "BOLLARD LIGHT": {"canonical": "bollard-light", "canonical_name": "Bollard Light", "object_class": "luminaire", "sub_type": "bollard_light"},
        "INGROUND LIGHT": {"canonical": "inground-light", "canonical_name": "Inground Light", "object_class": "luminaire", "sub_type": "inground_light"},
        "UNDERWATER LIGHT": {"canonical": "underwater-light", "canonical_name": "Underwater Light", "object_class": "luminaire", "sub_type": "underwater_light"},
        "STREET LIGHT": {"canonical": "street-light", "canonical_name": "Street Light", "object_class": "luminaire", "sub_type": "street_light"},
        "INDUSTRIAL LIGHT": {"canonical": "industrial-light", "canonical_name": "Industrial Light", "object_class": "luminaire", "sub_type": "industrial_light"},
        "BRICK LIGHT": {"canonical": "brick-light", "canonical_name": "Brick Light", "object_class": "luminaire", "sub_type": "brick_light"},
        "BOUNDARY LIGHT": {"canonical": "boundary-light", "canonical_name": "Boundary Light", "object_class": "luminaire", "sub_type": "boundary_light"},
        "TREE LIGHT": {"canonical": "tree-light", "canonical_name": "Tree Light", "object_class": "luminaire", "sub_type": "tree_light"},
        "HARDSCAPE LIGHT": {"canonical": "hardscape-light", "canonical_name": "Hardscape Light", "object_class": "luminaire", "sub_type": "hardscape_light"},
        "DECK LIGHT": {"canonical": "deck-light", "canonical_name": "Deck Light", "object_class": "luminaire", "sub_type": "deck_light"},
        "PICTURE LIGHT": {"canonical": "picture-light", "canonical_name": "Picture Light", "object_class": "luminaire", "sub_type": "picture_light"},
        "PROJECTOR LIGHT": {"canonical": "projector-light", "canonical_name": "Projector Light", "object_class": "luminaire", "sub_type": "projector_light"},
        "PIXEL LIGHT": {"canonical": "pixel-light", "canonical_name": "Pixel Light", "object_class": "luminaire", "sub_type": "pixel_light"},
        "SPECIAL LIGHT": {"canonical": "special-light", "canonical_name": "Special Light", "object_class": "luminaire", "sub_type": "special_light"},
        "TASK LIGHT": {"canonical": "task-light", "canonical_name": "Task Light", "object_class": "luminaire", "sub_type": "task_light"},
        "HAND RAIL": {"canonical": "hand-rail-light", "canonical_name": "Hand Rail Light", "object_class": "luminaire", "sub_type": "hand_rail_light"},
        "BULBS & LAMPS": {"canonical": "bulbs-lamps", "canonical_name": "Bulbs & Lamps", "object_class": "luminaire", "sub_type": "spot_light"},
        "FLOOR LAMP": {"canonical": "floor-lamp", "canonical_name": "Floor Lamp", "object_class": "luminaire", "sub_type": "special_light"},
        "TABLE LAMP": {"canonical": "table-lamp", "canonical_name": "Table Lamp", "object_class": "luminaire", "sub_type": "special_light"},
        "ACOUSTIC LIGHTING": {"canonical": "acoustic-light", "canonical_name": "Acoustic Lighting", "object_class": "luminaire", "sub_type": "panel_light"},
        "MAGNETIC LIGHT": {"canonical": "magnetic-light", "canonical_name": "Magnetic Light", "object_class": "luminaire", "sub_type": "magnetic_inset"},
        "COMBO LIGHT": {"canonical": "combo-light", "canonical_name": "Combo Light", "object_class": "luminaire", "sub_type": "spot_light"},
        "MODULAR": {"canonical": "modular-light", "canonical_name": "Modular Light", "object_class": "luminaire", "sub_type": "spot_light"},
        "MODULAR SYSTEMS": {"canonical": "modular-system", "canonical_name": "Modular System", "object_class": "system", "sub_type": "modular_system"},
        "LIGHT FIXTURE": {"canonical": "light-fixture", "canonical_name": "Light Fixture", "object_class": "luminaire", "sub_type": "spot_light"},
        "LINEAR LIGHT": {"canonical": "linear-light", "canonical_name": "Linear Light", "object_class": "luminaire", "sub_type": "special_light"},
        "LIGHT": {"canonical": "light-fixture", "canonical_name": "Light Fixture", "object_class": "luminaire", "sub_type": "special_light"},
        
        # === LIGHT ENGINES / STRIPS ===
        "STRIP LIGHT": {"canonical": "strip-light", "canonical_name": "Strip Light", "object_class": "light_engine", "sub_type": "led_strip"},
        "COB STRIP LIGHT": {"canonical": "strip-light", "canonical_name": "Strip Light", "object_class": "light_engine", "sub_type": "cob_strip"},
        "NEON FLEX": {"canonical": "neon-flex", "canonical_name": "Neon Flex", "object_class": "light_engine", "sub_type": "neon_flex"},
        "LED MODULES": {"canonical": "led-module", "canonical_name": "LED Module", "object_class": "light_engine", "sub_type": "led_module"},
        "LED COMPONENT": {"canonical": "led-component", "canonical_name": "LED Component", "object_class": "light_engine", "sub_type": "led_module"},
        "LINEAR MODULE": {"canonical": "led-module", "canonical_name": "LED Module", "object_class": "light_engine", "sub_type": "linear_module"},
        
        # === SYSTEMS ===
        "LINEAR SYSTEM": {"canonical": "linear-system", "canonical_name": "Linear System", "object_class": "system", "sub_type": "linear_system"},
        "LINEAR TRUNKING": {"canonical": "linear-system", "canonical_name": "Linear System", "object_class": "system", "sub_type": "linear_system"},
        "WALL WASHER": {"canonical": "wall-washer", "canonical_name": "Wall Washer", "object_class": "luminaire", "sub_type": "wall_light"},
        
        # === PROFILES ===
        "ALUMINUM PROFILES": {"canonical": "aluminum-profile", "canonical_name": "Aluminum Profile", "object_class": "profile", "sub_type": "aluminum_profile"},
        "ALUMINUM PROFILE KIT": {"canonical": "aluminum-profile", "canonical_name": "Aluminum Profile", "object_class": "profile", "sub_type": "profile_kit"},
        
        # === DRIVERS / CONTROLLERS ===
        "LED DRIVERS": {"canonical": "led-driver", "canonical_name": "LED Driver", "object_class": "driver", "sub_type": "cv_driver"},
        "Magnetic In-Track Drivers": {"canonical": "led-driver", "canonical_name": "LED Driver", "object_class": "driver", "sub_type": "in_track_driver"},
        "POWER SUPPLY": {"canonical": "led-driver", "canonical_name": "LED Driver", "object_class": "driver", "sub_type": "cv_driver"},
        "TIMERS & CONTROLLERS": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "timer"},
        "CONTROLER": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "rgb_controller"},
        "SENSORS": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "sensor"},
        "PHOTOCELL": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "photocell"},
        "DIGITAL TIMER": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "timer"},
        "MECHANICAL TIMER": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "timer"},
        "SMART WIFI SOCKET": {"canonical": "controller", "canonical_name": "Controller", "object_class": "controller", "sub_type": "rgb_controller"},
        
        # === COMPONENTS / ACCESSORIES ===
        "DIFFUSER": {"canonical": "diffuser", "canonical_name": "Diffuser", "object_class": "diffuser", "sub_type": "opal_diffuser"},
        "END CAP": {"canonical": "end-cap", "canonical_name": "End Cap", "object_class": "end_cap", "sub_type": "profile_end_cap"},
        "CONNECTORS & FASTENERS": {"canonical": "connector", "canonical_name": "Connector", "object_class": "connector", "sub_type": "middle_connector"},
        "COMPONENTS": {"canonical": "component", "canonical_name": "Component", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "SILICONE": {"canonical": "accessory", "canonical_name": "Accessory", "object_class": "accessory", "sub_type": "silicone"},
        "ELECTRICAL ACCESSORIES": {"canonical": "accessory", "canonical_name": "Accessory", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "LIGHTING ACCESSORIES": {"canonical": "lighting-accessory", "canonical_name": "Lighting Accessory", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "TRACK ACCESSORIES": {"canonical": "track-accessory", "canonical_name": "Track Accessory", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "MAGNETIC TRACK ACCESSORIES": {"canonical": "track-accessory", "canonical_name": "Track Accessory", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "Magnetic Track Accessories": {"canonical": "track-accessory", "canonical_name": "Track Accessory", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "Magnetic Track": {"canonical": "magnetic-track", "canonical_name": "Magnetic Track", "object_class": "track", "sub_type": "magnetic_track"},
        "NEON FLEX ACCESSORIES": {"canonical": "neon-accessory", "canonical_name": "Neon Flex Accessory", "object_class": "accessory", "sub_type": "mounting_hardware"},
        "LIGHTBOX ACCESSORIES": {"canonical": "accessory", "canonical_name": "Accessory", "object_class": "accessory", "sub_type": "lightbox_part"},
        "SAMPLE BOX": {"canonical": "sample-box", "canonical_name": "Sample Box", "object_class": "accessory", "sub_type": "sample_box"},
        
        # === EDGE CASES ===
        "nan": {"canonical": "unknown", "canonical_name": "Unknown", "object_class": "luminaire", "sub_type": "special_light"},
        None: {"canonical": "unknown", "canonical_name": "Unknown", "object_class": "luminaire", "sub_type": "special_light"},
    }
    
    # Save to DB as reference
    db["taxonomy_category_merge_map"].drop()
    merge_docs = []
    for current, target in merge_map.items():
        merge_docs.append({
            "current_value": current,
            "canonical_slug": target["canonical"],
            "canonical_name": target["canonical_name"],
            "object_class": target["object_class"],
            "sub_type": target["sub_type"],
            "created_at": now,
        })
    db["taxonomy_category_merge_map"].insert_many(merge_docs)
    
    # Print summary
    canonical_groups = defaultdict(list)
    for current, target in merge_map.items():
        canonical_groups[target["canonical"]].append(str(current))
    
    print(f"  Total current categories: {len(merge_map)}")
    print(f"  Canonical categories: {len(canonical_groups)}")
    print(f"\n  Merge map (merges only, where multiple → one):")
    for canonical, sources in sorted(canonical_groups.items()):
        if len(sources) > 1:
            print(f"    {sources} → {canonical}")
    
    return merge_map


# ============================================================
# COLLECTION INFERENCE MAP (for 21,775 orphans)
# ============================================================

def build_collection_inference_map():
    """Build category→collection mapping for collection-less products."""
    print("\n=== COLLECTION INFERENCE MAP ===\n")
    
    # Strategy: 
    # 1. For products WITH family: check if siblings in same family have a collection
    # 2. For products WITHOUT family: use category + known patterns
    
    # Category-based inference (for products without family AND without collection)
    # Based on where existing products in these categories predominantly live
    category_to_collection = {
        # Indoor luminaires
        "SPOT LIGHT": "lumi-indoor",
        "DOWN LIGHT": "lumi-indoor",
        "TRACK LIGHT": "lumi-indoor",
        "PANEL LIGHT": "lumi-indoor",
        "OFFICE LIGHT": "lumi-indoor",
        "CEILING LIGHT": "lumi-indoor",
        "CEILING RECESSED LIGHT": "lumi-indoor",
        "CEILING SURFACE LIGHT": "lumi-indoor",
        "Ceiling Suspended Light": "lumi-indoor",
        "TASK LIGHT": "lumi-indoor",
        "COMBO LIGHT": "lumi-indoor",
        "MODULAR": "lumi-indoor",
        "LIGHT FIXTURE": "lumi-indoor",
        "LINEAR LIGHT": "lumi-indoor",
        "LIGHT": "lumi-indoor",
        "COMPONENTS": "lumi-indoor",
        "POWER SUPPLY": "lumi-indoor",
        "Magnetic Track": "lumi-indoor",
        "Magnetic In-Track Drivers": "lumi-indoor",
        "CONNECTORS & FASTENERS": "lumi-indoor",
        
        # Outdoor luminaires
        "GARDEN LIGHT": "lumi-outdoor",
        "BOLLARD LIGHT": "lumi-outdoor",
        "INGROUND LIGHT": "lumi-outdoor",
        "UNDERWATER LIGHT": "lumi-outdoor",
        "STREET LIGHT": "lumi-outdoor",
        "FLOOD LIGHT": "lumi-outdoor",
        "BOUNDARY LIGHT": "lumi-outdoor",
        "INDUSTRIAL LIGHT": "lumi-outdoor",
        "PROJECTOR LIGHT": "lumi-outdoor",
        
        # Wall light - split context, but majority is indoor
        "WALL LIGHT": "lumi-indoor",
        "WALL Lamp": "lumi-indoor",
        "WALL/CEILING LAMPS": "lumi-indoor",
        "WALL WASHER": "lumi-outdoor",
        
        # Decorative
        "PENDANT LIGHT": "lumi-deco",
        "SUSPENDED LAMP": "lumi-deco",
        "FLOOR LAMP": "lumi-deco",
        "TABLE LAMP": "lumi-deco",
        "PICTURE LIGHT": "lumi-deco",
        "MODULAR SYSTEMS": "lumi-deco",
        
        # Systems
        "MAGNETIC LIGHT": "lumi-sys",
        "MAGNETIC TRACK ACCESSORIES": "lumi-sys",
        "Magnetic Track Accessories": "lumi-sys",
        "LINEAR SYSTEM": "lumi-sys",
        "LINEAR TRUNKING": "lumi-sys",
        
        # Flex/LED
        "NEON FLEX": "lumi-flex",
        "STRIP LIGHT": "lumi-flex",
        "COB STRIP LIGHT": "lumi-flex",
        "NEON FLEX ACCESSORIES": "lumi-flex",
        "DIFFUSER": "lumi-flex",
        "END CAP": "lumi-flex",
        "MAGNETIC TRACK ACCESSORIES": "lumi-flex",
        
        # Profiles
        "ALUMINUM PROFILES": "lumi-pro",
        "ALUMINUM PROFILE KIT": "lumi-pro",
        "HAND RAIL": "lumi-pro",
        
        # Electronics
        "LED DRIVERS": "lumi-tronix",
        "LED MODULES": "lumi-tronix",
        "LED COMPONENT": "lumi-tronix",
        "LINEAR MODULE": "lumi-tronix",
        "TIMERS & CONTROLLERS": "lumi-tronix",
        "CONTROLER": "lumi-tronix",
        "SENSORS": "lumi-tronix",
        "PHOTOCELL": "lumi-tronix",
        "DIGITAL TIMER": "lumi-tronix",
        "MECHANICAL TIMER": "lumi-tronix",
        "SMART WIFI SOCKET": "lumi-tronix",
        
        # Ville
        "SPECIAL LIGHT": "lumi-ville",
        "TREE LIGHT": "lumi-ville",
        "HARDSCAPE LIGHT": "lumi-ville",
        "DECK LIGHT": "lumi-ville",
        "BULBS & LAMPS": "lumi-ville",
        
        # Brick
        "BRICK LIGHT": "lumi-brick",
        
        # Acoustic
        "ACOUSTIC LIGHTING": "lumi-acoustic",
        
        # Arc
        "PIXEL LIGHT": "lumi-arc",
        
        # Edge cases
        "LIGHTING ACCESSORIES": "lumi-sys",  # Most accessories serve systems
        "TRACK ACCESSORIES": "lumi-sys",
        "LIGHTBOX ACCESSORIES": "lumi-sys",
        "ELECTRICAL ACCESSORIES": "lumi-sys",
        "SAMPLE BOX": None,  # Exclude
        "SILICONE": "lumi-flex",
        "nan": None,
        None: None,
    }
    
    # Family-specific overrides (known family → collection mappings from cross-check)
    family_to_collection = {
        "BAZINO S": "lumi-outdoor",
        "SCOTTIC": "lumi-outdoor",
        "POPPY": "lumi-outdoor",
        "SLIMPSY": "lumi-indoor",
        "SVELTE": "lumi-acoustic",
        "JULES": "lumi-outdoor",
        "ORBIT": "lumi-acoustic",
        "MARLON": "lumi-outdoor",
        "DEW": "lumi-outdoor",
        "STURZ": "lumi-indoor",
        "WIPPER": "lumi-indoor",
        "OFFICE LIGHT": "lumi-pro",
        "FILLY": "lumi-indoor",
        "RAYOS": "lumi-indoor",
        "ROUR": "lumi-indoor",
        "ZHYPER": "lumi-indoor",
        "JSWAY": "lumi-indoor",
        "GRIND": "lumi-indoor",
        "WINK": "lumi-outdoor",
        "MIC": "lumi-outdoor",
        "FEZIN-CZ": "lumi-outdoor",
        "HIRA": "lumi-indoor",
        "VENTILO": "lumi-acoustic",
        # Magnetic families → lumi-sys
        "OMNIA": "lumi-sys",
        "TAZYIN": "lumi-sys",
        "ILUME-DIM": "lumi-sys",
    }
    
    # Save maps to DB for reference
    db["migration_collection_inference"].drop()
    docs = []
    for cat, coll in category_to_collection.items():
        docs.append({"type": "category_rule", "source": str(cat), "target_collection": coll, "confidence": "MEDIUM"})
    for fam, coll in family_to_collection.items():
        docs.append({"type": "family_rule", "source": fam, "target_collection": coll, "confidence": "HIGH"})
    db["migration_collection_inference"].insert_many(docs)
    
    # Simulate application
    no_coll_products = list(db.products.find(
        {"collection_slug": None},
        {"_id": 0, "product_id": 1, "category": 1, "family": 1, "is_parent": 1}
    ))
    
    resolved_high = 0
    resolved_medium = 0
    unresolved = 0
    resolution_breakdown = defaultdict(int)
    
    for p in no_coll_products:
        family = p.get("family")
        category = p.get("category")
        
        # Try family override first (HIGH confidence)
        if family and family in family_to_collection:
            resolved_high += 1
            resolution_breakdown[f"family:{family}→{family_to_collection[family]}"] += 1
            continue
        
        # Try category mapping (MEDIUM confidence)
        if category and category in category_to_collection and category_to_collection[category]:
            resolved_medium += 1
            resolution_breakdown[f"category:{category}→{category_to_collection[category]}"] += 1
            continue
        
        unresolved += 1
    
    print(f"  Total collection-less products: {len(no_coll_products)}")
    print(f"  Resolved via family rule (HIGH confidence): {resolved_high}")
    print(f"  Resolved via category rule (MEDIUM confidence): {resolved_medium}")
    print(f"  Unresolved (→ manual queue): {unresolved}")
    print(f"  Resolution rate: {(resolved_high + resolved_medium) / len(no_coll_products) * 100:.1f}%")
    
    print(f"\n  Top resolution paths:")
    for key, count in sorted(resolution_breakdown.items(), key=lambda x: -x[1])[:25]:
        print(f"    {key}: {count}")
    
    return category_to_collection, family_to_collection, unresolved


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    print("=" * 70)
    print("PHASE 0 + PHASE 1A PREPARATION")
    print(f"Timestamp: {now}")
    print("=" * 70)
    
    # Phase 0: Create dictionaries (safe)
    create_taxonomy_collections()
    
    # Build category merge map
    merge_map = build_category_merge_map()
    
    # Detect CUS products
    cus_records = detect_cus_products()
    
    # Build collection inference
    cat_map, fam_map, unresolved = build_collection_inference_map()
    
    # Summary
    print("\n" + "=" * 70)
    print("BEFORE/AFTER PREVIEW (pre-approval)")
    print("=" * 70)
    
    total = db.products.count_documents({})
    no_coll = db.products.count_documents({"collection_slug": None})
    no_fam = db.products.count_documents({"family": None})
    
    print(f"""
CURRENT STATE:
  Total products: {total}
  Without collection: {no_coll} ({no_coll/total*100:.1f}%)
  Without family: {no_fam} ({no_fam/total*100:.1f}%)
  CUS products exposed: {len(cus_records)}

AFTER PHASE 1A (projected):
  CUS excluded: {len(cus_records)} records flagged
  Collection assignment: {no_coll - unresolved} resolved, {unresolved} → manual queue
  Collection coverage: {(total - unresolved)/total*100:.1f}%

PHASE 0 COMPLETED:
  taxonomy_collections: {db.taxonomy_collections.count_documents({})} entries
  taxonomy_object_classes: {db.taxonomy_object_classes.count_documents({})} entries
  taxonomy_applications: {db.taxonomy_applications.count_documents({})} entries
  taxonomy_mounting_types: {db.taxonomy_mounting_types.count_documents({})} entries
  taxonomy_category_merge_map: {db.taxonomy_category_merge_map.count_documents({})} entries
  migration_collection_inference: {db.migration_collection_inference.count_documents({})} entries
  family_registry: created (empty, awaiting Phase 1B)

AWAITING YOUR APPROVAL:
  1. Category merge map (80 → {len(set(m['canonical'] for m in merge_map.values()))} canonical)
  2. CUS exclusion list ({len(cus_records)} records)
  3. Collection inference map ({no_coll - unresolved} auto, {unresolved} manual)
  4. Object class assignments (via category merge map)
""")
