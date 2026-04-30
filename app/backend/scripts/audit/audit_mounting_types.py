#!/usr/bin/env python3
"""
Comprehensive mounting type audit and cleanup
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("MOUNTING TYPE COMPREHENSIVE AUDIT")
print("=" * 100)

# Get all unique mounting types
mounting_types = db.products.distinct("mounting_type")
mounting_types = [mt for mt in mounting_types if mt]  # Filter None

print(f"\n📊 UNIQUE MOUNTING TYPES IN DATABASE: {len(mounting_types)}\n")

# Count products per mounting type
for mt in sorted(mounting_types):
    count = db.products.count_documents({"mounting_type": mt})
    
    # Categorize
    if 'magnetic' in mt.lower():
        category = "🧲 MAGNETIC"
    elif 'track' in mt.lower():
        category = "🚂 TRACK"
    else:
        category = "  "
    
    print(f"  {category} {mt:30} : {count:5} products")

# Identify the issue
print(f"\n{'='*100}")
print("ISSUE ANALYSIS")
print(f"{'='*100}")

track_with_magnetic = db.products.count_documents({
    "mounting_type": {"$regex": "track", "$options": "i"},
    "name": {"$regex": "magnetic", "$options": "i"}
})

print(f"\n🚨 PRODUCTS WITH 'TRACK' IN MOUNTING_TYPE AND 'MAGNETIC' IN NAME: {track_with_magnetic}")
print("   These should be in 'Magnetic' mounting type, not 'Track Mounted'")

# Check mounting types that contain both "magnetic" and "track"
mixed_types = [mt for mt in mounting_types if 'magnetic' in mt.lower() and 'track' in mt.lower()]
print(f"\n📊 MOUNTING TYPES WITH BOTH 'MAGNETIC' AND 'TRACK': {len(mixed_types)}")
for mt in mixed_types:
    count = db.products.count_documents({"mounting_type": mt})
    print(f"  - {mt}: {count} products")

# Show actual track lights (without magnetic)
actual_track = db.products.count_documents({
    "mounting_type": {"$regex": "track", "$options": "i"},
    "name": {"$not": {"$regex": "magnetic", "$options": "i"}}
})

print(f"\n💡 ACTUAL TRACK LIGHTS (without 'magnetic' in name): {actual_track}")

# Get sample track light names
print("\nSample actual track lights:")
track_lights = db.products.find(
    {
        "mounting_type": {"$regex": "track", "$options": "i"},
        "name": {"$not": {"$regex": "magnetic", "$options": "i"}}
    },
    {"base_code": 1, "name": 1, "mounting_type": 1, "_id": 0}
).limit(10)

for prod in track_lights:
    print(f"  - {prod.get('base_code', 'N/A')}: {prod.get('name', '')[:60]}")

print(f"\n{'='*100}")
print("RECOMMENDED CLEANUP")
print(f"{'='*100}")

print(f"""
1. Rename 'magnetic-track' mounting type to 'Magnetic' or 'Magnetic Mounted'
2. Update all products with mounting_type='magnetic-track' to 'Magnetic'
3. Keep 'Track Mounted' for actual track light heads (if any exist with correct mounting type)

ESTIMATED RECORDS TO UPDATE: {db.products.count_documents({'mounting_type': 'magnetic-track'})}
""")
