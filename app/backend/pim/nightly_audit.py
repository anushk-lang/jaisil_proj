"""
Nightly Audit Engine — Automated monitoring for PIM data integrity.
Runs 9 check categories and stores results in audit_reports collection.
Can be triggered via API endpoint or scheduled externally.
"""
import pymongo
import os
import re
from datetime import datetime, timezone

client = pymongo.MongoClient(os.environ.get("MONGO_URL"))
db = client[os.environ.get("DB_NAME", "lumibright_cms")]


def run_full_audit():
    """Run all audit checks and return structured report."""
    timestamp = datetime.now(timezone.utc).isoformat()
    checks = {}

    # 1. Familyless records
    familyless = list(db.products.find(
        {"family": None, "is_custom": {"$ne": True}},
        {"_id": 0, "product_id": 1, "name": 1, "base_code": 1}
    ).limit(20))
    familyless_count = db.products.count_documents({"family": None, "is_custom": {"$ne": True}})
    checks["familyless_records"] = {
        "status": "PASS" if familyless_count == 0 else "WARN",
        "count": familyless_count,
        "samples": familyless[:5],
        "description": "Products without family assignment",
    }

    # 2. Orphan variants
    orphan_count = db.products.count_documents(
        {"is_parent": {"$ne": True}, "parent_id": {"$exists": False}, "is_custom": {"$ne": True}}
    )
    checks["orphan_variants"] = {
        "status": "PASS" if orphan_count == 0 else "WARN",
        "count": orphan_count,
        "description": "Variants with no parent link",
    }

    # 3. Zero-SKU parents
    zero_sku = db.search_documents.count_documents({"variant_count": 0})
    checks["zero_sku_parents"] = {
        "status": "PASS" if zero_sku == 0 else "WARN",
        "count": zero_sku,
        "description": "Parents in search index with no linked variants",
    }

    # 4. Duplicate slug attempts
    dupe_pipeline = [
        {"$group": {"_id": "$canonical_slug", "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 1}}},
    ]
    dupe_slugs = list(db.search_documents.aggregate(dupe_pipeline))
    checks["duplicate_slugs"] = {
        "status": "PASS" if len(dupe_slugs) == 0 else "CRITICAL",
        "count": len(dupe_slugs),
        "samples": [{"slug": d["_id"], "count": d["count"]} for d in dupe_slugs[:5]],
        "description": "Duplicate canonical_slug values (must be 0)",
    }

    # 5. CUS exposure attempts
    cus_in_search = list(db.search_documents.find(
        {"$or": [
            {"base_code": {"$regex": "CUS", "$options": "i"}},
            {"name": {"$regex": r"\bCUS\b", "$options": "i"}},
            {"is_custom": True},
        ]},
        {"_id": 0, "canonical_slug": 1, "family": 1, "base_code": 1}
    ))
    checks["cus_exposure"] = {
        "status": "PASS" if len(cus_in_search) == 0 else "CRITICAL",
        "count": len(cus_in_search),
        "samples": cus_in_search[:5],
        "description": "CUS/custom items leaked into public search index",
    }

    # 6. Taxonomy drift — families not in registry
    registered = set(db.family_registry.distinct("family_name")) if "family_registry" in db.list_collection_names() else set()
    indexed_families = set(db.search_documents.distinct("family"))
    unregistered = indexed_families - registered if registered else set()
    checks["taxonomy_drift"] = {
        "status": "PASS" if len(unregistered) == 0 else "INFO",
        "count": len(unregistered),
        "samples": sorted(list(unregistered))[:10],
        "description": "Indexed families not present in family_registry",
    }

    # 7. Broken datasheet links
    datasheets = list(db.product_datasheets.find({}, {"_id": 0, "datasheet_id": 1, "file_url": 1, "canonical_slug": 1}))
    broken_ds = []
    for ds in datasheets:
        url = ds.get("file_url", "")
        if not url or url.startswith("http"):
            continue  # External URLs — can't verify without HTTP call
        # Check if local file exists
        local_path = f"/app/frontend/public{url}"
        if not os.path.exists(local_path):
            broken_ds.append({"datasheet_id": ds["datasheet_id"], "file_url": url, "canonical_slug": ds.get("canonical_slug")})
    checks["broken_datasheets"] = {
        "status": "PASS" if len(broken_ds) == 0 else "WARN",
        "count": len(broken_ds),
        "samples": broken_ds[:5],
        "description": "Datasheets with missing local files",
    }

    # 8. Search/index mismatch
    parent_ids_products = set(db.products.distinct("product_id", {"is_parent": True}))
    parent_ids_search = set(db.search_documents.distinct("product_id"))
    missing_from_search = parent_ids_products - parent_ids_search
    extra_in_search = parent_ids_search - parent_ids_products
    checks["search_index_mismatch"] = {
        "status": "PASS" if len(missing_from_search) == 0 and len(extra_in_search) == 0 else "WARN",
        "missing_from_search": len(missing_from_search),
        "extra_in_search": len(extra_in_search),
        "samples_missing": list(missing_from_search)[:5],
        "description": "Discrepancies between products.is_parent and search_documents",
    }

    # 9. Object class misclassification
    accessory_cats = ["accessor", "driver", "connector", "end.cap", "diffuser", "controller"]
    pattern = "|".join(accessory_cats)
    misclassified = db.products.count_documents({
        "object_class": "luminaire",
        "primary_category": {"$regex": pattern, "$options": "i"}
    })
    checks["object_class_misclassification"] = {
        "status": "PASS" if misclassified == 0 else "WARN",
        "count": misclassified,
        "description": "Luminaires classified with accessory-type categories",
    }

    # Compute overall health
    statuses = [c["status"] for c in checks.values()]
    if "CRITICAL" in statuses:
        overall = "CRITICAL"
    elif "WARN" in statuses:
        overall = "WARNING"
    else:
        overall = "HEALTHY"

    report = {
        "audit_id": f"audit-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}",
        "generated_at": timestamp,
        "overall_status": overall,
        "total_checks": len(checks),
        "passed": sum(1 for s in statuses if s == "PASS"),
        "warnings": sum(1 for s in statuses if s == "WARN"),
        "critical": sum(1 for s in statuses if s == "CRITICAL"),
        "checks": checks,
        "totals": {
            "products": db.products.count_documents({}),
            "search_index": db.search_documents.count_documents({}),
            "datasheets": db.product_datasheets.count_documents({}),
            "custom_excluded": db.products.count_documents({"is_custom": True}),
        },
    }

    # Store in audit_reports collection
    db.audit_reports.insert_one({**report, "_id": report["audit_id"]})

    return report


if __name__ == "__main__":
    import json
    report = run_full_audit()
    # Remove _id for JSON serialization
    report.pop("_id", None)
    print(json.dumps(report, indent=2, default=str))
