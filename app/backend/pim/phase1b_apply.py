"""
Phase 1B Migration Script
1. Family recovery (11,472 familyless → 93.8% resolved)
2. Object class assignment (all products)
3. Category normalization (80 → 55 canonical)
4. Mounting type fixes
5. Outdoor wall light exceptions from Phase 1A
6. Populate family_registry
"""
import os
import re
from datetime import datetime, timezone
from pymongo import MongoClient
from collections import Counter, defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
now = datetime.now(timezone.utc)

# ============================================
# BEFORE COUNTS
# ============================================
print("=" * 70)
print("BEFORE COUNTS")
print("=" * 70)

before = {
    "total": db.products.count_documents({}),
    "no_family": db.products.count_documents({"family": None}),
    "no_family_parents": db.products.count_documents({"family": None, "is_parent": True}),
    "no_object_class": db.products.count_documents({"object_class": {"$exists": False}}),
    "no_primary_category": db.products.count_documents({"primary_category": {"$exists": False}}),
    "distinct_categories": len(db.products.distinct("category")),
    "celling_mounted": db.products.count_documents({"mounting_type_slug": "celling-mounted"}),
}
for k, v in before.items():
    print(f"  {k}: {v}")

# ============================================
# LOAD TAXONOMY MAPS
# ============================================
print("\n" + "=" * 70)
print("LOADING TAXONOMY MAPS")
print("=" * 70)

# Category merge map
cat_merge = {}
for doc in db.taxonomy_category_merge_map.find({}, {"_id": 0}):
    cat_merge[doc["current_value"]] = {
        "slug": doc["canonical_slug"],
        "name": doc["canonical_name"],
        "object_class": doc["object_class"],
        "sub_type": doc["sub_type"],
    }
print(f"  Category merge map: {len(cat_merge)} entries")

# Mounting type fixes
mount_fixes = {}
for doc in db.taxonomy_mounting_types.find({}, {"_id": 0}):
    for old_slug in doc.get("merge_from", []):
        mount_fixes[old_slug] = doc["slug"]
print(f"  Mounting type fixes: {len(mount_fixes)} entries")

# ============================================
# STEP 1: FAMILY RECOVERY
# ============================================
print("\n" + "=" * 70)
print("STEP 1: FAMILY RECOVERY")
print("=" * 70)

# Build lookup: base_code → family (from products WITH family)
full_lookup = defaultdict(Counter)
for doc in db.products.find(
    {"family": {"$ne": None}},
    {"_id": 0, "base_code": 1, "family": 1}
):
    bc = (doc.get("base_code") or "").strip()
    if not bc:
        continue
    full_lookup[bc][doc["family"]] += 1
    base = bc.split(".")[0].split("-")[0].strip()
    if base and base != bc:
        full_lookup[base][doc["family"]] += 1

print(f"  Family lookup: {len(full_lookup)} entries")

# Process familyless products
no_fam = list(db.products.find(
    {"family": None},
    {"_id": 0, "product_id": 1, "base_code": 1, "name": 1, "category": 1,
     "collection_slug": 1, "is_parent": 1}
))

family_stats = Counter()
family_updates = []  # (product_id, family, method, confidence)
manual_queue = []

for p in no_fam:
    pid = p["product_id"]
    bc = (p.get("base_code") or "").strip()
    name = (p.get("name") or "").strip()
    code = bc if bc else name

    if not code:
        manual_queue.append(p)
        family_stats["no_data"] += 1
        continue

    # Step 1: Exact code lookup
    if code in full_lookup:
        top_fam = full_lookup[code].most_common(1)[0][0]
        family_updates.append((pid, top_fam, "exact_code", "HIGH"))
        family_stats["exact_code"] += 1
        continue

    # Step 2: Stripped code
    base = re.split(r'[.\-\s]', code)[0].strip()
    if base and base in full_lookup:
        top_fam = full_lookup[base].most_common(1)[0][0]
        family_updates.append((pid, top_fam, "stripped_code", "HIGH"))
        family_stats["stripped_code"] += 1
        continue

    # Step 3: LD model cluster
    if code.startswith("LD"):
        m = re.match(r'^(LD\d{4,6})', code)
        if m:
            model = m.group(1)
            family_updates.append((pid, f"DECO-{model}", "ld_model_cluster", "MEDIUM"))
            family_stats["ld_model_cluster"] += 1
            continue

    # Step 4: Brand name extraction
    name_upper = name.upper() if name else ""
    extracted = False
    for brand in ["LUMIBRIGHT", "LUMISYS", "LUMIPRO", "ARCUS", "LUMIVILLE", "LUMIDECO"]:
        if name_upper.startswith(brand):
            tokens = name_upper[len(brand):].strip().split()
            if tokens:
                candidate = tokens[0]
                if not re.match(r'^[\d]', candidate) and len(candidate) >= 3:
                    if candidate not in ("LED", "SERIES", "WITH", "FOR", "AND", "THE", "IP20", "IP44", "IP54", "IP65", "IP67", "IP68"):
                        family_updates.append((pid, candidate, "brand_name_extract", "MEDIUM"))
                        family_stats["brand_name_extract"] += 1
                        extracted = True
                        break
    if extracted:
        continue

    # Unresolved → manual queue
    manual_queue.append(p)
    family_stats["manual_queue"] += 1

# Apply family updates
print(f"  Applying {len(family_updates)} family assignments...")
for pid, fam, method, confidence in family_updates:
    db.products.update_one(
        {"product_id": pid},
        {"$set": {
            "family": fam,
            "family_assigned_by": method,
            "family_assigned_at": now.isoformat(),
        }}
    )

for method, count in family_stats.most_common():
    print(f"  {method}: {count}")

# ============================================
# STEP 2: OBJECT CLASS + CATEGORY NORMALIZATION
# ============================================
print("\n" + "=" * 70)
print("STEP 2: OBJECT CLASS + CATEGORY NORMALIZATION")
print("=" * 70)

obj_stats = Counter()
batch_ops = []

# Process ALL products
cursor = db.products.find(
    {},
    {"_id": 0, "product_id": 1, "category": 1, "object_class": 1, "primary_category": 1}
)

update_count = 0
for doc in cursor:
    pid = doc["product_id"]
    cat = doc.get("category")
    
    if cat and cat in cat_merge:
        mapping = cat_merge[cat]
        update_fields = {}
        
        # Set object_class if not already set
        if not doc.get("object_class"):
            update_fields["object_class"] = mapping["object_class"]
            update_fields["sub_object_class"] = mapping["sub_type"]
        
        # Set primary_category (normalized) if not already set
        if not doc.get("primary_category"):
            update_fields["primary_category"] = mapping["slug"]
            update_fields["primary_category_name"] = mapping["name"]
        
        if update_fields:
            db.products.update_one(
                {"product_id": pid},
                {"$set": update_fields}
            )
            obj_stats[mapping["object_class"]] += 1
            update_count += 1
    elif cat:
        obj_stats["unmapped_category"] += 1

print(f"  Products updated with object_class + primary_category: {update_count}")
print(f"  Object class distribution:")
for cls, count in obj_stats.most_common():
    print(f"    {cls}: {count}")

# ============================================
# STEP 3: MOUNTING TYPE FIXES
# ============================================
print("\n" + "=" * 70)
print("STEP 3: MOUNTING TYPE FIXES")
print("=" * 70)

mount_count = 0
for old_slug, new_slug in mount_fixes.items():
    result = db.products.update_many(
        {"mounting_type_slug": old_slug},
        {"$set": {"mounting_type_slug": new_slug}}
    )
    if result.modified_count > 0:
        print(f"  {old_slug} → {new_slug}: {result.modified_count} products")
        mount_count += result.modified_count

print(f"  Total mounting type fixes: {mount_count}")

# ============================================
# STEP 4: FIX 5 OUTDOOR WALL LIGHT EXCEPTIONS
# ============================================
print("\n" + "=" * 70)
print("STEP 4: OUTDOOR WALL LIGHT EXCEPTIONS")
print("=" * 70)

outdoor_exceptions = [
    "LB1019",     # LOKO IP67 INGROUND LIGHT
    "LBE40245",   # TONDO OUTDOOR WALL LIGHT
    "LBP40125",   # SPUN OUTDOOR WALL LIGHT
    "LB4316",     # ALEXIS OUTDOOR WALL LIGHT
    "LBT4011",    # POTRA OUTDOOR WALL RECESSED
]

outdoor_count = 0
for bc in outdoor_exceptions:
    result = db.products.update_many(
        {"base_code": bc, "collection_slug": "lumi-indoor"},
        {"$set": {
            "collection_slug": "lumi-outdoor",
            "collection_reassigned_by": "phase1a_exception_review",
            "collection_reassigned_at": now.isoformat(),
        }}
    )
    if result.modified_count > 0:
        print(f"  {bc} → lumi-outdoor: {result.modified_count} products")
        outdoor_count += result.modified_count

print(f"  Total outdoor reassignments: {outdoor_count}")

# ============================================
# STEP 5: POPULATE FAMILY REGISTRY
# ============================================
print("\n" + "=" * 70)
print("STEP 5: POPULATE FAMILY REGISTRY")
print("=" * 70)

pipeline = [
    {"$match": {"family": {"$ne": None}, "public_visible": {"$ne": False}}},
    {"$group": {
        "_id": "$family",
        "product_count": {"$sum": 1},
        "parent_count": {"$sum": {"$cond": [{"$eq": ["$is_parent", True]}, 1, 0]}},
        "collections": {"$addToSet": "$collection_slug"},
        "categories": {"$addToSet": "$category"},
        "object_classes": {"$addToSet": "$object_class"},
    }},
    {"$sort": {"product_count": -1}},
]

family_entries = []
for r in db.products.aggregate(pipeline):
    fam_name = r["_id"]
    fam_slug = re.sub(r'[^a-z0-9]+', '-', fam_name.lower()).strip('-')
    
    colls = sorted([c for c in r["collections"] if c])
    cats = sorted([c for c in r["categories"] if c])
    obj_classes = [c for c in r["object_classes"] if c]
    
    primary_coll = colls[0] if colls else None
    primary_cat = cats[0] if cats else None
    primary_obj = obj_classes[0] if obj_classes else None
    
    family_entries.append({
        "family_slug": fam_slug,
        "family_name": fam_name,
        "primary_collection": primary_coll,
        "primary_category": primary_cat,
        "primary_object_class": primary_obj,
        "product_count": r["product_count"],
        "parent_count": r["parent_count"],
        "collections": colls,
        "categories": cats,
        "status": "auto_generated",
        "created_at": now.isoformat(),
    })

db.family_registry.drop()
if family_entries:
    db.family_registry.insert_many(family_entries)
print(f"  Family registry populated: {len(family_entries)} families")

# ============================================
# STEP 6: SAVE MANUAL REVIEW QUEUE
# ============================================
print("\n" + "=" * 70)
print("STEP 6: MANUAL REVIEW QUEUE")
print("=" * 70)

db.migration_manual_queue_phase1b.drop()
if manual_queue:
    for p in manual_queue:
        p.pop("_id", None)
        p["queue_reason"] = "no_family_match"
        p["queued_at"] = now.isoformat()
    db.migration_manual_queue_phase1b.insert_many(manual_queue)

manual_cats = Counter(p.get("category") for p in manual_queue)
print(f"  Manual queue: {len(manual_queue)} products")
for cat, cnt in manual_cats.most_common(10):
    print(f"    {cat}: {cnt}")

# ============================================
# AFTER COUNTS
# ============================================
print("\n" + "=" * 70)
print("AFTER COUNTS")
print("=" * 70)

after = {
    "total": db.products.count_documents({}),
    "no_family": db.products.count_documents({"family": None}),
    "no_family_parents": db.products.count_documents({"family": None, "is_parent": True}),
    "no_object_class": db.products.count_documents({"object_class": {"$exists": False}}),
    "no_primary_category": db.products.count_documents({"primary_category": {"$exists": False}}),
    "distinct_categories": len(db.products.distinct("category")),
    "distinct_primary_categories": len(db.products.distinct("primary_category")),
    "celling_mounted": db.products.count_documents({"mounting_type_slug": "celling-mounted"}),
    "family_registry_count": db.family_registry.count_documents({}),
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
  Metric                        | Before     | After      | Delta
  ------------------------------|------------|------------|-------
  Total products                | {before['total']:>10} | {after['total']:>10} | 0
  Without family                | {before['no_family']:>10} | {after['no_family']:>10} | -{before['no_family'] - after['no_family']}
  Without family (parents)      | {before['no_family_parents']:>10} | {after['no_family_parents']:>10} | -{before['no_family_parents'] - after['no_family_parents']}
  Without object_class          | {before['no_object_class']:>10} | {after['no_object_class']:>10} | -{before['no_object_class'] - after['no_object_class']}
  Without primary_category      | {before['no_primary_category']:>10} | {after['no_primary_category']:>10} | -{before['no_primary_category'] - after['no_primary_category']}
  Distinct categories (raw)     | {before['distinct_categories']:>10} | {after['distinct_categories']:>10} | 0 (raw preserved)
  Distinct primary_category     |          - | {after['distinct_primary_categories']:>10} | NEW
  celling-mounted typo          | {before['celling_mounted']:>10} | {after['celling_mounted']:>10} | -{before['celling_mounted'] - after['celling_mounted']}
  Family registry               |          0 | {after['family_registry_count']:>10} |
  Manual review queue           |          0 | {len(manual_queue):>10} |
  Family recovery rate          |          - | {(before['no_family'] - after['no_family'])/before['no_family']*100:>9.1f}% |
""")

# Object class distribution
print("  Object class distribution (all products):")
for r in db.products.aggregate([
    {"$group": {"_id": "$object_class", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]):
    cls = r["_id"] or "(none)"
    print(f"    {cls}: {r['count']}")

print(f"\n  Phase 1B migration complete.")
