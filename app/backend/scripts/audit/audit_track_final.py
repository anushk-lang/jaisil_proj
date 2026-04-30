#!/usr/bin/env python3
"""
Final fix: Keep ONLY spotlights and track lights in track-mounted
Move everything else to appropriate mounting types
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("FINAL TRACK-MOUNTED CLEANUP - SPOTLIGHTS ONLY")
print("=" * 100)

# Count current state
current_count = db.products.count_documents({"mounting_type_slug": "track-mounted"})
print(f"\n📊 CURRENT TRACK-MOUNTED COUNT: {current_count}")

# Step 1: Move DIFFUSERS (762 products)
print(f"\n🔧 STEP 1: Moving DIFFUSERS...")
diffuser_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "category": {"$regex": "DIFFUSER", "$options": "i"}
})

if diffuser_count > 0:
    result = db.products.update_many(
        {
            "mounting_type_slug": "track-mounted",
            "category": {"$regex": "DIFFUSER", "$options": "i"}
        },
        {
            "$set": {
                "mounting_type": "Recessed",
                "mounting_type_slug": "recessed",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"   ✓ Moved {result.modified_count} diffusers to 'Recessed'")

# Step 2: Move COMBO LIGHTS (403 products)
print(f"\n🔧 STEP 2: Moving COMBO LIGHTS...")
combo_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "category": {"$regex": "COMBO", "$options": "i"}
})

if combo_count > 0:
    result = db.products.update_many(
        {
            "mounting_type_slug": "track-mounted",
            "category": {"$regex": "COMBO", "$options": "i"}
        },
        {
            "$set": {
                "mounting_type": "Surface Mounted",
                "mounting_type_slug": "surface-mounted",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"   ✓ Moved {result.modified_count} combo lights to 'Surface Mounted'")

# Step 3: Move MODULAR SYSTEMS (129 products)
print(f"\n🔧 STEP 3: Moving MODULAR SYSTEMS...")
modular_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "category": {"$regex": "MODULAR", "$options": "i"}
})

if modular_count > 0:
    result = db.products.update_many(
        {
            "mounting_type_slug": "track-mounted",
            "category": {"$regex": "MODULAR", "$options": "i"}
        },
        {
            "$set": {
                "mounting_type": "Modular System",
                "mounting_type_slug": "modular-system",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"   ✓ Moved {result.modified_count} modular systems to 'Modular System'")

# Step 4: Move ACCESSORIES (profiles, end caps, etc.)
print(f"\n🔧 STEP 4: Marking accessories...")
accessory_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "$or": [
        {"category": {"$regex": "ACCESSORIES|PROFILE|END CAP", "$options": "i"}},
        {"name": {"$regex": "END CAP|PROFILE KIT|MOUNTING CLIP", "$options": "i"}}
    ]
})

if accessory_count > 0:
    result = db.products.update_many(
        {
            "mounting_type_slug": "track-mounted",
            "$or": [
                {"category": {"$regex": "ACCESSORIES|PROFILE|END CAP", "$options": "i"}},
                {"name": {"$regex": "END CAP|PROFILE KIT|MOUNTING CLIP", "$options": "i"}}
            ]
        },
        {
            "$set": {
                "is_accessory": True,
                "mounting_type": "Accessory",
                "mounting_type_slug": "accessory",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"   ✓ Marked {result.modified_count} items as accessories")

# Step 5: Move BULBS & LAMPS
print(f"\n🔧 STEP 5: Moving BULBS & LAMPS...")
bulb_count = db.products.count_documents({
    "mounting_type_slug": "track-mounted",
    "category": {"$regex": "BULB|LAMP", "$options": "i"}
})

if bulb_count > 0:
    result = db.products.update_many(
        {
            "mounting_type_slug": "track-mounted",
            "category": {"$regex": "BULB|LAMP", "$options": "i"}
        },
        {
            "$set": {
                "mounting_type": "Lamp/Bulb",
                "mounting_type_slug": "lamp-bulb",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    print(f"   ✓ Moved {result.modified_count} bulbs/lamps")

# Final verification
print(f"\n{'='*100}")
print("FINAL VERIFICATION")
print(f"{'='*100}")

track_final = db.products.count_documents({"mounting_type_slug": "track-mounted"})
print(f"\n📊 TRACK-MOUNTED AFTER CLEANUP: {track_final} products")

# Check categories remaining
print("\n📊 CATEGORIES REMAINING IN TRACK-MOUNTED:")
pipeline = [
    {"$match": {"mounting_type_slug": "track-mounted"}},
    {"$group": {"_id": "$category", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]

for item in db.products.aggregate(pipeline):
    cat = item["_id"] or "NO CATEGORY"
    count = item["count"]
    
    if any(kw in cat.upper() for kw in ['SPOT', 'TRACK']):
        print(f"  ✓ {cat:40} : {count:5} products")
    else:
        print(f"  ❌ {cat:40} : {count:5} products (SHOULD NOT BE HERE)")

# Show sample remaining products
print(f"\n💡 SAMPLE TRACK-MOUNTED PRODUCTS (FINAL):")
samples = db.products.find(
    {"mounting_type_slug": "track-mounted"},
    {"base_code": 1, "name": 1, "category": 1, "_id": 0}
).limit(20)

for prod in samples:
    name = prod.get('name', '')[:50]
    category = prod.get('category', 'N/A')
    
    if 'SPOT' in name.upper() or 'TRACK' in name.upper():
        print(f"  ✓ {prod.get('base_code', 'N/A'):15} | {name} | {category}")
    else:
        print(f"  ❓ {prod.get('base_code', 'N/A'):15} | {name} | {category}")

print(f"\n✅ AUDIT COMPLETE")
print(f"\nREMAINING: {track_final} products in track-mounted")
print(f"REMOVED: {current_count - track_final} products moved to correct categories")
