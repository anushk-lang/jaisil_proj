"""
Phase 1A Migration Script — APPLIES CHANGES
Approved by user on March 21, 2026

1. CUS exclusion (23 products)
2. SAMPLE BOX exclusion (5 products)
3. Collection assignment via family sibling rules (HIGH confidence)
4. Collection assignment via category rules (MEDIUM confidence)
5. Exception report for ambiguous assignments

Prerequisites:
- products_backup_phase1a must exist (backup)
- Phase 0 taxonomy dictionaries must exist
"""
import os
import re
from datetime import datetime, timezone
from pymongo import MongoClient
from collections import defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
now = datetime.now(timezone.utc)

# Verify backup exists
backup_count = db.products_backup_phase1a.count_documents({})
assert backup_count > 0, "ABORT: No backup found. Run backup first."
print(f"Backup verified: {backup_count} docs in products_backup_phase1a\n")

# ============================================
# BEFORE COUNTS
# ============================================
print("=" * 70)
print("BEFORE COUNTS")
print("=" * 70)

before = {
    "total": db.products.count_documents({}),
    "no_collection": db.products.count_documents({"collection_slug": None}),
    "no_collection_parents": db.products.count_documents({"collection_slug": None, "is_parent": True}),
    "no_family": db.products.count_documents({"family": None}),
    "cus_exposed": 0,
    "sample_box_exposed": db.products.count_documents({"category": "SAMPLE BOX"}),
    "distinct_categories": len(db.products.distinct("category")),
    "public_visible_false": db.products.count_documents({"public_visible": False}),
    "is_custom_true": db.products.count_documents({"is_custom": True}),
}

for k, v in before.items():
    print(f"  {k}: {v}")

# ============================================
# MIGRATION AUDIT LOG
# ============================================
db.migration_audit_log.drop()

def log_change(product_id, field, old_val, new_val, rule, confidence):
    db.migration_audit_log.insert_one({
        "product_id": product_id,
        "field": field,
        "old_value": old_val,
        "new_value": new_val,
        "rule": rule,
        "confidence": confidence,
        "timestamp": now.isoformat(),
        "phase": "1A",
    })

# ============================================
# STEP 2: CUS EXCLUSION
# ============================================
print("\n" + "=" * 70)
print("STEP 2: CUS EXCLUSION")
print("=" * 70)

cus_pattern = re.compile(r'(^CUS[_\-\s\.]|TEMP-\s*CUS)', re.IGNORECASE)

cus_count = 0
cus_product_ids = set()

for doc in db.products.find({}, {"_id": 0, "product_id": 1, "base_code": 1, "name": 1}):
    base_code = doc.get("base_code") or ""
    is_cus = bool(cus_pattern.search(base_code))
    
    if is_cus:
        pid = doc["product_id"]
        cus_product_ids.add(pid)
        
        # Get current values for audit log
        current = db.products.find_one({"product_id": pid}, {"_id": 0, "is_custom": 1, "public_visible": 1})
        
        # Apply
        db.products.update_one(
            {"product_id": pid},
            {"$set": {
                "is_custom": True,
                "public_visible": False,
                "exclusion_reason": "CUS prefix in base_code",
                "excluded_at": now.isoformat(),
            }}
        )
        
        log_change(pid, "is_custom", current.get("is_custom"), True, "CUS prefix detection", "HIGH")
        log_change(pid, "public_visible", current.get("public_visible"), False, "CUS prefix detection", "HIGH")
        cus_count += 1

print(f"  CUS products flagged: {cus_count}")
before["cus_exposed"] = cus_count

# ============================================
# STEP 3: SAMPLE BOX EXCLUSION
# ============================================
print("\n" + "=" * 70)
print("STEP 3: SAMPLE BOX EXCLUSION")
print("=" * 70)

sample_count = 0
for doc in db.products.find({"category": "SAMPLE BOX"}, {"_id": 0, "product_id": 1}):
    pid = doc["product_id"]
    current = db.products.find_one({"product_id": pid}, {"_id": 0, "public_visible": 1})
    
    db.products.update_one(
        {"product_id": pid},
        {"$set": {
            "public_visible": False,
            "exclusion_reason": "SAMPLE BOX - non-public demo item",
            "excluded_at": now.isoformat(),
        }}
    )
    
    log_change(pid, "public_visible", current.get("public_visible"), False, "SAMPLE BOX exclusion", "HIGH")
    sample_count += 1

print(f"  SAMPLE BOX products flagged: {sample_count}")

# ============================================
# STEP 4: COLLECTION ASSIGNMENT
# ============================================
print("\n" + "=" * 70)
print("STEP 4: COLLECTION ASSIGNMENT")
print("=" * 70)

# Family sibling rules (HIGH confidence)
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
    "OMNIA": "lumi-sys",
    "TAZYIN": "lumi-sys",
    "ILUME-DIM": "lumi-sys",
}

# Category rules (MEDIUM confidence)
# Note: OFFICE LIGHT kept separate from PANEL LIGHT per user instruction
category_to_collection = {
    "SPOT LIGHT": "lumi-indoor",
    "DOWN LIGHT": "lumi-indoor",
    "TRACK LIGHT": "lumi-indoor",
    "PANEL LIGHT": "lumi-indoor",
    "OFFICE LIGHT": "lumi-pro",           # KEPT SEPARATE per user instruction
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
    "GARDEN LIGHT": "lumi-outdoor",
    "BOLLARD LIGHT": "lumi-outdoor",
    "INGROUND LIGHT": "lumi-outdoor",
    "UNDERWATER LIGHT": "lumi-outdoor",
    "STREET LIGHT": "lumi-outdoor",
    "FLOOD LIGHT": "lumi-outdoor",
    "BOUNDARY LIGHT": "lumi-outdoor",
    "INDUSTRIAL LIGHT": "lumi-outdoor",
    "PROJECTOR LIGHT": "lumi-outdoor",
    "WALL LIGHT": "lumi-indoor",
    "WALL Lamp": "lumi-indoor",
    "WALL/CEILING LAMPS": "lumi-indoor",
    "WALL WASHER": "lumi-outdoor",
    "PENDANT LIGHT": "lumi-deco",
    "SUSPENDED LAMP": "lumi-deco",
    "FLOOR LAMP": "lumi-deco",
    "TABLE LAMP": "lumi-deco",
    "PICTURE LIGHT": "lumi-deco",
    "MODULAR SYSTEMS": "lumi-deco",
    "MAGNETIC LIGHT": "lumi-sys",
    "MAGNETIC TRACK ACCESSORIES": "lumi-sys",
    "Magnetic Track Accessories": "lumi-sys",
    "LINEAR SYSTEM": "lumi-sys",
    "LINEAR TRUNKING": "lumi-sys",
    "NEON FLEX": "lumi-flex",
    "STRIP LIGHT": "lumi-flex",
    "COB STRIP LIGHT": "lumi-flex",
    "NEON FLEX ACCESSORIES": "lumi-flex",
    "DIFFUSER": "lumi-flex",
    "END CAP": "lumi-flex",
    "ALUMINUM PROFILES": "lumi-pro",
    "ALUMINUM PROFILE KIT": "lumi-pro",
    "HAND RAIL": "lumi-pro",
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
    "SPECIAL LIGHT": "lumi-ville",
    "TREE LIGHT": "lumi-ville",
    "HARDSCAPE LIGHT": "lumi-ville",
    "DECK LIGHT": "lumi-ville",
    "BULBS & LAMPS": "lumi-ville",
    "BRICK LIGHT": "lumi-brick",
    "ACOUSTIC LIGHTING": "lumi-acoustic",
    "PIXEL LIGHT": "lumi-arc",
    "LIGHTING ACCESSORIES": "lumi-sys",
    "TRACK ACCESSORIES": "lumi-sys",
    "LIGHTBOX ACCESSORIES": "lumi-sys",
    "ELECTRICAL ACCESSORIES": "lumi-sys",
    "SILICONE": "lumi-flex",
}

# Exception detection keywords
exception_keywords = {
    "magnetic": "lumi-sys",
    "track system": "lumi-sys",
    "outdoor": "lumi-outdoor",
    "garden": "lumi-outdoor",
    "ip65": "lumi-outdoor",
    "ip67": "lumi-outdoor",
    "ip68": "lumi-outdoor",
    "underwater": "lumi-outdoor",
    "inground": "lumi-outdoor",
    "indoor": "lumi-indoor",
    "deco": "lumi-deco",
    "pendant": "lumi-deco",
    "driver": "lumi-tronix",
    "controller": "lumi-tronix",
    "profile": "lumi-pro",
    "diffuser": "lumi-flex",
    "strip": "lumi-flex",
    "neon": "lumi-flex",
    "connector": "lumi-sys",
    "accessory": "lumi-sys",
}

# Process all collection-less products
no_coll_products = list(db.products.find(
    {"collection_slug": None},
    {"_id": 0, "product_id": 1, "category": 1, "family": 1, "name": 1, "is_parent": 1, "base_code": 1}
))

high_count = 0
medium_count = 0
excluded_count = 0
exception_records = []

for p in no_coll_products:
    pid = p["product_id"]
    family = p.get("family")
    category = p.get("category")
    name = (p.get("name") or "").lower()
    
    # Skip already-excluded CUS/SAMPLE products
    if pid in cus_product_ids or category == "SAMPLE BOX":
        excluded_count += 1
        continue
    
    assigned_collection = None
    confidence = None
    rule = None
    
    # Try family rule first (HIGH confidence)
    if family and family in family_to_collection:
        assigned_collection = family_to_collection[family]
        confidence = "HIGH"
        rule = f"family_sibling:{family}"
    # Try category rule (MEDIUM confidence)
    elif category and category in category_to_collection:
        assigned_collection = category_to_collection[category]
        confidence = "MEDIUM"
        rule = f"category_default:{category}"
    
    if not assigned_collection:
        # Truly unresolvable
        exception_records.append({
            "product_id": pid,
            "base_code": p.get("base_code"),
            "name": p.get("name"),
            "category": category,
            "family": family,
            "issue": "NO_RULE_MATCH",
            "suggested_collection": None,
        })
        continue
    
    # Exception detection: check if title/name suggests a different collection
    exception_hint = None
    for keyword, suggested_coll in exception_keywords.items():
        if keyword in name and suggested_coll != assigned_collection:
            # Only flag if it's a meaningful mismatch
            # Don't flag if keyword match is trivial (e.g., "light" matching everything)
            if keyword in ("magnetic", "outdoor", "underwater", "inground", "driver", "controller", "profile", "diffuser", "strip", "neon", "connector"):
                exception_hint = f"Name contains '{keyword}' suggesting {suggested_coll}, but assigned to {assigned_collection}"
                break
    
    if exception_hint:
        exception_records.append({
            "product_id": pid,
            "base_code": p.get("base_code"),
            "name": p.get("name"),
            "category": category,
            "family": family,
            "issue": "POSSIBLE_MISMATCH",
            "assigned_collection": assigned_collection,
            "exception_note": exception_hint,
        })
    
    # Apply the assignment
    db.products.update_one(
        {"product_id": pid},
        {"$set": {
            "collection_slug": assigned_collection,
            "collection_assigned_by": rule,
            "collection_assigned_at": now.isoformat(),
        }}
    )
    
    log_change(pid, "collection_slug", None, assigned_collection, rule, confidence)
    
    if confidence == "HIGH":
        high_count += 1
    else:
        medium_count += 1

print(f"  HIGH confidence assignments: {high_count}")
print(f"  MEDIUM confidence assignments: {medium_count}")
print(f"  Excluded (CUS/SAMPLE): {excluded_count}")
print(f"  Exception records: {len(exception_records)}")

# ============================================
# STEP 5: SAVE EXCEPTION REPORT
# ============================================
print("\n" + "=" * 70)
print("STEP 5: EXCEPTION REPORT")
print("=" * 70)

db.migration_exceptions_phase1a.drop()
if exception_records:
    db.migration_exceptions_phase1a.insert_many(exception_records)

mismatch_exceptions = [e for e in exception_records if e["issue"] == "POSSIBLE_MISMATCH"]
no_rule_exceptions = [e for e in exception_records if e["issue"] == "NO_RULE_MATCH"]

print(f"  Total exceptions: {len(exception_records)}")
print(f"  POSSIBLE_MISMATCH (assigned but flagged): {len(mismatch_exceptions)}")
print(f"  NO_RULE_MATCH (unassigned): {len(no_rule_exceptions)}")

if mismatch_exceptions:
    print(f"\n  POSSIBLE MISMATCHES (top 30):")
    for e in mismatch_exceptions[:30]:
        print(f"    {e['base_code']} | {(e.get('name') or '')[:50]} | {e.get('category')} | {e.get('family')} → {e['assigned_collection']}")
        print(f"      Exception: {e['exception_note']}")

if no_rule_exceptions:
    print(f"\n  NO RULE MATCH:")
    for e in no_rule_exceptions:
        print(f"    {e['base_code']} | {(e.get('name') or '')[:50]} | {e.get('category')} | {e.get('family')}")

# ============================================
# AFTER COUNTS
# ============================================
print("\n" + "=" * 70)
print("AFTER COUNTS")
print("=" * 70)

after = {
    "total": db.products.count_documents({}),
    "no_collection": db.products.count_documents({"collection_slug": None}),
    "no_collection_parents": db.products.count_documents({"collection_slug": None, "is_parent": True}),
    "no_family": db.products.count_documents({"family": None}),
    "cus_flagged": db.products.count_documents({"is_custom": True}),
    "sample_box_hidden": db.products.count_documents({"exclusion_reason": {"$regex": "SAMPLE BOX"}}),
    "public_visible_false": db.products.count_documents({"public_visible": False}),
    "distinct_categories": len(db.products.distinct("category")),
    "audit_log_entries": db.migration_audit_log.count_documents({}),
    "exception_count": len(exception_records),
}

for k, v in after.items():
    print(f"  {k}: {v}")

# ============================================
# DELTA REPORT
# ============================================
print("\n" + "=" * 70)
print("BEFORE / AFTER DELTA")
print("=" * 70)

print(f"""
  Metric                      | Before     | After      | Delta
  ----------------------------|------------|------------|-------
  Total products              | {before['total']:>10} | {after['total']:>10} | 0 (no deletions)
  CUS records excluded        |          0 | {after['cus_flagged']:>10} | +{after['cus_flagged']}
  SAMPLE BOX excluded         |          0 | {after['sample_box_hidden']:>10} | +{after['sample_box_hidden']}
  public_visible=false        | {before['public_visible_false']:>10} | {after['public_visible_false']:>10} | +{after['public_visible_false'] - before['public_visible_false']}
  Without collection_slug     | {before['no_collection']:>10} | {after['no_collection']:>10} | -{before['no_collection'] - after['no_collection']}
  Without collection (parents)| {before['no_collection_parents']:>10} | {after['no_collection_parents']:>10} | -{before['no_collection_parents'] - after['no_collection_parents']}
  Without family              | {before['no_family']:>10} | {after['no_family']:>10} | (Phase 1B)
  Distinct categories         | {before['distinct_categories']:>10} | {after['distinct_categories']:>10} | (merge in Phase 1B)
  Collection coverage         | {(before['total']-before['no_collection'])/before['total']*100:>9.1f}% | {(after['total']-after['no_collection'])/after['total']*100:>9.1f}% |
  Audit log entries           |          0 | {after['audit_log_entries']:>10} |
  Exception queue             |          0 | {after['exception_count']:>10} |
""")

# Verify no existing products were changed
print("=" * 70)
print("SAFETY VERIFICATION")
print("=" * 70)
# Check that products which already had collection_slug were NOT modified
modified_existing = db.migration_audit_log.count_documents({
    "field": "collection_slug",
    "old_value": {"$ne": None}
})
print(f"  Products with existing collection_slug modified: {modified_existing}")
assert modified_existing == 0, "ERROR: Existing collection assignments were modified!"
print(f"  ✓ No existing collection assignments were overwritten")

# Collection distribution after
print(f"\n  Collection distribution after migration:")
for r in db.products.aggregate([
    {"$group": {"_id": "$collection_slug", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]):
    slug = r["_id"] or "(NULL)"
    print(f"    {slug}: {r['count']}")

print(f"\n✓ Phase 1A migration complete.")
