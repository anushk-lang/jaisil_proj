#!/usr/bin/env python3
"""
Fix over-aggressive accessory classification.
Some items were incorrectly marked as accessories.
"""

import os
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

DRY_RUN = False

print("=" * 100)
print(f"ACCESSORY CLASSIFICATION FIX - {'DRY RUN' if DRY_RUN else 'EXECUTION'}")
print("=" * 100)

# Find items that were incorrectly marked as accessories
# These are actual light fixtures/luminaires, not accessories
PRODUCT_INDICATORS = [
    'BULB', 'LAMP', 'WALL LIGHT', 'CEILING LIGHT', 'PENDANT',
    'CHANDELIER', 'SPOT LIGHT', 'DOWN LIGHT', 'BOLLARD LIGHT',
    'FLOOD LIGHT', 'STRIP LIGHT', 'PANEL LIGHT', 'LINEAR LIGHT'
]

# Strong accessory indicators (should STAY as accessories)
STRONG_ACCESSORY_KEYWORDS = [
    'END CAP', 'ENDCAP', 'CONNECTOR', 'CABLE', 'WIRE', 'MOUNTING BRACKET',
    'POWER SUPPLY', 'DRIVER', 'TRANSFORMER', 'CONTROLLER', 'REMOTE',
    'SENSOR', 'SWITCH', 'DIMMER', 'ADAPTER', 'JUNCTION BOX',
    'TRACK JOINER', 'SUSPENSION KIT', 'HANGER'
]

# Get all items marked as accessories
marked_accessories = list(db.products.find(
    {'is_accessory': True},
    {'product_id': 1, 'name': 1, 'category': 1, 'product_type': 1}
))

print(f"\n📊 Checking {len(marked_accessories)} items marked as accessories...")

incorrectly_marked = []

for item in marked_accessories:
    name = (item.get('name') or '').upper()
    category = (item.get('category') or '').upper()
    
    # Check if it has strong accessory indicators (should stay as accessory)
    is_strong_accessory = any(keyword in name or keyword in category 
                               for keyword in STRONG_ACCESSORY_KEYWORDS)
    
    # Skip if it's a strong accessory
    if is_strong_accessory:
        continue
    
    # Check if it's actually a product (has product indicators)
    is_product = any(indicator in name or indicator in category 
                     for indicator in PRODUCT_INDICATORS)
    
    # Special case: "BOX" products
    # If name starts with just "BOX " or "BOXES " followed by code, it's likely a junction box (accessory)
    # But if name has "BOX" + product descriptor (like "BOX WALL LIGHT"), it's a product
    if 'BOX' in name and any(prod_ind in name for prod_ind in PRODUCT_INDICATORS):
        is_product = True
    
    if is_product:
        incorrectly_marked.append({
            'product_id': item['product_id'],
            'name': item.get('name', ''),
            'category': item.get('category', '')
        })

print(f"\n✅ Found {len(incorrectly_marked)} items that should be PRODUCTS, not accessories")

# Show examples
print(f"\n📝 Examples (first 20):")
for item in incorrectly_marked[:20]:
    print(f"  • {item['name'][:70]}")
    print(f"    Category: {item['category']}")

# Execute fix if not dry run
if not DRY_RUN:
    print(f"\n🔧 Unmarking {len(incorrectly_marked)} items as accessories...")
    
    for item in incorrectly_marked:
        db.products.update_one(
            {'product_id': item['product_id']},
            {
                '$set': {
                    'is_accessory': False,
                    'updated_at': datetime.now(timezone.utc)
                }
            }
        )
    
    print(f"✅ Fixed {len(incorrectly_marked)} items")

# Summary
print("\n" + "=" * 100)
print("SUMMARY")
print("=" * 100)

print(f"\n🎯 Classification Correction:")
print(f"   - Items to unmark as accessories: {len(incorrectly_marked)} {'(would be fixed)' if DRY_RUN else '(fixed)'}")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE - No changes committed")
else:
    print("\n✅ EXECUTED - Classifications corrected")

print("=" * 100)
