"""
Phase 2B: Build search_documents collection (denormalized, facet-ready)
+ Phase 2C: Create MongoDB indexes for facet queries

One document per PARENT product for the public grid.
Excluded: public_visible=false, CUS, SAMPLE BOX.
All fields are normalized backend fields — no frontend inference.
"""
import os
import re
from datetime import datetime, timezone
from pymongo import MongoClient, UpdateOne, ASCENDING, DESCENDING
from collections import Counter, defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
now = datetime.now(timezone.utc)

# ============================================
# PART B: BUILD SEARCH DOCUMENTS
# ============================================
print("=" * 70)
print("PART B: BUILD SEARCH_DOCUMENTS COLLECTION")
print("=" * 70)

# Query: all PARENT products that are publicly visible
query = {
    "is_parent": True,
    "public_visible": {"$ne": False},
}
parent_count = db.products.count_documents(query)
print(f"  Public parents to index: {parent_count}")

# Build variant aggregation: for each parent, collect variant attribute ranges
print("  Building variant attribute ranges...")
variant_attrs = defaultdict(lambda: {
    "wattages": set(), "ccts": set(), "beam_angles": set(),
    "finishes": set(), "ip_ratings": set(), "cri_values": set(),
    "variant_count": 0
})

for doc in db.products.find(
    {"is_parent": {"$ne": True}, "parent_id": {"$exists": True}},
    {"_id": 0, "parent_id": 1, "power_numeric": 1, "cct_values": 1,
     "beam_angle_numeric": 1, "body_finish_normalized": 1,
     "ip_rating_normalized": 1, "cri_numeric": 1}
):
    pid = doc.get("parent_id")
    if not pid:
        continue
    va = variant_attrs[pid]
    va["variant_count"] += 1
    if doc.get("power_numeric"):
        va["wattages"].add(doc["power_numeric"])
    for cct in (doc.get("cct_values") or []):
        va["ccts"].add(cct)
    if doc.get("beam_angle_numeric"):
        va["beam_angles"].add(doc["beam_angle_numeric"])
    if doc.get("body_finish_normalized"):
        va["finishes"].add(doc["body_finish_normalized"])
    if doc.get("ip_rating_normalized"):
        va["ip_ratings"].add(doc["ip_rating_normalized"])
    if doc.get("cri_numeric"):
        va["cri_values"].add(doc["cri_numeric"])

print(f"  Variant attrs computed for {len(variant_attrs)} parents")

# Build search documents
print("  Building search documents...")
search_docs = []

for doc in db.products.find(query, {"_id": 0}):
    pid = doc.get("product_id")
    va = variant_attrs.get(pid, {})

    # Merge parent values with variant ranges
    wattages = sorted(va.get("wattages", set()))
    if doc.get("power_numeric") and doc["power_numeric"] not in wattages:
        wattages.append(doc["power_numeric"])
        wattages.sort()

    ccts = sorted(va.get("ccts", set()))
    for c in (doc.get("cct_values") or []):
        if c not in ccts:
            ccts.append(c)
    ccts.sort()

    beam_angles = sorted(va.get("beam_angles", set()))
    if doc.get("beam_angle_numeric") and doc["beam_angle_numeric"] not in beam_angles:
        beam_angles.append(doc["beam_angle_numeric"])
        beam_angles.sort()

    finishes = sorted(va.get("finishes", set()))
    if doc.get("body_finish_normalized") and doc["body_finish_normalized"] not in finishes:
        finishes.append(doc["body_finish_normalized"])
        finishes.sort()

    ip_ratings = sorted(va.get("ip_ratings", set()))
    if doc.get("ip_rating_normalized") and doc["ip_rating_normalized"] not in ip_ratings:
        ip_ratings.append(doc["ip_rating_normalized"])
        ip_ratings.sort()

    cri_values = sorted(va.get("cri_values", set()))
    if doc.get("cri_numeric") and doc["cri_numeric"] not in cri_values:
        cri_values.append(doc["cri_numeric"])
        cri_values.sort()

    search_doc = {
        # Identity
        "product_id": pid,
        "base_code": doc.get("base_code"),
        "name": doc.get("name"),
        "family": doc.get("family"),
        "family_slug": re.sub(r'[^a-z0-9]+', '-', (doc.get("family") or "unknown").lower()).strip('-'),

        # Taxonomy (normalized)
        "object_class": doc.get("object_class"),
        "sub_object_class": doc.get("sub_object_class"),
        "primary_collection": doc.get("collection_slug"),
        "primary_category": doc.get("primary_category"),
        "primary_category_name": doc.get("primary_category_name"),
        "mounting_type_slug": doc.get("mounting_type_slug"),
        "application_slugs": doc.get("application_slugs") or [],

        # Filter fields (numeric, from parent + variant ranges)
        "power_numeric": doc.get("power_numeric"),
        "power_range": wattages,
        "lumen_numeric": doc.get("lumen_numeric"),
        "beam_angle_numeric": doc.get("beam_angle_numeric"),
        "beam_angle_range": beam_angles,
        "beam_angle_type": doc.get("beam_angle_type"),
        "cri_numeric": doc.get("cri_numeric"),
        "cri_range": cri_values,
        "cct_values": ccts,
        "ip_rating_normalized": doc.get("ip_rating_normalized"),
        "ip_rating_options": ip_ratings,
        "body_finish_normalized": doc.get("body_finish_normalized"),
        "body_finish_options": finishes,
        "input_voltage_normalized": doc.get("input_voltage_normalized"),

        # Display
        "primary_image": doc.get("primary_image"),
        "description": (doc.get("description") or "")[:500],

        # Variant info
        "variant_count": va.get("variant_count", 0) or doc.get("sku_count", 0),
        "has_variants": (va.get("variant_count", 0) or doc.get("sku_count", 0)) > 0,

        # Searchable text (for text search)
        "searchable_text": " ".join(filter(None, [
            doc.get("name"), doc.get("family"), doc.get("base_code"),
            doc.get("category"), doc.get("description", "")[:200],
        ])).lower(),

        # Metadata
        "indexed_at": now.isoformat(),
    }
    search_docs.append(search_doc)

# Write to search_documents collection
print(f"  Writing {len(search_docs)} search documents...")
db.search_documents.drop()
if search_docs:
    # Insert in batches
    BATCH = 2000
    for i in range(0, len(search_docs), BATCH):
        db.search_documents.insert_many(search_docs[i:i+BATCH])
        print(f"    Inserted {min(i+BATCH, len(search_docs))}/{len(search_docs)}")

print(f"  Search documents created: {db.search_documents.count_documents({})}")

# ============================================
# PART C: CREATE INDEXES
# ============================================
print("\n" + "=" * 70)
print("PART C: CREATE MONGODB INDEXES")
print("=" * 70)

# Compound indexes for common filter queries
indexes = [
    ("collection_category", [("primary_collection", ASCENDING), ("primary_category", ASCENDING)]),
    ("object_class", [("object_class", ASCENDING)]),
    ("family_slug", [("family_slug", ASCENDING)]),
    ("mounting_type", [("mounting_type_slug", ASCENDING)]),
    ("power_range", [("power_numeric", ASCENDING)]),
    ("beam_angle_range", [("beam_angle_numeric", ASCENDING)]),
    ("cri_range", [("cri_numeric", ASCENDING)]),
    ("ip_rating", [("ip_rating_normalized", ASCENDING)]),
    ("cct_values", [("cct_values", ASCENDING)]),
    ("body_finish", [("body_finish_normalized", ASCENDING)]),
    ("input_voltage", [("input_voltage_normalized", ASCENDING)]),
    ("variant_count", [("variant_count", DESCENDING)]),
]

for name, keys in indexes:
    db.search_documents.create_index(keys, name=name)
    print(f"  Created index: {name}")

# Text index for search
db.search_documents.create_index(
    [("searchable_text", "text")],
    name="text_search"
)
print(f"  Created text index: text_search")

# ============================================
# FACET SCHEMA REPORT
# ============================================
print("\n" + "=" * 70)
print("FILTER SCHEMA — BACKEND FIELDS POWERING EACH FILTER")
print("=" * 70)

total_docs = db.search_documents.count_documents({})

facet_report = [
    ("Collection", "primary_collection", "slug enum", "primary_collection"),
    ("Category", "primary_category", "slug enum", "primary_category"),
    ("Object Class", "object_class", "slug enum", "object_class"),
    ("Family", "family_slug", "slug (from family_registry)", "family_slug"),
    ("Mounting Type", "mounting_type_slug", "slug enum", "mounting_type_slug"),
    ("Application", "application_slugs", "array of slugs", "application_slugs"),
    ("Wattage", "power_numeric + power_range", "numeric range", "power_numeric"),
    ("Lumen Output", "lumen_numeric", "numeric range", "lumen_numeric"),
    ("Beam Angle", "beam_angle_numeric + beam_angle_range", "numeric range", "beam_angle_numeric"),
    ("CRI", "cri_numeric + cri_range", "numeric enum (80,90,95)", "cri_numeric"),
    ("CCT", "cct_values", "numeric array (2700-6500)", "cct_values"),
    ("IP Rating", "ip_rating_normalized + ip_rating_options", "enum", "ip_rating_normalized"),
    ("Body Finish", "body_finish_normalized + body_finish_options", "enum", "body_finish_normalized"),
    ("Input Voltage", "input_voltage_normalized", "enum", "input_voltage_normalized"),
]

print(f"\n  {'Filter Label':<20} {'Backend Field':<45} {'Type':<25} Coverage")
print(f"  {'-'*20} {'-'*45} {'-'*25} --------")
for label, field, dtype, count_field in facet_report:
    if count_field.endswith("_slugs"):
        count = db.search_documents.count_documents({count_field: {"$exists": True, "$ne": []}})
    else:
        count = db.search_documents.count_documents({count_field: {"$exists": True, "$ne": None}})
    pct = count / total_docs * 100 if total_docs else 0
    print(f"  {label:<20} {field:<45} {dtype:<25} {count:>5} ({pct:.0f}%)")

# Object-type-specific filter behavior
print("\n" + "=" * 70)
print("OBJECT-TYPE-SPECIFIC FILTER BEHAVIOR")
print("=" * 70)

for obj_class in ["luminaire", "light_engine", "system", "driver", "controller", "accessory", "profile", "diffuser"]:
    count = db.search_documents.count_documents({"object_class": obj_class})
    if count == 0:
        continue
    print(f"\n  {obj_class.upper()} ({count} parents):")
    
    relevant_filters = {
        "luminaire": ["power_numeric", "lumen_numeric", "beam_angle_numeric", "cri_numeric", "cct_values", "ip_rating_normalized", "body_finish_normalized", "mounting_type_slug"],
        "light_engine": ["power_numeric", "cct_values", "ip_rating_normalized", "input_voltage_normalized"],
        "system": ["mounting_type_slug", "body_finish_normalized"],
        "driver": ["power_numeric", "input_voltage_normalized"],
        "controller": ["input_voltage_normalized"],
        "accessory": ["body_finish_normalized"],
        "profile": ["body_finish_normalized"],
        "diffuser": [],
    }.get(obj_class, [])
    
    for field in relevant_filters:
        if field in ("cct_values",):
            fc = db.search_documents.count_documents({"object_class": obj_class, field: {"$exists": True, "$ne": []}})
        else:
            fc = db.search_documents.count_documents({"object_class": obj_class, field: {"$exists": True, "$ne": None}})
        pct = fc / count * 100 if count else 0
        print(f"    {field}: {fc}/{count} ({pct:.0f}%)")

# Records excluded from search
excluded = db.products.count_documents({"is_parent": True, "public_visible": False})
print(f"\n  Parents excluded from search (public_visible=false): {excluded}")

# Edge cases summary
print(f"\n" + "=" * 70)
print("EDGE CASES STILL PENDING REVIEW")
print("=" * 70)
edge_cases = {
    "Parents with 0 sku_count": db.products.count_documents({"is_parent": True, "sku_count": {"$in": [0, None]}}),
    "Orphan variants (no parent_id)": db.products.count_documents({"is_parent": {"$ne": True}, "parent_id": {"$exists": False}}),
    "Familyless products": db.products.count_documents({"family": None}),
    "Auto-promoted parents": db.products.count_documents({"promoted_to_parent": True}),
    "Medium-confidence family matches": db.products.count_documents({"family_assigned_by": {"$regex": "ld_model|brand_name"}}),
    "CUS excluded": db.products.count_documents({"is_custom": True}),
    "public_visible=false": db.products.count_documents({"public_visible": False}),
}
for label, count in edge_cases.items():
    print(f"  {label}: {count}")

print(f"\n  Phase 2 complete.")
