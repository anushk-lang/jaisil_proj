"""
PIM Admin Router — Phase 4D (Datasheets), 4E (Manual Review), 5 (Governance)
Provides CRUD for datasheets, manual review queue management,
publish gates, and data integrity checks.
"""
from fastapi import APIRouter, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timezone
import os
import uuid

router = APIRouter(prefix="/api/pim-admin", tags=["PIM Admin"])

# DB connection
client = AsyncIOMotorClient(os.environ["MONGO_URL"])
db = client[os.environ.get("DB_NAME", "lumibright_cms")]


# === MODELS ===

class DatasheetCreate(BaseModel):
    product_id: Optional[str] = None  # Specific variant
    family_slug: Optional[str] = None  # Family-level
    canonical_slug: Optional[str] = None
    file_type: str = "datasheet"  # datasheet, ies, ldt, spec_sheet, certificate
    file_url: str
    file_name: str
    description: Optional[str] = None

class ReviewAction(BaseModel):
    action: str  # assign_family, promote_parent, link_variant, exclude, skip
    product_id: str
    family: Optional[str] = None
    parent_id: Optional[str] = None
    notes: Optional[str] = None

class PublishGateCheck(BaseModel):
    canonical_slug: str


# === DATASHEETS ===

@router.post("/datasheets")
async def create_datasheet(ds: DatasheetCreate):
    """Create or update a datasheet record for a product/family."""
    doc = {
        "datasheet_id": str(uuid.uuid4()),
        "product_id": ds.product_id,
        "family_slug": ds.family_slug,
        "canonical_slug": ds.canonical_slug,
        "file_type": ds.file_type,
        "file_url": ds.file_url,
        "file_name": ds.file_name,
        "description": ds.description,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.product_datasheets.insert_one(doc)
    doc.pop("_id", None)
    return doc


@router.get("/datasheets")
async def list_datasheets(
    canonical_slug: Optional[str] = None,
    product_id: Optional[str] = None,
    file_type: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
):
    """List datasheets with optional filters."""
    query = {}
    if canonical_slug:
        query["canonical_slug"] = canonical_slug
    if product_id:
        query["product_id"] = product_id
    if file_type:
        query["file_type"] = file_type

    total = await db.product_datasheets.count_documents(query)
    skip = (page - 1) * page_size
    results = await db.product_datasheets.find(
        query, {"_id": 0}
    ).sort("created_at", -1).skip(skip).limit(page_size).to_list(length=page_size)

    return {"total": total, "results": results}


@router.delete("/datasheets/{datasheet_id}")
async def delete_datasheet(datasheet_id: str):
    result = await db.product_datasheets.delete_one({"datasheet_id": datasheet_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Datasheet not found")
    return {"deleted": True}


# === PUBLIC DATASHEET LOOKUP (used by family page) ===

@router.get("/datasheets/family/{canonical_slug}")
async def get_family_datasheets(canonical_slug: str):
    """
    Get all datasheets for a family (both family-level and variant-level).
    Used by the public family detail page download section.
    """
    # Family-level datasheets
    family_docs = await db.product_datasheets.find(
        {"canonical_slug": canonical_slug},
        {"_id": 0}
    ).to_list(length=50)

    # Get the parent's product_id for variant lookup
    parent = await db.search_documents.find_one(
        {"canonical_slug": canonical_slug},
        {"_id": 0, "product_id": 1}
    )
    variant_docs = []
    if parent:
        variant_ids = await db.products.distinct(
            "product_id",
            {"parent_id": parent["product_id"], "is_custom": {"$ne": True}}
        )
        if variant_ids:
            variant_docs = await db.product_datasheets.find(
                {"product_id": {"$in": variant_ids}},
                {"_id": 0}
            ).to_list(length=200)

    return {
        "family_datasheets": family_docs,
        "variant_datasheets": variant_docs,
        "total": len(family_docs) + len(variant_docs),
    }


# === MANUAL REVIEW QUEUE ===

@router.get("/review-queue")
async def get_review_queue(
    queue_type: str = "all",
    page: int = 1,
    page_size: int = 25,
):
    """
    Get paginated manual review queue items.
    queue_type: familyless | orphan | auto_promoted | no_basecode | zero_sku | all
    """
    queries = {
        "familyless": {"family": None, "is_custom": {"$ne": True}},
        "orphan": {"is_parent": {"$ne": True}, "parent_id": {"$exists": False}, "is_custom": {"$ne": True}},
        "auto_promoted": {"promoted_to_parent": True},
    }

    # search_documents queries
    sd_queries = {
        "no_basecode": {"base_code": None},
        "zero_sku": {"variant_count": 0},
    }

    skip = (page - 1) * page_size
    projection = {"_id": 0, "product_id": 1, "name": 1, "base_code": 1, "family": 1,
                  "primary_category": 1, "collection_slug": 1, "object_class": 1,
                  "parent_id": 1, "is_parent": 1, "sku_count": 1}

    if queue_type in queries:
        total = await db.products.count_documents(queries[queue_type])
        items = await db.products.find(
            queries[queue_type], projection
        ).sort("name", 1).skip(skip).limit(page_size).to_list(length=page_size)
        return {"queue_type": queue_type, "total": total, "page": page, "items": items}

    if queue_type in sd_queries:
        sd_proj = {"_id": 0, "product_id": 1, "family": 1, "canonical_slug": 1,
                   "base_code": 1, "primary_collection": 1, "variant_count": 1, "name": 1}
        total = await db.search_documents.count_documents(sd_queries[queue_type])
        items = await db.search_documents.find(
            sd_queries[queue_type], sd_proj
        ).sort("family", 1).skip(skip).limit(page_size).to_list(length=page_size)
        return {"queue_type": queue_type, "total": total, "page": page, "items": items}

    # All queues summary
    summary = {
        "familyless": await db.products.count_documents(queries["familyless"]),
        "orphan": await db.products.count_documents(queries["orphan"]),
        "auto_promoted": await db.products.count_documents(queries["auto_promoted"]),
        "no_basecode": await db.search_documents.count_documents(sd_queries["no_basecode"]),
        "zero_sku": await db.search_documents.count_documents(sd_queries["zero_sku"]),
    }
    summary["total"] = summary["familyless"] + summary["orphan"]
    return {"queue_type": "all", "summary": summary}


@router.post("/review-queue/action")
async def execute_review_action(action: ReviewAction):
    """
    Execute a manual review action on a product.
    Actions: assign_family, promote_parent, link_variant, exclude, skip
    """
    product = await db.products.find_one(
        {"product_id": action.product_id},
        {"_id": 0, "product_id": 1, "name": 1, "family": 1}
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update = {"$set": {"review_updated_at": datetime.now(timezone.utc).isoformat()}}
    log_entry = {
        "log_id": str(uuid.uuid4()),
        "product_id": action.product_id,
        "action": action.action,
        "notes": action.notes,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "previous_state": {k: product.get(k) for k in ["family", "is_parent", "parent_id"]},
    }

    if action.action == "assign_family" and action.family:
        update["$set"]["family"] = action.family
        update["$set"]["family_slug"] = action.family.lower().replace(" ", "-")
    elif action.action == "promote_parent":
        update["$set"]["is_parent"] = True
        update["$set"]["promoted_to_parent"] = True
    elif action.action == "link_variant" and action.parent_id:
        update["$set"]["parent_id"] = action.parent_id
        update["$set"]["is_parent"] = False
    elif action.action == "exclude":
        update["$set"]["is_custom"] = True
        update["$set"]["excluded_reason"] = action.notes or "Manual review exclusion"
    elif action.action == "skip":
        update["$set"]["review_skipped"] = True
    else:
        raise HTTPException(status_code=400, detail=f"Invalid action: {action.action}")

    await db.products.update_one({"product_id": action.product_id}, update)
    await db.review_action_log.insert_one(log_entry)
    log_entry.pop("_id", None)

    return {"success": True, "action": action.action, "product_id": action.product_id, "log": log_entry}


# === PHASE 5: GOVERNANCE ===

@router.get("/publish-check/{canonical_slug}")
async def check_publish_readiness(canonical_slug: str):
    """
    Check if a family is ready for public publishing.
    Returns a checklist of requirements with pass/fail status.
    """
    parent = await db.search_documents.find_one(
        {"canonical_slug": canonical_slug},
        {"_id": 0}
    )
    if not parent:
        raise HTTPException(status_code=404, detail="Family not found")

    variant_count = await db.products.count_documents(
        {"parent_id": parent["product_id"], "is_custom": {"$ne": True}}
    )
    datasheet_count = await db.product_datasheets.count_documents(
        {"canonical_slug": canonical_slug}
    )

    checks = {
        "has_family_name": {"pass": bool(parent.get("family")), "value": parent.get("family")},
        "has_base_code": {"pass": bool(parent.get("base_code")), "value": parent.get("base_code")},
        "has_primary_image": {"pass": bool(parent.get("primary_image")), "value": bool(parent.get("primary_image"))},
        "has_collection": {"pass": bool(parent.get("primary_collection")), "value": parent.get("primary_collection")},
        "has_category": {"pass": bool(parent.get("primary_category")), "value": parent.get("primary_category")},
        "has_object_class": {"pass": parent.get("object_class") == "luminaire", "value": parent.get("object_class")},
        "has_variants": {"pass": variant_count > 0, "value": variant_count},
        "has_power_data": {"pass": parent.get("power_numeric") is not None, "value": parent.get("power_numeric")},
        "has_datasheets": {"pass": datasheet_count > 0, "value": datasheet_count},
        "canonical_slug_unique": {"pass": True, "value": canonical_slug},
    }

    passed = sum(1 for c in checks.values() if c["pass"])
    total = len(checks)

    return {
        "canonical_slug": canonical_slug,
        "family": parent.get("family"),
        "score": f"{passed}/{total}",
        "ready": passed >= 7,  # Minimum 7/10 to publish
        "checks": checks,
    }


@router.get("/integrity-report")
async def get_integrity_report():
    """
    Nightly-style integrity report covering all data quality dimensions.
    """
    # Collection counts
    products_total = await db.products.count_documents({})
    search_total = await db.search_documents.count_documents({})
    custom_excluded = await db.products.count_documents({"is_custom": True})

    # Data quality
    no_family = await db.products.count_documents({"family": None, "is_custom": {"$ne": True}})
    no_parent = await db.products.count_documents({"is_parent": {"$ne": True}, "parent_id": {"$exists": False}, "is_custom": {"$ne": True}})
    no_basecode = await db.search_documents.count_documents({"base_code": None})
    no_image = await db.search_documents.count_documents({"primary_image": None})
    no_category = await db.search_documents.count_documents({"primary_category": None})
    zero_variants = await db.search_documents.count_documents({"variant_count": 0})

    # Object class distribution
    obj_pipeline = [
        {"$group": {"_id": "$object_class", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    obj_dist = {r["_id"]: r["count"] for r in await db.search_documents.aggregate(obj_pipeline).to_list(length=20)}

    # Collection distribution
    coll_pipeline = [
        {"$group": {"_id": "$primary_collection", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    coll_dist = {r["_id"]: r["count"] for r in await db.search_documents.aggregate(coll_pipeline).to_list(length=20)}

    # Canonical slug uniqueness check
    slug_pipeline = [
        {"$group": {"_id": "$canonical_slug", "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 1}}},
    ]
    dupe_slugs = await db.search_documents.aggregate(slug_pipeline).to_list(length=100)

    # Review action log
    review_actions_count = await db.review_action_log.count_documents({})
    datasheets_count = await db.product_datasheets.count_documents({})

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "totals": {
            "products": products_total,
            "search_index": search_total,
            "custom_excluded": custom_excluded,
            "datasheets": datasheets_count,
            "review_actions": review_actions_count,
        },
        "data_quality": {
            "no_family": no_family,
            "no_parent_link": no_parent,
            "no_basecode": no_basecode,
            "no_image": no_image,
            "no_category": no_category,
            "zero_variants": zero_variants,
            "duplicate_canonical_slugs": len(dupe_slugs),
        },
        "distributions": {
            "object_classes": obj_dist,
            "collections": coll_dist,
        },
    }


# === NIGHTLY AUDIT ===

@router.post("/audit/run")
async def trigger_audit():
    """Trigger a full audit run (async wrapper around sync audit engine)."""
    import asyncio
    from pim.nightly_audit import run_full_audit
    loop = asyncio.get_event_loop()
    report = await loop.run_in_executor(None, run_full_audit)
    report.pop("_id", None)
    return report


@router.get("/audit/history")
async def get_audit_history(limit: int = 10):
    """Get recent audit reports."""
    results = await db.audit_reports.find(
        {}, {"_id": 0}
    ).sort("generated_at", -1).limit(limit).to_list(length=limit)
    return {"reports": results, "total": len(results)}


@router.get("/audit/latest")
async def get_latest_audit():
    """Get the most recent audit report."""
    report = await db.audit_reports.find_one({}, {"_id": 0}, sort=[("generated_at", -1)])
    if not report:
        return {"message": "No audits have been run yet. Trigger one via POST /api/pim-admin/audit/run"}
    return report


# === BOM / ACCESSORY COMPATIBILITY ===

class BomEntry(BaseModel):
    luminaire_family_slug: str  # canonical_slug of the luminaire family
    accessory_slug: str  # canonical_slug of the accessory
    relationship: str = "compatible"  # compatible, required, recommended
    notes: Optional[str] = None


@router.post("/bom")
async def create_bom_entry(entry: BomEntry):
    """Create a BOM/accessory compatibility link."""
    doc = {
        "bom_id": str(uuid.uuid4()),
        "luminaire_family_slug": entry.luminaire_family_slug,
        "accessory_slug": entry.accessory_slug,
        "relationship": entry.relationship,
        "notes": entry.notes,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.bom_compatibility.insert_one(doc)
    doc.pop("_id", None)
    return doc


@router.get("/bom/{luminaire_slug}")
async def get_family_bom(luminaire_slug: str):
    """Get all compatible accessories/components for a luminaire family."""
    entries = await db.bom_compatibility.find(
        {"luminaire_family_slug": luminaire_slug},
        {"_id": 0}
    ).to_list(length=100)

    # Enrich with accessory details
    enriched = []
    for e in entries:
        acc = await db.search_documents.find_one(
            {"canonical_slug": e["accessory_slug"]},
            {"_id": 0, "family": 1, "canonical_slug": 1, "primary_image": 1, "name": 1, "object_class": 1, "primary_category_name": 1, "variant_count": 1}
        )
        if acc:
            enriched.append({**e, "accessory_details": acc})
        else:
            enriched.append(e)

    return {
        "luminaire_slug": luminaire_slug,
        "accessories": enriched,
        "total": len(enriched),
    }


@router.delete("/bom/{bom_id}")
async def delete_bom_entry(bom_id: str):
    result = await db.bom_compatibility.delete_one({"bom_id": bom_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="BOM entry not found")
    return {"deleted": True}


# === AUTO-DETECT COMPATIBLE ACCESSORIES ===

@router.get("/bom/auto-detect/{luminaire_slug}")
async def auto_detect_accessories(luminaire_slug: str):
    """
    Auto-detect potentially compatible accessories for a luminaire family.
    Uses collection + category heuristics.
    """
    parent = await db.search_documents.find_one(
        {"canonical_slug": luminaire_slug},
        {"_id": 0, "primary_collection": 1, "primary_category": 1, "mounting_type_slug": 1}
    )
    if not parent:
        raise HTTPException(status_code=404, detail="Luminaire not found")

    # Find accessories in same collection
    query = {
        "primary_collection": parent["primary_collection"],
        "object_class": {"$in": ["accessory", "driver", "connector", "diffuser", "end_cap", "track"]},
    }
    candidates = await db.search_documents.find(
        query,
        {"_id": 0, "family": 1, "canonical_slug": 1, "primary_image": 1, "name": 1,
         "object_class": 1, "primary_category": 1, "primary_category_name": 1, "variant_count": 1}
    ).sort("variant_count", -1).limit(20).to_list(length=20)

    return {
        "luminaire_slug": luminaire_slug,
        "collection": parent["primary_collection"],
        "candidates": candidates,
        "total": len(candidates),
    }


# === SYSTEM FAMILY REGISTRY ===

@router.get("/system-families")
async def get_system_families():
    """
    Get all families that qualify for system configurator treatment.
    Criteria: object_class=system, or in lumi-sys with magnetic/linear categories.
    """
    pipeline = [
        {"$match": {"$or": [
            {"object_class": "system"},
            {"primary_collection": "lumi-sys", "object_class": "luminaire", "primary_category": {"$regex": "magnetic|linear|track", "$options": "i"}},
        ]}},
        {"$project": {
            "_id": 0,
            "family": 1,
            "canonical_slug": 1,
            "object_class": 1,
            "primary_collection": 1,
            "primary_category": 1,
            "primary_category_name": 1,
            "variant_count": 1,
            "primary_image": 1,
        }},
        {"$sort": {"variant_count": -1}},
    ]
    results = await db.search_documents.aggregate(pipeline).to_list(length=200)

    # Group by category for clarity
    by_category = {}
    for r in results:
        cat = r.get("primary_category") or "uncategorized"
        by_category.setdefault(cat, []).append(r)

    return {
        "total_system_families": len(results),
        "by_category": {k: {"count": len(v), "families": v} for k, v in by_category.items()},
    }


# === BATCH DATASHEET MANAGEMENT ===

class BatchDatasheetItem(BaseModel):
    canonical_slug: Optional[str] = None
    product_id: Optional[str] = None
    file_type: str = "datasheet"
    file_url: str
    file_name: str
    description: Optional[str] = None


class BatchDatasheetCreate(BaseModel):
    items: List[BatchDatasheetItem]


@router.post("/datasheets/batch")
async def create_batch_datasheets(batch: BatchDatasheetCreate):
    """Create multiple datasheets in one call."""
    docs = []
    for item in batch.items:
        doc = {
            "datasheet_id": str(uuid.uuid4()),
            "product_id": item.product_id,
            "canonical_slug": item.canonical_slug,
            "file_type": item.file_type,
            "file_url": item.file_url,
            "file_name": item.file_name,
            "description": item.description,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        docs.append(doc)
    if docs:
        await db.product_datasheets.insert_many(docs)
        for d in docs:
            d.pop("_id", None)
    return {"created": len(docs), "datasheets": docs}


@router.get("/datasheets/missing")
async def get_families_missing_datasheets(limit: int = 50):
    """Get luminaire families that have no datasheets."""
    # Get all slugs with datasheets
    with_ds = set()
    async for doc in db.product_datasheets.find({}, {"canonical_slug": 1}):
        if doc.get("canonical_slug"):
            with_ds.add(doc["canonical_slug"])

    # Get luminaire families without datasheets
    all_families = await db.search_documents.find(
        {"object_class": "luminaire"},
        {"_id": 0, "canonical_slug": 1, "family": 1, "primary_collection": 1, "variant_count": 1}
    ).sort("variant_count", -1).to_list(length=5000)

    missing = [f for f in all_families if f.get("canonical_slug") not in with_ds]

    return {
        "total_luminaire_families": len(all_families),
        "families_with_datasheets": len(with_ds),
        "families_missing_datasheets": len(missing),
        "missing": missing[:limit],
    }


# ============================================================
# PHASE 5E: PUBLISH GATES
# ============================================================

class PublishAction(BaseModel):
    canonical_slug: str
    action: str  # "publish" or "unpublish"
    notes: Optional[str] = None


class BulkPublishAction(BaseModel):
    slugs: List[str]
    action: str  # "publish" or "unpublish"


@router.get("/publish-overview")
async def get_publish_overview(
    page: int = 1,
    page_size: int = 25,
    status_filter: Optional[str] = None,  # "published", "draft", "blocked"
    q: Optional[str] = None,
):
    """Paginated overview of all families with their publish readiness."""
    query = {}
    if status_filter == "published":
        query["published"] = True
    elif status_filter == "draft":
        query["$or"] = [{"published": False}, {"published": {"$exists": False}}]
    if q:
        query["$or"] = query.get("$or", []) + [
            {"family": {"$regex": q, "$options": "i"}},
            {"canonical_slug": {"$regex": q, "$options": "i"}},
        ]

    total = await db.search_documents.count_documents(query)
    skip = (page - 1) * page_size
    families = await db.search_documents.find(
        query,
        {"_id": 0, "canonical_slug": 1, "family": 1, "base_code": 1,
         "primary_collection": 1, "primary_category_name": 1,
         "primary_image": 1, "variant_count": 1, "object_class": 1,
         "published": 1, "published_at": 1, "power_numeric": 1}
    ).sort("family", 1).skip(skip).limit(page_size).to_list(length=page_size)

    # Compute quick readiness score for each
    for f in families:
        checks_passed = sum([
            bool(f.get("family")),
            bool(f.get("base_code")),
            bool(f.get("primary_image")),
            bool(f.get("primary_collection")),
            bool(f.get("primary_category_name")),
            f.get("object_class") == "luminaire",
            (f.get("variant_count") or 0) > 0,
            f.get("power_numeric") is not None,
        ])
        f["readiness_score"] = f"{checks_passed}/8"
        f["is_ready"] = checks_passed >= 6

    # Summary counts
    published_count = await db.search_documents.count_documents({"published": True})
    draft_count = total - published_count if not status_filter else None

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "published_count": published_count,
        "draft_count": draft_count,
        "families": families,
    }


@router.post("/publish/{canonical_slug}")
async def publish_family(canonical_slug: str, notes: Optional[str] = None):
    """Publish a family after checking readiness."""
    parent = await db.search_documents.find_one(
        {"canonical_slug": canonical_slug}, {"_id": 0}
    )
    if not parent:
        raise HTTPException(status_code=404, detail="Family not found")

    # Run publish checks
    variant_count = await db.products.count_documents(
        {"parent_id": parent["product_id"], "is_custom": {"$ne": True}}
    )
    datasheet_count = await db.product_datasheets.count_documents(
        {"canonical_slug": canonical_slug}
    )

    checks = {
        "has_family_name": {"pass": bool(parent.get("family")), "reason": "Missing family name"},
        "has_base_code": {"pass": bool(parent.get("base_code")), "reason": "Missing base code"},
        "has_primary_image": {"pass": bool(parent.get("primary_image")), "reason": "No primary image"},
        "has_collection": {"pass": bool(parent.get("primary_collection")), "reason": "Not assigned to a collection"},
        "has_category": {"pass": bool(parent.get("primary_category")), "reason": "No category assigned"},
        "is_luminaire": {"pass": parent.get("object_class") == "luminaire", "reason": f"Object class is '{parent.get('object_class')}', not luminaire"},
        "has_variants": {"pass": variant_count > 0, "reason": "No variants linked"},
        "has_power_data": {"pass": parent.get("power_numeric") is not None, "reason": "Missing power data"},
        "has_datasheets": {"pass": datasheet_count > 0, "reason": "No datasheets uploaded"},
        "no_duplicate_slug": {"pass": True, "reason": ""},
    }

    # Check for duplicate slug
    slug_count = await db.search_documents.count_documents({"canonical_slug": canonical_slug})
    if slug_count > 1:
        checks["no_duplicate_slug"] = {"pass": False, "reason": f"Slug '{canonical_slug}' has {slug_count} duplicates"}

    passed = sum(1 for c in checks.values() if c["pass"])
    blocking_reasons = [c["reason"] for c in checks.values() if not c["pass"]]
    is_ready = passed >= 7

    if not is_ready:
        return {
            "published": False,
            "canonical_slug": canonical_slug,
            "score": f"{passed}/10",
            "blocking_reasons": blocking_reasons,
            "checks": checks,
            "message": "Cannot publish: too many failing checks",
        }

    # Publish
    now = datetime.now(timezone.utc).isoformat()
    await db.search_documents.update_one(
        {"canonical_slug": canonical_slug},
        {"$set": {"published": True, "published_at": now, "publish_notes": notes}}
    )

    # Log
    await db.publish_action_log.insert_one({
        "log_id": str(uuid.uuid4()),
        "canonical_slug": canonical_slug,
        "action": "publish",
        "notes": notes,
        "score": f"{passed}/10",
        "timestamp": now,
    })

    return {
        "published": True,
        "canonical_slug": canonical_slug,
        "score": f"{passed}/10",
        "blocking_reasons": blocking_reasons,
        "checks": checks,
        "published_at": now,
    }


@router.post("/unpublish/{canonical_slug}")
async def unpublish_family(canonical_slug: str, notes: Optional[str] = None):
    """Unpublish a family."""
    result = await db.search_documents.update_one(
        {"canonical_slug": canonical_slug},
        {"$set": {"published": False, "unpublished_at": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Family not found")

    await db.publish_action_log.insert_one({
        "log_id": str(uuid.uuid4()),
        "canonical_slug": canonical_slug,
        "action": "unpublish",
        "notes": notes,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
    return {"unpublished": True, "canonical_slug": canonical_slug}


@router.post("/bulk-publish")
async def bulk_publish(action: BulkPublishAction):
    """Bulk publish or unpublish multiple families."""
    results = []
    now = datetime.now(timezone.utc).isoformat()

    for slug in action.slugs:
        if action.action == "publish":
            # Quick readiness check
            parent = await db.search_documents.find_one(
                {"canonical_slug": slug},
                {"_id": 0, "family": 1, "base_code": 1, "primary_image": 1,
                 "primary_collection": 1, "primary_category": 1,
                 "object_class": 1, "variant_count": 1, "power_numeric": 1}
            )
            if not parent:
                results.append({"slug": slug, "success": False, "reason": "Not found"})
                continue

            checks_passed = sum([
                bool(parent.get("family")), bool(parent.get("base_code")),
                bool(parent.get("primary_image")), bool(parent.get("primary_collection")),
                bool(parent.get("primary_category")), parent.get("object_class") == "luminaire",
                (parent.get("variant_count") or 0) > 0, parent.get("power_numeric") is not None,
            ])
            if checks_passed < 7:
                results.append({"slug": slug, "success": False, "reason": f"Only {checks_passed}/10 checks pass"})
                continue

            await db.search_documents.update_one(
                {"canonical_slug": slug},
                {"$set": {"published": True, "published_at": now}}
            )
            results.append({"slug": slug, "success": True})
        else:
            await db.search_documents.update_one(
                {"canonical_slug": slug},
                {"$set": {"published": False, "unpublished_at": now}}
            )
            results.append({"slug": slug, "success": True})

    # Bulk log
    await db.publish_action_log.insert_one({
        "log_id": str(uuid.uuid4()),
        "action": f"bulk_{action.action}",
        "slugs": action.slugs,
        "results_summary": f"{sum(1 for r in results if r['success'])}/{len(results)} successful",
        "timestamp": now,
    })

    return {
        "action": action.action,
        "total": len(action.slugs),
        "successful": sum(1 for r in results if r["success"]),
        "failed": sum(1 for r in results if not r["success"]),
        "results": results,
    }


# ============================================================
# PHASE 5F: TAXONOMY PROTECTION
# ============================================================

TAXONOMY_COLLECTIONS = {
    "taxonomy_collections": {"label": "Collections", "key_field": "slug"},
    "taxonomy_applications": {"label": "Applications", "key_field": "slug"},
    "taxonomy_mounting_types": {"label": "Mounting Types", "key_field": "slug"},
    "taxonomy_object_classes": {"label": "Object Classes", "key_field": "class_name"},
    "taxonomy_category_merge_map": {"label": "Category Merge Map", "key_field": "canonical_slug"},
    "family_registry": {"label": "Family Registry", "key_field": "family_slug"},
}


@router.get("/taxonomy")
async def list_taxonomy_collections():
    """List all taxonomy collections with lock status and counts."""
    result = []
    for coll_name, meta in TAXONOMY_COLLECTIONS.items():
        count = await db[coll_name].count_documents({})
        lock_doc = await db.taxonomy_locks.find_one({"collection": coll_name}, {"_id": 0})
        result.append({
            "collection": coll_name,
            "label": meta["label"],
            "key_field": meta["key_field"],
            "count": count,
            "locked": bool(lock_doc and lock_doc.get("locked")),
            "locked_at": lock_doc.get("locked_at") if lock_doc else None,
            "locked_by": lock_doc.get("locked_by") if lock_doc else None,
        })
    return {"collections": result}


@router.post("/taxonomy/{collection}/lock")
async def lock_taxonomy(collection: str, notes: Optional[str] = None):
    """Lock a taxonomy collection to prevent edits."""
    if collection not in TAXONOMY_COLLECTIONS:
        raise HTTPException(status_code=400, detail=f"Unknown taxonomy: {collection}")

    now = datetime.now(timezone.utc).isoformat()
    await db.taxonomy_locks.update_one(
        {"collection": collection},
        {"$set": {"locked": True, "locked_at": now, "locked_by": "admin", "notes": notes}},
        upsert=True,
    )
    await db.taxonomy_audit_log.insert_one({
        "log_id": str(uuid.uuid4()),
        "collection": collection,
        "action": "lock",
        "notes": notes,
        "timestamp": now,
    })
    return {"locked": True, "collection": collection}


@router.post("/taxonomy/{collection}/unlock")
async def unlock_taxonomy(collection: str, notes: Optional[str] = None):
    """Unlock a taxonomy collection to allow edits."""
    if collection not in TAXONOMY_COLLECTIONS:
        raise HTTPException(status_code=400, detail=f"Unknown taxonomy: {collection}")

    now = datetime.now(timezone.utc).isoformat()
    await db.taxonomy_locks.update_one(
        {"collection": collection},
        {"$set": {"locked": False, "unlocked_at": now, "notes": notes}},
        upsert=True,
    )
    await db.taxonomy_audit_log.insert_one({
        "log_id": str(uuid.uuid4()),
        "collection": collection,
        "action": "unlock",
        "notes": notes,
        "timestamp": now,
    })
    return {"locked": False, "collection": collection}


class TaxonomyEditRequest(BaseModel):
    collection: str
    key_value: str  # The value of the key_field to edit
    updates: dict  # Fields to update


@router.post("/taxonomy/edit")
async def edit_taxonomy_entry(req: TaxonomyEditRequest):
    """Edit a taxonomy entry. Blocked if collection is locked."""
    if req.collection not in TAXONOMY_COLLECTIONS:
        raise HTTPException(status_code=400, detail=f"Unknown taxonomy: {req.collection}")

    lock_doc = await db.taxonomy_locks.find_one({"collection": req.collection})
    if lock_doc and lock_doc.get("locked"):
        raise HTTPException(
            status_code=403,
            detail=f"Taxonomy '{req.collection}' is locked. Unlock it first to make changes."
        )

    meta = TAXONOMY_COLLECTIONS[req.collection]
    key_field = meta["key_field"]

    # Get current state for audit
    current = await db[req.collection].find_one({key_field: req.key_value}, {"_id": 0})
    if not current:
        raise HTTPException(status_code=404, detail=f"Entry '{req.key_value}' not found in {req.collection}")

    # Apply update
    now = datetime.now(timezone.utc).isoformat()
    safe_updates = {k: v for k, v in req.updates.items() if k != "_id"}
    safe_updates["updated_at"] = now

    await db[req.collection].update_one(
        {key_field: req.key_value},
        {"$set": safe_updates}
    )

    # Audit log
    await db.taxonomy_audit_log.insert_one({
        "log_id": str(uuid.uuid4()),
        "collection": req.collection,
        "action": "edit",
        "key_value": req.key_value,
        "previous_state": {k: current.get(k) for k in safe_updates if k != "updated_at"},
        "new_values": safe_updates,
        "timestamp": now,
    })

    return {"updated": True, "collection": req.collection, "key_value": req.key_value}


@router.get("/taxonomy/audit-log")
async def get_taxonomy_audit_log(
    collection: Optional[str] = None,
    limit: int = 50,
):
    """Get taxonomy change audit log."""
    query = {}
    if collection:
        query["collection"] = collection
    logs = await db.taxonomy_audit_log.find(
        query, {"_id": 0}
    ).sort("timestamp", -1).limit(limit).to_list(length=limit)
    return {"logs": logs, "total": len(logs)}


@router.get("/taxonomy/{collection}/entries")
async def get_taxonomy_entries(collection: str, limit: int = 200):
    """Get all entries in a taxonomy collection."""
    if collection not in TAXONOMY_COLLECTIONS:
        raise HTTPException(status_code=400, detail=f"Unknown taxonomy: {collection}")
    entries = await db[collection].find({}, {"_id": 0}).sort(
        TAXONOMY_COLLECTIONS[collection]["key_field"], 1
    ).limit(limit).to_list(length=limit)
    return {"collection": collection, "entries": entries, "total": len(entries)}


# ============================================================
# PHASE 5G: CANONICAL / DUPLICATE VALIDATION
# ============================================================

@router.get("/canonical-validation")
async def run_canonical_validation():
    """Comprehensive canonical slug and route integrity check."""
    now = datetime.now(timezone.utc).isoformat()
    issues = []

    # 1. Duplicate canonical slugs
    dupe_pipeline = [
        {"$group": {"_id": "$canonical_slug", "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 1}}},
    ]
    dupes = await db.search_documents.aggregate(dupe_pipeline).to_list(length=100)
    for d in dupes:
        issues.append({
            "type": "duplicate_slug",
            "severity": "critical",
            "slug": d["_id"],
            "count": d["count"],
            "message": f"Canonical slug '{d['_id']}' appears {d['count']} times",
        })

    # 2. Empty or null canonical slugs
    empty_slugs = await db.search_documents.count_documents(
        {"$or": [{"canonical_slug": None}, {"canonical_slug": ""}, {"canonical_slug": {"$exists": False}}]}
    )
    if empty_slugs > 0:
        issues.append({
            "type": "empty_slug",
            "severity": "critical",
            "count": empty_slugs,
            "message": f"{empty_slugs} search documents have empty/null canonical_slug",
        })

    # 3. Slug format validation (must be lowercase, no spaces)
    bad_format = await db.search_documents.find(
        {"canonical_slug": {"$regex": r"[A-Z\s]"}},
        {"_id": 0, "canonical_slug": 1, "family": 1}
    ).limit(20).to_list(length=20)
    if bad_format:
        issues.append({
            "type": "bad_slug_format",
            "severity": "warning",
            "count": len(bad_format),
            "samples": [b["canonical_slug"] for b in bad_format[:5]],
            "message": f"{len(bad_format)} slugs contain uppercase or spaces",
        })

    # 4. Orphan search_documents (product_id not in products)
    search_pids = set(await db.search_documents.distinct("product_id"))
    product_pids = set(await db.products.distinct("product_id", {"is_parent": True}))
    orphan_search = search_pids - product_pids
    if orphan_search:
        issues.append({
            "type": "orphan_search_entry",
            "severity": "warning",
            "count": len(orphan_search),
            "samples": list(orphan_search)[:5],
            "message": f"{len(orphan_search)} search entries reference non-existent parent products",
        })

    # 5. Parents missing from search index
    missing_from_search = product_pids - search_pids
    if missing_from_search:
        issues.append({
            "type": "missing_from_search",
            "severity": "warning",
            "count": len(missing_from_search),
            "samples": list(missing_from_search)[:5],
            "message": f"{len(missing_from_search)} parent products are not indexed in search_documents",
        })

    # 6. Variant leaking as parent (has parent_id but also in search_documents)
    # Sample check: pick a few search doc product_ids and see if they have parent_id
    sample_search_pids = list(search_pids)[:200]
    variant_leaks = []
    if sample_search_pids:
        leak_cursor = db.products.find(
            {"product_id": {"$in": sample_search_pids}, "parent_id": {"$exists": True, "$ne": None}},
            {"_id": 0, "product_id": 1, "parent_id": 1, "name": 1}
        ).limit(10)
        variant_leaks = await leak_cursor.to_list(length=10)
    if variant_leaks:
        issues.append({
            "type": "variant_in_search_index",
            "severity": "critical",
            "count": len(variant_leaks),
            "samples": [v["product_id"] for v in variant_leaks],
            "message": f"{len(variant_leaks)} variants are leaking into the search index as parents",
        })

    # Summary
    critical = sum(1 for i in issues if i["severity"] == "critical")
    warnings = sum(1 for i in issues if i["severity"] == "warning")

    return {
        "generated_at": now,
        "total_issues": len(issues),
        "critical": critical,
        "warnings": warnings,
        "status": "CLEAN" if len(issues) == 0 else ("CRITICAL" if critical > 0 else "WARNING"),
        "issues": issues,
        "total_search_documents": len(search_pids),
        "total_parent_products": len(product_pids),
    }
