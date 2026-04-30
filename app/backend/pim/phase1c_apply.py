"""
Phase 1C: Variant Linkage Repair
1. Link variants to parents by exact base_code (HIGH confidence)
2. Link variants to parents by family match (MEDIUM confidence)  
3. Promote best-candidate variant to parent for parentless families
4. Link remaining orphans to promoted parents
5. Update parent sku_count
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
    "parents": db.products.count_documents({"is_parent": True}),
    "variants": db.products.count_documents({"is_parent": {"$ne": True}}),
    "linked_variants": db.products.count_documents({"parent_id": {"$exists": True, "$ne": None}}),
    "parents_with_sku": db.products.count_documents({"is_parent": True, "sku_count": {"$gt": 0}}),
    "parents_without_sku": db.products.count_documents({"is_parent": True, "$or": [{"sku_count": 0}, {"sku_count": None}, {"sku_count": {"$exists": False}}]}),
}
for k, v in before.items():
    print(f"  {k}: {v}")

# ============================================
# STEP 1: BUILD PARENT LOOKUP
# ============================================
print("\n" + "=" * 70)
print("STEP 1: BUILD PARENT LOOKUP")
print("=" * 70)

# parent base_code → parent info
parent_by_bc = {}
parent_by_family = defaultdict(list)

for doc in db.products.find(
    {"is_parent": True},
    {"_id": 0, "product_id": 1, "base_code": 1, "family": 1, "name": 1}
):
    bc = (doc.get("base_code") or "").strip()
    fam = doc.get("family")
    if bc:
        parent_by_bc[bc] = doc["product_id"]
    if fam:
        parent_by_family[fam].append(doc["product_id"])

print(f"  Parent base_codes: {len(parent_by_bc)}")
print(f"  Parent families: {len(parent_by_family)}")

# ============================================
# STEP 2: LINK VARIANTS → PARENTS
# ============================================
print("\n" + "=" * 70)
print("STEP 2: LINK VARIANTS TO PARENTS")
print("=" * 70)

# Batch: group variants by their linkage target
# Use update_many for efficiency

# Strategy A: exact base_code match (bulk update per base_code)
print("  Phase A: Exact base_code matches...")
exact_count = 0
for bc, parent_pid in parent_by_bc.items():
    result = db.products.update_many(
        {"base_code": bc, "is_parent": {"$ne": True}, "parent_id": {"$exists": False}},
        {"$set": {
            "parent_id": parent_pid,
            "linkage_method": "exact_base_code",
            "linked_at": now.isoformat(),
        }}
    )
    exact_count += result.modified_count

print(f"  Exact base_code linked: {exact_count}")

# Strategy B: family match for remaining unlinked variants
print("  Phase B: Family-based matches...")
family_count = 0
unlinked = list(db.products.find(
    {"is_parent": {"$ne": True}, "parent_id": {"$exists": False}, "family": {"$ne": None}},
    {"_id": 0, "product_id": 1, "family": 1}
))

family_batch = defaultdict(list)
for doc in unlinked:
    fam = doc["family"]
    if fam in parent_by_family:
        family_batch[fam].append(doc["product_id"])

for fam, variant_pids in family_batch.items():
    parent_pid = parent_by_family[fam][0]  # Link to first parent in family
    result = db.products.update_many(
        {"product_id": {"$in": variant_pids}},
        {"$set": {
            "parent_id": parent_pid,
            "linkage_method": "family_match",
            "linked_at": now.isoformat(),
        }}
    )
    family_count += result.modified_count

print(f"  Family-based linked: {family_count}")

# ============================================
# STEP 3: PROMOTE PARENTS FOR PARENTLESS FAMILIES
# ============================================
print("\n" + "=" * 70)
print("STEP 3: PROMOTE PARENTS FOR PARENTLESS FAMILIES")
print("=" * 70)

# Find families with variants but no parent
orphan_variants = list(db.products.find(
    {"is_parent": {"$ne": True}, "parent_id": {"$exists": False}},
    {"_id": 0, "product_id": 1, "base_code": 1, "name": 1, "family": 1,
     "primary_image": 1, "description": 1}
))

# Group by family
orphan_by_family = defaultdict(list)
for doc in orphan_variants:
    fam = doc.get("family") or "(no family)"
    orphan_by_family[fam].append(doc)

promoted_count = 0
promoted_linked = 0
promote_details = []

for fam, variants in orphan_by_family.items():
    if fam == "(no family)" or len(variants) < 1:
        continue
    
    # Pick best candidate for promotion:
    # Prefer: has image > has description > alphabetically first base_code
    candidates = sorted(variants, key=lambda v: (
        0 if v.get("primary_image") and v["primary_image"] != "/product-images/placeholder.jpg" else 1,
        0 if v.get("description") else 1,
        v.get("base_code") or "ZZZZ",
    ))
    
    promoted = candidates[0]
    remaining = candidates[1:]
    
    # Promote to parent
    db.products.update_one(
        {"product_id": promoted["product_id"]},
        {"$set": {
            "is_parent": True,
            "promoted_to_parent": True,
            "promoted_at": now.isoformat(),
            "promotion_reason": "auto_promoted_parentless_family",
        }}
    )
    promoted_count += 1
    
    # Link remaining variants to the new parent
    if remaining:
        remaining_pids = [v["product_id"] for v in remaining]
        result = db.products.update_many(
            {"product_id": {"$in": remaining_pids}},
            {"$set": {
                "parent_id": promoted["product_id"],
                "linkage_method": "promoted_parent",
                "linked_at": now.isoformat(),
            }}
        )
        promoted_linked += result.modified_count
    
    if promoted_count <= 20:
        promote_details.append(f"  {fam}: promoted {promoted.get('base_code','?')} as parent, {len(remaining)} variants linked")

print(f"  Families with promoted parents: {promoted_count}")
print(f"  Variants linked to promoted parents: {promoted_linked}")
for d in promote_details:
    print(d)
if promoted_count > 20:
    print(f"  ... and {promoted_count - 20} more")

# ============================================
# STEP 4: UPDATE PARENT SKU COUNTS
# ============================================
print("\n" + "=" * 70)
print("STEP 4: UPDATE PARENT SKU COUNTS")
print("=" * 70)

# Count variants per parent using aggregation
variant_counts = list(db.products.aggregate([
    {"$match": {"parent_id": {"$exists": True, "$ne": None}}},
    {"$group": {"_id": "$parent_id", "count": {"$sum": 1}}},
]))

sku_updated = 0
for vc in variant_counts:
    parent_pid = vc["_id"]
    count = vc["count"]
    result = db.products.update_one(
        {"product_id": parent_pid},
        {"$set": {"sku_count": count, "variant_count_updated_at": now.isoformat()}}
    )
    sku_updated += result.modified_count

# Also count variants by same base_code for parents without parent_id linkage
# (parents whose variants share their base_code directly)
for doc in db.products.find({"is_parent": True, "sku_count": {"$in": [0, None]}}, {"_id": 0, "product_id": 1, "base_code": 1}):
    bc = (doc.get("base_code") or "").strip()
    if bc:
        count = db.products.count_documents({"base_code": bc, "is_parent": {"$ne": True}})
        if count > 0:
            db.products.update_one(
                {"product_id": doc["product_id"]},
                {"$set": {"sku_count": count, "variant_count_updated_at": now.isoformat()}}
            )
            sku_updated += 1

print(f"  Parents with sku_count updated: {sku_updated}")

# ============================================
# STEP 5: FINAL ORPHAN COUNT
# ============================================
print("\n" + "=" * 70)
print("STEP 5: REMAINING ORPHANS")
print("=" * 70)

remaining_orphans = db.products.count_documents({
    "is_parent": {"$ne": True},
    "parent_id": {"$exists": False}
})
print(f"  Remaining unlinked variants: {remaining_orphans}")

if remaining_orphans > 0:
    # Save to queue
    orphan_list = list(db.products.find(
        {"is_parent": {"$ne": True}, "parent_id": {"$exists": False}},
        {"_id": 0, "product_id": 1, "base_code": 1, "name": 1, "family": 1, "category": 1, "collection_slug": 1}
    ).limit(50))
    
    db.migration_orphan_variants_phase1c.drop()
    db.migration_orphan_variants_phase1c.insert_many([
        {**o, "queue_reason": "no_parent_found", "queued_at": now.isoformat()}
        for o in orphan_list
    ])
    
    orphan_cats = Counter(o.get("family") for o in orphan_list)
    print(f"  By family:")
    for fam, cnt in orphan_cats.most_common(10):
        print(f"    {fam}: {cnt}")

# ============================================
# AFTER COUNTS
# ============================================
print("\n" + "=" * 70)
print("AFTER COUNTS")
print("=" * 70)

after = {
    "total": db.products.count_documents({}),
    "parents": db.products.count_documents({"is_parent": True}),
    "variants": db.products.count_documents({"is_parent": {"$ne": True}}),
    "linked_variants": db.products.count_documents({"parent_id": {"$exists": True, "$ne": None}}),
    "parents_with_sku": db.products.count_documents({"is_parent": True, "sku_count": {"$gt": 0}}),
    "parents_without_sku": db.products.count_documents({"is_parent": True, "$or": [{"sku_count": 0}, {"sku_count": None}, {"sku_count": {"$exists": False}}]}),
    "promoted_parents": db.products.count_documents({"promoted_to_parent": True}),
}
for k, v in after.items():
    print(f"  {k}: {v}")

# ============================================
# DELTA
# ============================================
print("\n" + "=" * 70)
print("BEFORE / AFTER DELTA")
print("=" * 70)
print(f"""
  Metric                    | Before     | After      | Delta
  --------------------------|------------|------------|-------
  Total products            | {before['total']:>10} | {after['total']:>10} | 0
  Parents                   | {before['parents']:>10} | {after['parents']:>10} | +{after['parents'] - before['parents']}
  Variants                  | {before['variants']:>10} | {after['variants']:>10} | -{before['variants'] - after['variants']}
  Linked variants           | {before['linked_variants']:>10} | {after['linked_variants']:>10} | +{after['linked_variants']}
  Parents with sku_count>0  | {before['parents_with_sku']:>10} | {after['parents_with_sku']:>10} | +{after['parents_with_sku']}
  Parents with sku_count=0  | {before['parents_without_sku']:>10} | {after['parents_without_sku']:>10} | -{before['parents_without_sku'] - after['parents_without_sku']}
  Promoted to parent        |          0 | {after['promoted_parents']:>10} | +{after['promoted_parents']}
  Remaining orphan variants |          - | {remaining_orphans:>10} |
""")

# Linkage method distribution
print("  Linkage method distribution:")
for r in db.products.aggregate([
    {"$match": {"parent_id": {"$exists": True}}},
    {"$group": {"_id": "$linkage_method", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]):
    print(f"    {r['_id']}: {r['count']}")

# Parent sku_count distribution
print("\n  Parent sku_count distribution:")
for r in db.products.aggregate([
    {"$match": {"is_parent": True}},
    {"$bucket": {
        "groupBy": "$sku_count",
        "boundaries": [0, 1, 6, 11, 21, 51, 1000],
        "default": "unknown",
        "output": {"count": {"$sum": 1}}
    }}
]):
    print(f"    {r['_id']}: {r['count']} parents")

print(f"\n  Phase 1C migration complete.")
