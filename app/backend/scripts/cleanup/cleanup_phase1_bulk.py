#!/usr/bin/env python3
"""
Phase 1 Bulk Cleanup: Fix misplaced collections + mark accessories
Supports dry_run mode for safe preview
"""

import os
import re
from pymongo import MongoClient
from datetime import datetime, timezone

mongo_url = os.environ.get('MONGO_URL')
client = MongoClient(mongo_url)
db = client['lumibright_cms']

# Set to True to preview changes without committing
DRY_RUN = False  # Executing cleanup

# Valid collections mapping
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
    """Detect if product is likely an accessory"""
    name = (product.get('name') or '').lower()
    product_type = (product.get('product_type') or '').lower()
    category = (product.get('category') or '').lower()
    
    for keyword in ACCESSORY_KEYWORDS:
        if keyword in name or keyword in product_type or keyword in category:
            return True
    
    return False

print("=" * 100)
print(f"PHASE 1 BULK CLEANUP - {'DRY RUN MODE' if DRY_RUN else 'EXECUTION MODE'}")
print("=" * 100)

# ============================================================================
# STEP 1: FIX MISPLACED COLLECTIONS
# ============================================================================
print("\n🔧 STEP 1: Fixing misplaced collection items...")

misplaced_fixed = 0
all_products = list(db.products.find({}, {
    'product_id': 1,
    'name': 1,
    'collection_slug': 1
}))

for product in all_products:
    current_collection = product.get('collection_slug')
    product_name = product.get('name', '')
    
    if not current_collection or not product_name:
        continue
    
    detected_collection = detect_correct_collection(product_name)
    
    if detected_collection and detected_collection != current_collection:
        if DRY_RUN:
            print(f"  [DRY RUN] Would move: {product_name[:60]}")
            print(f"            {current_collection} → {detected_collection}")
        else:
            db.products.update_one(
                {'product_id': product['product_id']},
                {
                    '$set': {
                        'collection_slug': detected_collection,
                        'updated_at': datetime.now(timezone.utc)
                    }
                }
            )
        misplaced_fixed += 1

print(f"\n✅ Step 1 complete: {misplaced_fixed} items {'would be' if DRY_RUN else ''} moved to correct collections")

# ============================================================================
# STEP 2: MARK ACCESSORIES
# ============================================================================
print("\n🔧 STEP 2: Marking accessories...")

accessories_marked = 0
all_products_full = list(db.products.find({
    'is_accessory': {'$ne': True}
}, {
    'product_id': 1,
    'name': 1,
    'product_type': 1,
    'category': 1
}))

for product in all_products_full:
    if is_likely_accessory(product):
        if DRY_RUN:
            if accessories_marked < 10:  # Show first 10 examples only
                print(f"  [DRY RUN] Would mark as accessory: {product.get('name', '')[:60]}")
        else:
            db.products.update_one(
                {'product_id': product['product_id']},
                {
                    '$set': {
                        'is_accessory': True,
                        'updated_at': datetime.now(timezone.utc)
                    }
                }
            )
        accessories_marked += 1

print(f"\n✅ Step 2 complete: {accessories_marked} items {'would be' if DRY_RUN else ''} marked as accessories")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 100)
print("CLEANUP SUMMARY")
print("=" * 100)

total_changes = misplaced_fixed + accessories_marked
print(f"\n🎯 Total changes {'that would be made' if DRY_RUN else 'made'}: {total_changes}")
print(f"   - Collection corrections: {misplaced_fixed}")
print(f"   - Accessories marked: {accessories_marked}")

if DRY_RUN:
    print("\n⚠️  DRY RUN MODE - No changes were committed to the database")
    print("   To execute cleanup, set DRY_RUN = False in this script")
else:
    print("\n✅ CLEANUP EXECUTED - All changes committed to database")
    print("   Run verification script to confirm results")

print("=" * 100)
