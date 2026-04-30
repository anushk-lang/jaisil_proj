#!/usr/bin/env python3
"""
Comprehensive audit showing EXACTLY what can be fixed automatically using pattern-based bulk cleanup.
Phase 1 focus: Misplaced collections + Accessory classification
"""

import os
import re
from pymongo import MongoClient
from collections import defaultdict

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

print("=" * 100)
print("FIXABLE ISSUES AUDIT - PHASE 1 (Misplaced Collections + Accessories)")
print("=" * 100)

# Valid collections mapping (from product name prefixes to collection slugs)
COLLECTION_PATTERNS = {
    'lumi-pro': ['LUMIPRO', 'LUMI PRO', 'LP-', 'LP_'],
    'lumi-indoor': ['LUMIINDOOR', 'LUMI INDOOR', 'LI-', 'LI_'],
    'lumi-outdoor': ['LUMIOUTDOOR', 'LUMI OUTDOOR', 'LO-', 'LO_'],
    'lumi-arc': ['LUMIARC', 'LUMI ARC', 'LA-', 'LA_'],
    'lumi-deco': ['LUMIDECO', 'LUMI DECO', 'LD-', 'LD_'],
    'lumi-flex': ['LUMIFLEX', 'LUMI FLEX', 'LF-', 'LF_'],
    'lumi-ville': ['LUMIVILLE', 'LUMI VILLE', 'LV-', 'LV_'],
    'lumi-brick': ['LUMIBRICK', 'LUMI BRICK', 'LBR-', 'LBR_'],
    'lumi-sys': ['LUMISYS', 'LUMI SYS', 'LS-', 'LS_'],
    'lumi-tronix': ['LUMITRONIX', 'LUMI TRONIX', 'LT-', 'LT_'],
    'lumi-acoustic': ['LUMIACOUSTIC', 'LUMI ACOUSTIC', 'LAC-', 'LAC_'],
}

# Accessory keywords (strong indicators)
ACCESSORY_KEYWORDS = [
    'connector', 'cable', 'mounting', 'bracket', 'clip', 'end cap', 'endcap',
    'power supply', 'driver', 'transformer', 'controller', 'remote',
    'sensor', 'switch', 'dimmer', 'adapter', 'profile', 'diffuser',
    'lens', 'cover', 'plate', 'kit', 'wire', 'junction', 'box',
    'suspension', 'hanger', 'track joiner', 'track connector'
]

def detect_correct_collection(product_name):
    """Parse product name to detect which collection it should belong to"""
    name_upper = product_name.upper()
    
    for coll_slug, patterns in COLLECTION_PATTERNS.items():
        for pattern in patterns:
            if pattern.upper() in name_upper:
                return coll_slug
    
    return None

def is_likely_accessory(product):
    """Detect if product is likely an accessory based on name and type"""
    name = (product.get('name') or '').lower()
    product_type = (product.get('product_type') or '').lower()
    category = (product.get('category') or '').lower()
    
    # Check keywords
    for keyword in ACCESSORY_KEYWORDS:
        if keyword in name or keyword in product_type or keyword in category:
            return True
    
    return False

# ============================================================================
# ISSUE 1: MISPLACED COLLECTION ITEMS
# ============================================================================
print("\n" + "=" * 100)
print("ISSUE 1: MISPLACED COLLECTION ITEMS (Fixable by name parsing)")
print("=" * 100)

misplaced_changes = []
all_products = list(db.products.find({}, {
    'product_id': 1,
    'name': 1,
    'collection_slug': 1,
    'base_code': 1
}))

for product in all_products:
    current_collection = product.get('collection_slug')
    product_name = product.get('name', '')
    
    if not current_collection or not product_name:
        continue
    
    detected_collection = detect_correct_collection(product_name)
    
    # If detected collection differs from current, it's misplaced
    if detected_collection and detected_collection != current_collection:
        misplaced_changes.append({
            'product_id': product['product_id'],
            'name': product_name,
            'base_code': product.get('base_code'),
            'current': current_collection,
            'correct': detected_collection
        })

print(f"\n✅ Can automatically fix: {len(misplaced_changes)} misplaced items")

# Group by (wrong → correct) migration
migrations = defaultdict(list)
for change in misplaced_changes:
    key = f"{change['current']} → {change['correct']}"
    migrations[key].append(change)

print(f"\n📋 Migration Summary:")
for migration_path, items in sorted(migrations.items(), key=lambda x: len(x[1]), reverse=True):
    print(f"  {migration_path}: {len(items)} items")

# Show examples
print(f"\n📝 Examples (showing first 10 migrations):")
for change in misplaced_changes[:10]:
    print(f"  • {change['name'][:60]}")
    print(f"    {change['current']} → {change['correct']}")

# ============================================================================
# ISSUE 2: ACCESSORY CLASSIFICATION
# ============================================================================
print("\n" + "=" * 100)
print("ISSUE 2: ACCESSORY CLASSIFICATION (Fixable by keyword matching)")
print("=" * 100)

unmarked_accessories = []
all_products_full = list(db.products.find({
    'is_accessory': {'$ne': True}
}, {
    'product_id': 1,
    'name': 1,
    'product_type': 1,
    'category': 1,
    'collection_slug': 1
}))

for product in all_products_full:
    if is_likely_accessory(product):
        unmarked_accessories.append({
            'product_id': product['product_id'],
            'name': product.get('name', ''),
            'type': product.get('product_type', ''),
            'collection': product.get('collection_slug', '')
        })

print(f"\n✅ Can automatically mark: {len(unmarked_accessories)} accessories")

# Group by collection
acc_by_collection = defaultdict(int)
for acc in unmarked_accessories:
    acc_by_collection[acc['collection']] += 1

print(f"\n📋 Accessories by Collection:")
for coll, count in sorted(acc_by_collection.items(), key=lambda x: x[1], reverse=True):
    print(f"  {coll}: {count} items")

# Show examples
print(f"\n📝 Examples (showing first 15 unmarked accessories):")
for acc in unmarked_accessories[:15]:
    print(f"  • {acc['name'][:70]}")
    print(f"    Collection: {acc['collection']} | Type: {acc['type'][:30]}")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 100)
print("PHASE 1 CLEANUP POTENTIAL")
print("=" * 100)

total_fixable = len(misplaced_changes) + len(unmarked_accessories)
print(f"\n🎯 Total items that can be automatically fixed in Phase 1: {total_fixable}")
print(f"   - Misplaced collection items: {len(misplaced_changes)}")
print(f"   - Unmarked accessories: {len(unmarked_accessories)}")

print("\n✅ Next step: Run cleanup script with dry_run=True to preview all changes")
print("=" * 100)
