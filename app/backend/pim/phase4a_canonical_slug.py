"""
Phase 4A: Compute canonical_slug for all search_documents.

Rules:
- If family_slug is unique (only 1 doc with that slug): canonical_slug = family_slug
- If family_slug is shared by multiple docs: canonical_slug = family_slug + "-" + base_code.lower()
- If base_code is None: canonical_slug = family_slug + "-" + product_id[:8]
"""
import pymongo
import os
from collections import Counter

client = pymongo.MongoClient(os.environ.get("MONGO_URL"))
db = client[os.environ.get("DB_NAME", "lumibright_cms")]

print("Phase 4A: Computing canonical_slug for search_documents...")

# Step 1: Count occurrences of each family_slug
all_docs = list(db.search_documents.find({}, {"_id": 1, "family_slug": 1, "base_code": 1, "product_id": 1}))
slug_counts = Counter(doc["family_slug"] for doc in all_docs)

unique_slugs = {slug for slug, count in slug_counts.items() if count == 1}
duplicate_slugs = {slug for slug, count in slug_counts.items() if count > 1}

print(f"  Total docs: {len(all_docs)}")
print(f"  Unique slugs (keep as-is): {len(unique_slugs)}")
print(f"  Duplicate slugs (need disambiguation): {len(duplicate_slugs)}")

# Step 2: Compute canonical_slug and batch update
from pymongo import UpdateOne

ops = []
canonical_seen = set()
conflicts = 0

for doc in all_docs:
    family_slug = doc["family_slug"]
    base_code = doc.get("base_code")
    product_id = doc["product_id"]

    if family_slug in unique_slugs:
        canonical = family_slug
    elif base_code:
        canonical = f"{family_slug}-{base_code.lower()}"
    else:
        canonical = f"{family_slug}-{product_id[:8]}"

    # Ensure uniqueness even after disambiguation
    if canonical in canonical_seen:
        canonical = f"{canonical}-{product_id[:8]}"
        conflicts += 1
    canonical_seen.add(canonical)

    ops.append(UpdateOne(
        {"_id": doc["_id"]},
        {"$set": {"canonical_slug": canonical}}
    ))

if conflicts:
    print(f"  Extra conflicts resolved with product_id suffix: {conflicts}")

# Step 3: Execute bulk update
if ops:
    result = db.search_documents.bulk_write(ops)
    print(f"  Updated: {result.modified_count} documents")

# Step 4: Create index on canonical_slug
db.search_documents.create_index("canonical_slug", unique=True)
print("  Index created on canonical_slug (unique)")

# Step 5: Verify
total_canonical = len(db.search_documents.distinct("canonical_slug"))
print(f"\n  Verification: {total_canonical} unique canonical_slugs out of {len(all_docs)} docs")

# Show examples
print("\n  Examples of disambiguated slugs:")
for slug in ["spot", "wall", "modular"]:
    samples = list(db.search_documents.find(
        {"family_slug": slug},
        {"_id": 0, "canonical_slug": 1, "family": 1, "base_code": 1}
    ).limit(3))
    for s in samples:
        print(f"    {s['canonical_slug']} (family={s['family']}, base={s.get('base_code')})")

print("\nPhase 4A: canonical_slug migration complete.")
