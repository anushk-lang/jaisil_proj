#!/usr/bin/env python3
"""
Check mounting_type vs mounting_type_slug field usage
"""

import os
from pymongo import MongoClient

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("MOUNTING TYPE FIELD AUDIT")
print("=" * 100)

# Check which field is actually populated
has_mounting_type = db.products.count_documents({"mounting_type": {"$exists": True, "$ne": None}})
has_mounting_type_slug = db.products.count_documents({"mounting_type_slug": {"$exists": True, "$ne": None}})

print(f"\n📊 FIELD POPULATION:")
print(f"   mounting_type: {has_mounting_type} products")
print(f"   mounting_type_slug: {has_mounting_type_slug} products")

# Show samples
print(f"\n📦 SAMPLE PRODUCTS WITH mounting_type:")
samples = db.products.find(
    {"mounting_type": {"$exists": True, "$ne": None}},
    {"base_code": 1, "name": 1, "mounting_type": 1, "mounting_type_slug": 1, "_id": 0}
).limit(5)

for prod in samples:
    print(f"  {prod.get('base_code', 'N/A')}: mounting_type='{prod.get('mounting_type')}', slug='{prod.get('mounting_type_slug')}'")

# Check specific products
print(f"\n🔍 CHECKING SPECIFIC PRODUCTS:")

# LBTMG56 (magnetic)
lbtmg56 = db.products.find_one({"base_code": "LBTMG56"})
if lbtmg56:
    print(f"\nLBTMG56 (should be Magnetic):")
    print(f"  mounting_type: {lbtmg56.get('mounting_type')}")
    print(f"  mounting_type_slug: {lbtmg56.get('mounting_type_slug')}")
    print(f"  name: {lbtmg56.get('name', '')[:60]}")

# LB0131 (track light)
lb0131 = db.products.find_one({"base_code": "LB0131"})
if lb0131:
    print(f"\nLB0131 (should be Track Mounted):")
    print(f"  mounting_type: {lb0131.get('mounting_type')}")
    print(f"  mounting_type_slug: {lb0131.get('mounting_type_slug')}")
    print(f"  name: {lb0131.get('name', '')[:60]}")

print(f"\n{'='*100}")
print("CONCLUSION")
print(f"{'='*100}")

if has_mounting_type > has_mounting_type_slug:
    print("\n✓ Most products use 'mounting_type' field")
    print("✗ 'mounting_type_slug' field is not populated")
    print("\n🔧 SOLUTION: Generate mounting_type_slug from mounting_type")
else:
    print("\n✓ Most products use 'mounting_type_slug' field")
