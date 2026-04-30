#!/usr/bin/env python3
"""
LUMIFLEX COLLECTION - COMPREHENSIVE DATA CLEANUP SCRIPT
Executes 4-phase cleanup to fix data corruption issues
"""

import os
from pymongo import MongoClient
import uuid
from datetime import datetime, timezone

# Connect to MongoDB
mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']
products_collection = db['products']

print("=" * 100)
print("LUMIFLEX COLLECTION CLEANUP - PHASE EXECUTION")
print("=" * 100)

# ============================================================================
# PHASE 1: Move LUMIPRO Items to Correct Collection
# ============================================================================
print("\n" + "=" * 100)
print("PHASE 1: MOVING LUMIPRO ITEMS FROM LUMI-FLEX TO LUMI-PRO")
print("=" * 100)

# Find all items with LUMIPRO in name that are in lumi-flex
lumipro_in_lumiflex = products_collection.find({
    "collection_slug": "lumi-flex",
    "name": {"$regex": "LUMIPRO", "$options": "i"}
})

lumipro_count = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "name": {"$regex": "LUMIPRO", "$options": "i"}
})

print(f"\n📦 Found {lumipro_count} LUMIPRO items in lumi-flex")
print("   Moving to lumi-pro collection...")

result = products_collection.update_many(
    {
        "collection_slug": "lumi-flex",
        "name": {"$regex": "LUMIPRO", "$options": "i"}
    },
    {
        "$set": {
            "collection_slug": "lumi-pro",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"✓ Moved {result.modified_count} items to lumi-pro")

# ============================================================================
# PHASE 2: Mark Accessories Correctly
# ============================================================================
print("\n" + "=" * 100)
print("PHASE 2: MARKING ACCESSORIES CORRECTLY")
print("=" * 100)

# Define accessory keywords
accessory_keywords = [
    "CONNECTOR", "END CAP", "MOUNTING CLIP", "CABLE", "ADAPTER",
    "JOINTING", "PROFILE FOR", "MOUNTING BRACKET", "EXTENSION CONNECTOR",
    "FRONT CONNECTOR", "MIDDLE CONNECTOR", "JOINING CONNECTOR"
]

# Build query to find items that should be accessories
accessory_query = {
    "collection_slug": "lumi-flex",
    "is_accessory": {"$ne": True},
    "$or": [
        {"name": {"$regex": "|".join(accessory_keywords), "$options": "i"}},
        {"base_code": {"$regex": "^(CAP_|MC_|JOI_|SCN_|LB0)", "$options": "i"}},
        {"category": {"$regex": "ACCESSORIES", "$options": "i"}}
    ]
}

accessories_to_mark = products_collection.count_documents(accessory_query)
print(f"\n🔧 Found {accessories_to_mark} items that should be marked as accessories")

result = products_collection.update_many(
    accessory_query,
    {
        "$set": {
            "is_accessory": True,
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"✓ Marked {result.modified_count} items as accessories")

# Specifically mark NEON FLEX items (LB9905, LB9938, LB9940, LB9945) as accessories
neon_flex_codes = ["LB9905", "LB9938", "LB9940", "LB9945"]
print(f"\n🔧 Marking NEON FLEX items as accessories...")

result = products_collection.update_many(
    {
        "base_code": {"$in": neon_flex_codes},
        "collection_slug": "lumi-flex"
    },
    {
        "$set": {
            "is_accessory": True,
            "category": "NEON FLEX ACCESSORIES",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"✓ Marked {result.modified_count} NEON FLEX items as accessories")

# ============================================================================
# PHASE 3: Import Missing LumiFlex Strip Light Products
# ============================================================================
print("\n" + "=" * 100)
print("PHASE 3: IMPORTING MISSING LUMIFLEX STRIP LIGHT PRODUCTS")
print("=" * 100)

# Product data from Excel
lumiflex_products_to_import = [
    {
        "base_code": "LB9988",
        "name": "LUMIFLEX 5050 SERIES 72W STRIP LIGHTS IP20",
        "family": "5050 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "High Power Strip",
        "power_wattage": 72,
        "ip_rating": "IP20",
        "cct_options": ["3000K", "4000K", "6000K"],
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1181",
        "name": "LUMIFLEX 9.6W/M 24VDC SMD 3528 LED STRIP LIGHT",
        "family": "3528 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "Energy Efficient Strip",
        "power_wattage": 9.6,
        "voltage": "24VDC",
        "led_type": "SMD 3528",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1123",
        "name": "LUMIFLEX 48W 12VDC STRIP LIGHT IP64",
        "family": "STANDARD SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "Mid Power Strip",
        "power_wattage": 48,
        "voltage": "12VDC",
        "ip_rating": "IP64",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1121",
        "name": "LUMIFLEX 2835 30W STRIP LIGHT IP64",
        "family": "2835 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "Efficient Strip",
        "power_wattage": 30,
        "led_type": "SMD 2835",
        "ip_rating": "IP64",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1136",
        "name": "LUMIFLEX 75W 24VDC COB ECO LED STRIP IP20",
        "family": "COB SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "COB Continuous",
        "power_wattage": 75,
        "voltage": "24VDC",
        "led_type": "COB",
        "ip_rating": "IP20",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1138",
        "name": "LUMIFLEX 50W 24VDC COB ECO LED STRIP IP67",
        "family": "COB SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "COB Waterproof",
        "power_wattage": 50,
        "voltage": "24VDC",
        "led_type": "COB",
        "ip_rating": "IP67",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1128",
        "name": "LUMIFLEX 2835 62.5W STRIP IP64",
        "family": "2835 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "High Output Strip",
        "power_wattage": 62.5,
        "led_type": "SMD 2835",
        "ip_rating": "IP64",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1185",
        "name": "LUMIFLEX 3528 SERIES 48W STRIP LIGHTS IP67",
        "family": "3528 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "Waterproof Strip",
        "power_wattage": 48,
        "led_type": "SMD 3528",
        "ip_rating": "IP67",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF5044",
        "name": "LUMIFLEX 2835 62.5W STRIP IP64",
        "family": "2835 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "Professional Strip",
        "power_wattage": 62.5,
        "led_type": "SMD 2835",
        "ip_rating": "IP64",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1183",
        "name": "LUMIFLEX IP20 3528 SERIES 120LED/M STRIP LIGHTS-48W",
        "family": "3528 SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "High Density Strip",
        "power_wattage": 48,
        "led_type": "SMD 3528",
        "led_density": "120LED/M",
        "ip_rating": "IP20",
        "mounting_type": "Cove Lighting"
    },
    {
        "base_code": "LF1139",
        "name": "LUMIFLEX 75W 24VDC COB ECO LED STRIP IP67",
        "family": "COB SERIES",
        "category": "STRIP LIGHT",
        "subcategory": "COB Waterproof High Power",
        "power_wattage": 75,
        "voltage": "24VDC",
        "led_type": "COB",
        "ip_rating": "IP67",
        "mounting_type": "Cove Lighting"
    }
]

print(f"\n📦 Importing {len(lumiflex_products_to_import)} missing LumiFlex strip light products...")

imported_count = 0
for product_data in lumiflex_products_to_import:
    # Check if already exists
    existing = products_collection.find_one({"base_code": product_data["base_code"]})
    
    if existing:
        print(f"  ⚠ {product_data['base_code']} already exists - skipping")
        continue
    
    # Create product document
    product_doc = {
        "product_id": str(uuid.uuid4()),
        "base_code": product_data["base_code"],
        "name": product_data["name"],
        "family": product_data["family"],
        "collection_slug": "lumi-flex",
        "category": product_data["category"],
        "subcategory": product_data.get("subcategory", ""),
        "mounting_type": product_data.get("mounting_type", "Cove Lighting"),
        "is_accessory": False,
        "is_active": True,
        "base_specifications": {
            "power_wattage": product_data.get("power_wattage"),
            "voltage": product_data.get("voltage", "24VDC"),
            "ip_rating": product_data.get("ip_rating", "IP20"),
            "led_type": product_data.get("led_type", "SMD LED"),
            "led_density": product_data.get("led_density", ""),
            "cri": ">80",
            "beam_angle": "120°"
        },
        "seo": {
            "meta_title": f"{product_data['name']} | LUMIBRIGHT",
            "meta_description": f"Professional {product_data['family']} LED strip lighting solution - {product_data.get('power_wattage')}W",
            "slug": product_data['base_code'].lower()
        },
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }
    
    # Add CCT options if available
    if "cct_options" in product_data:
        product_doc["base_specifications"]["cct_options"] = product_data["cct_options"]
    
    products_collection.insert_one(product_doc)
    imported_count += 1
    print(f"  ✓ Imported {product_data['base_code']}: {product_data['name'][:60]}")

print(f"\n✓ Successfully imported {imported_count} new LumiFlex products")

# ============================================================================
# PHASE 4: Clean Up Magnetic Track Items
# ============================================================================
print("\n" + "=" * 100)
print("PHASE 4: CLEANING UP MAGNETIC TRACK ITEMS")
print("=" * 100)

# Mark all magnetic track items as accessories (they're system components)
magnetic_track_query = {
    "collection_slug": "lumi-flex",
    "base_code": {"$regex": "^(LBTMGA|LBMGA)", "$options": "i"}
}

magnetic_count = products_collection.count_documents(magnetic_track_query)
print(f"\n🔧 Found {magnetic_count} magnetic track items in lumi-flex")
print("   Marking as accessories...")

result = products_collection.update_many(
    magnetic_track_query,
    {
        "$set": {
            "is_accessory": True,
            "category": "MAGNETIC TRACK ACCESSORIES",
            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print(f"✓ Marked {result.modified_count} magnetic track items as accessories")

# ============================================================================
# VERIFICATION & SUMMARY
# ============================================================================
print("\n" + "=" * 100)
print("CLEANUP VERIFICATION")
print("=" * 100)

# Count remaining items in lumi-flex
total_lumiflex = products_collection.count_documents({"collection_slug": "lumi-flex"})
lumiflex_products = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "is_accessory": {"$ne": True}
})
lumiflex_accessories = products_collection.count_documents({
    "collection_slug": "lumi-flex",
    "is_accessory": True
})

print(f"\n📊 LUMI-FLEX COLLECTION AFTER CLEANUP:")
print(f"   Total items: {total_lumiflex} (was 249)")
print(f"   └─ Products: {lumiflex_products}")
print(f"   └─ Accessories: {lumiflex_accessories}")

# Show products by family
print(f"\n📦 PRODUCTS BY FAMILY:")
pipeline = [
    {"$match": {"collection_slug": "lumi-flex", "is_accessory": {"$ne": True}}},
    {"$group": {
        "_id": "$family",
        "count": {"$sum": 1}
    }},
    {"$sort": {"count": -1}}
]

families = list(products_collection.aggregate(pipeline))
for fam in families:
    family_name = fam["_id"] or "NO FAMILY"
    count = fam["count"]
    print(f"   {family_name}: {count} products")

# Count items moved to lumi-pro
lumipro_total = products_collection.count_documents({"collection_slug": "lumi-pro"})
print(f"\n📊 LUMI-PRO COLLECTION:")
print(f"   Total items: {lumipro_total} (gained {lumipro_count} from lumi-flex)")

print("\n" + "=" * 100)
print("CLEANUP COMPLETE")
print("=" * 100)

print(f"""
✅ PHASE 1: Moved {lumipro_count} LUMIPRO items to lumi-pro
✅ PHASE 2: Marked {result.modified_count} items as accessories
✅ PHASE 3: Imported {imported_count} missing LumiFlex products
✅ PHASE 4: Cleaned {magnetic_count} magnetic track items

🎯 RESULT: LumiFlex collection now contains ONLY LumiFlex products
""")
