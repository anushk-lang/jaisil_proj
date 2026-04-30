"""
Phase 2 — Search & Facet API Router
Provides /api/search/* endpoints backed by the search_documents collection.
"""
import os
import re
from typing import Optional, List
from fastapi import APIRouter, Query, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

router = APIRouter(prefix="/api/search", tags=["search"])

# URL-friendly slug → canonical DB slug mapping
_COLLECTION_SLUG_MAP = {
    "lumiarc": "lumi-arc",
}

# Collections where non-core product types should be excluded from family listings
_FLEX_EXCLUDE_CLASSES = ["accessory", "end_cap", "profile"]


def _normalize_collection(slug: str | None) -> str | None:
    """Normalize URL collection slugs to canonical DB format."""
    if not slug:
        return slug
    return _COLLECTION_SLUG_MAP.get(slug, slug)


def _apply_collection_exclusions(query: dict, collection: str | None) -> dict:
    """Exclude non-core product types for all collections (accessories, end_caps, etc.)."""
    if not collection:
        return query
    # Universal exclusion: accessories, end_caps, profiles, connectors, diffusers
    # This allows luminaire, system, driver, light_engine, controller through
    query["object_class"] = {"$nin": ["accessory", "end_cap", "profile", "connector", "diffuser"]}
    return query



async def _grouped_from_products(
    collection: str,
    tronix_category_slug: str | None = None,
    flex_category_slug: str | None = None,
    q: str | None = None,
    sort_by: str = "name",
    sort_dir: str = "asc",
    page: int = 1,
    page_size: int = 24,
):
    """
    Query the products collection directly for tronix/flex category filtering.
    Groups by family with accurate per-category variant counts.
    """
    match_stage = {"collection_slug": collection}
    if tronix_category_slug:
        match_stage["tronix_category_slug"] = tronix_category_slug
    if flex_category_slug:
        match_stage["flex_category_slug"] = flex_category_slug
    # Exclude accessories/profiles for specialized collections
    _apply_collection_exclusions(match_stage, collection)
    if q:
        match_stage["$or"] = [
            {"name": {"$regex": q, "$options": "i"}},
            {"family": {"$regex": q, "$options": "i"}},
            {"sku": {"$regex": q, "$options": "i"}},
        ]

    skip = (page - 1) * page_size
    sort_field_map = {
        "name": "family",
        "family": "family",
        "variants": "variant_count",
    }
    s_field = sort_field_map.get(sort_by, "family")
    s_dir = -1 if sort_dir == "desc" else 1

    pipeline = [
        {"$match": match_stage},
        {"$group": {
            "_id": "$family",
            "family": {"$first": "$family"},
            "family_slug": {"$first": {"$toLower": {"$replaceAll": {"input": "$family", "find": " ", "replacement": "-"}}}},
            "primary_collection": {"$first": "$collection_slug"},
            "primary_image": {"$first": "$image_url"},
            "primary_category": {"$first": "$primary_category"},
            "object_class": {"$first": "$object_class"},
            "sub_object_class": {"$first": "$sub_object_class"},
            "variant_count": {"$sum": 1},
            "product_ids": {"$push": "$product_id"},
        }},
        {"$sort": {s_field: s_dir}},
        {"$facet": {
            "results": [{"$skip": skip}, {"$limit": page_size}],
            "count": [{"$count": "total"}],
        }},
    ]

    agg_result = await db.products.aggregate(pipeline).to_list(length=1)
    agg = agg_result[0] if agg_result else {"results": [], "count": []}
    results = agg.get("results", [])
    total_count = agg["count"][0]["total"] if agg.get("count") else 0

    for r in results:
        r.pop("_id", None)
        r.pop("product_ids", None)
        slug = r.get("family", "").lower().replace(" ", "-")
        r["canonical_slug"] = slug
        r["product_count"] = 1
        # Build image URL
        img = r.get("primary_image", "")
        if img and not img.startswith("http") and not img.startswith("/product-images/"):
            if img.startswith("/files/"):
                r["primary_image"] = f"https://erp.ihgind.com{img}"
            else:
                r["primary_image"] = img

    return {
        "total": total_count,
        "page": page,
        "page_size": page_size,
        "total_pages": (total_count + page_size - 1) // page_size,
        "results": results,
        "facets": {},
        "grouped": True,
    }


@router.get("/products")
async def search_products(
    q: Optional[str] = None,
    collection: Optional[str] = None,
    category: Optional[str] = None,
    object_class: Optional[str] = None,
    family: Optional[str] = None,
    mounting_type: Optional[str] = None,
    application: Optional[str] = None,
    tronix_category_slug: Optional[str] = None,
    flex_category_slug: Optional[str] = None,
    ip_rating: Optional[str] = None,
    body_finish: Optional[str] = None,
    voltage: Optional[str] = None,
    cct: Optional[int] = None,
    min_power: Optional[float] = None,
    max_power: Optional[float] = None,
    min_beam: Optional[float] = None,
    max_beam: Optional[float] = None,
    min_cri: Optional[int] = None,
    sort_by: str = "name",
    sort_dir: str = "asc",
    page: int = 1,
    page_size: int = 24,
    group_by: Optional[str] = None,
):
    """
    Search and filter products from the search_documents index.
    Returns paginated results + facet counts.
    group_by=family: groups results by family name within collection (one card per family).
    """
    query = {}

    # Normalize collection slug (e.g. lumiarc → lumi-arc)
    collection = _normalize_collection(collection)

    if q:
        query["$text"] = {"$search": q}

    if collection:
        query["primary_collection"] = collection
        # Exclude accessories/profiles for specialized collections (unless explicit object_class filter)
        if not object_class:
            _apply_collection_exclusions(query, collection)
    if category:
        query["primary_category"] = category
    if object_class:
        query["object_class"] = object_class
    if family:
        query["family_slug"] = family
    if mounting_type:
        query["mounting_type_slug"] = mounting_type
    if application:
        query["application_slugs"] = application
    if tronix_category_slug:
        query["tronix_category_slugs"] = tronix_category_slug
    if flex_category_slug:
        query["flex_category_slugs"] = flex_category_slug
    if ip_rating:
        query["$or"] = [
            {"ip_rating_normalized": ip_rating},
            {"ip_rating_options": ip_rating},
        ]
    if body_finish:
        query["$or"] = query.get("$or", []) or []
        if "ip_rating_normalized" not in str(query.get("$or", "")):
            query["$or"] = [
                {"body_finish_normalized": body_finish},
                {"body_finish_options": body_finish},
            ]
        else:
            query["body_finish_normalized"] = body_finish
    if voltage:
        query["input_voltage_normalized"] = voltage
    if cct:
        query["cct_values"] = cct
    if min_power is not None:
        query["power_numeric"] = query.get("power_numeric", {})
        query["power_numeric"]["$gte"] = min_power
    if max_power is not None:
        query.setdefault("power_numeric", {})["$lte"] = max_power
    if min_beam is not None:
        query.setdefault("beam_angle_numeric", {})["$gte"] = min_beam
    if max_beam is not None:
        query.setdefault("beam_angle_numeric", {})["$lte"] = max_beam
    if min_cri is not None:
        query["cri_numeric"] = {"$gte": min_cri}

    skip = (page - 1) * page_size

    # Family-grouped mode: aggregate one card per family
    if group_by == "family":
        # For tronix/flex category filters, query products collection directly
        # because search_documents aggregates at parent level, mixing categories
        if tronix_category_slug or flex_category_slug:
            return await _grouped_from_products(
                collection=collection,
                tronix_category_slug=tronix_category_slug,
                flex_category_slug=flex_category_slug,
                q=q,
                sort_by=sort_by,
                sort_dir=sort_dir,
                page=page,
                page_size=page_size,
            )

        sort_field = {
            "name": "family",
            "family": "family",
            "power": "power_numeric",
            "variants": "total_variants",
        }.get(sort_by, "family")
        sort_direction = -1 if sort_dir == "desc" else 1

        pipeline = [
            {"$match": query},
            {"$sort": {"variant_count": -1}},
            {"$group": {
                "_id": {"family": "$family", "collection": "$primary_collection"},
                "family": {"$first": "$family"},
                "family_slug": {"$first": "$family_slug"},
                "primary_collection": {"$first": "$primary_collection"},
                "primary_image": {"$first": "$primary_image"},
                "primary_category": {"$first": "$primary_category"},
                "primary_category_name": {"$first": "$primary_category_name"},
                "object_class": {"$first": "$object_class"},
                "canonical_slug": {"$first": "$canonical_slug"},
                "base_code": {"$first": "$base_code"},
                "product_id": {"$first": "$product_id"},
                "product_count": {"$sum": 1},
                "total_variants": {"$sum": "$variant_count"},
                "ip_rating_normalized": {"$first": "$ip_rating_normalized"},
                "power_numeric": {"$first": "$power_numeric"},
                "cct_values": {"$first": "$cct_values"},
            }},
            {"$sort": {sort_field: sort_direction}},
            {"$facet": {
                "results": [{"$skip": skip}, {"$limit": page_size}],
                "count": [{"$count": "total"}],
            }},
        ]

        agg_result = await db.search_documents.aggregate(pipeline).to_list(length=1)
        agg = agg_result[0] if agg_result else {"results": [], "count": []}
        grouped_results = agg.get("results", [])
        total_count = agg["count"][0]["total"] if agg.get("count") else 0

        # Clean up results: use family_slug for URL if product_count > 1, canonical_slug if 1
        for r in grouped_results:
            r.pop("_id", None)
            r["variant_count"] = r.pop("total_variants", 0)
            pc = r.get("product_count", 1)
            if pc > 1:
                # Multiple articles — link to family page using family_slug
                r["canonical_slug"] = r.get("family_slug") or r.get("family", "").lower().replace(" ", "-")

        facets = await compute_facets(query)

        return {
            "total": total_count,
            "page": page,
            "page_size": page_size,
            "total_pages": (total_count + page_size - 1) // page_size,
            "results": grouped_results,
            "facets": facets,
            "grouped": True,
        }

    # Default: individual product mode
    sort_field = {
        "name": "name",
        "family": "family",
        "power": "power_numeric",
        "variants": "variant_count",
    }.get(sort_by, "name")
    sort_direction = -1 if sort_dir == "desc" else 1

    total = await db.search_documents.count_documents(query)
    cursor = db.search_documents.find(
        query,
        {"_id": 0, "searchable_text": 0}
    ).sort(sort_field, sort_direction).skip(skip).limit(page_size)

    results = await cursor.to_list(length=page_size)

    facets = await compute_facets(query)

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "results": results,
        "facets": facets,
    }


async def compute_facets(base_query):
    """Compute facet counts for filter sidebar."""
    facets = {}

    facet_fields = [
        ("collections", "primary_collection"),
        ("categories", "primary_category"),
        ("object_classes", "object_class"),
        ("mounting_types", "mounting_type_slug"),
        ("ip_ratings", "ip_rating_normalized"),
        ("body_finishes", "body_finish_normalized"),
        ("input_voltages", "input_voltage_normalized"),
    ]

    for facet_name, field in facet_fields:
        pipeline = [
            {"$match": base_query},
            {"$group": {"_id": f"${field}", "count": {"$sum": 1}}},
            {"$match": {"_id": {"$ne": None}}},
            {"$sort": {"count": -1}},
            {"$limit": 50},
        ]
        cursor = db.search_documents.aggregate(pipeline)
        results = await cursor.to_list(length=50)
        facets[facet_name] = [{"value": r["_id"], "count": r["count"]} for r in results]

    # CCT facets (from array field)
    cct_pipeline = [
        {"$match": base_query},
        {"$unwind": "$cct_values"},
        {"$group": {"_id": "$cct_values", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    cct_results = await db.search_documents.aggregate(cct_pipeline).to_list(length=20)
    facets["cct_values"] = [{"value": r["_id"], "count": r["count"]} for r in cct_results]

    # Power range
    power_pipeline = [
        {"$match": {**base_query, "power_numeric": {"$exists": True, "$ne": None}}},
        {"$group": {
            "_id": None,
            "min": {"$min": "$power_numeric"},
            "max": {"$max": "$power_numeric"},
            "avg": {"$avg": "$power_numeric"},
        }},
    ]
    power_result = await db.search_documents.aggregate(power_pipeline).to_list(length=1)
    if power_result:
        facets["power_range"] = {
            "min": power_result[0]["min"],
            "max": power_result[0]["max"],
            "avg": round(power_result[0]["avg"], 1),
        }

    # Beam angle range
    beam_pipeline = [
        {"$match": {**base_query, "beam_angle_numeric": {"$exists": True, "$ne": None}}},
        {"$group": {
            "_id": None,
            "min": {"$min": "$beam_angle_numeric"},
            "max": {"$max": "$beam_angle_numeric"},
        }},
    ]
    beam_result = await db.search_documents.aggregate(beam_pipeline).to_list(length=1)
    if beam_result:
        facets["beam_angle_range"] = {
            "min": beam_result[0]["min"],
            "max": beam_result[0]["max"],
        }

    return facets


@router.get("/facets")
async def get_facets(
    collection: Optional[str] = None,
    category: Optional[str] = None,
    object_class: Optional[str] = None,
):
    """Get facet counts for a given scope (no products returned)."""
    query = {}
    if collection:
        query["primary_collection"] = collection
    if category:
        query["primary_category"] = category
    if object_class:
        query["object_class"] = object_class

    facets = await compute_facets(query)
    total = await db.search_documents.count_documents(query)

    return {"total": total, "facets": facets}


@router.get("/stats")
async def get_search_stats():
    """Return search index statistics."""
    total = await db.search_documents.count_documents({})

    # Object class breakdown
    obj_pipeline = [
        {"$group": {"_id": "$object_class", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    obj_counts = await db.search_documents.aggregate(obj_pipeline).to_list(length=20)

    # Collection breakdown
    coll_pipeline = [
        {"$group": {"_id": "$primary_collection", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    coll_counts = await db.search_documents.aggregate(coll_pipeline).to_list(length=20)

    # Filter coverage
    coverage = {}
    for field in ["power_numeric", "lumen_numeric", "beam_angle_numeric", "cri_numeric",
                   "ip_rating_normalized", "body_finish_normalized", "input_voltage_normalized"]:
        count = await db.search_documents.count_documents({field: {"$exists": True, "$ne": None}})
        coverage[field] = {"count": count, "percentage": round(count / total * 100, 1) if total else 0}

    cct_count = await db.search_documents.count_documents({"cct_values": {"$exists": True, "$ne": []}})
    coverage["cct_values"] = {"count": cct_count, "percentage": round(cct_count / total * 100, 1) if total else 0}

    return {
        "total_indexed": total,
        "by_object_class": {r["_id"]: r["count"] for r in obj_counts},
        "by_collection": {r["_id"]: r["count"] for r in coll_counts},
        "filter_coverage": coverage,
        "excluded_from_index": {
            "public_visible_false": await db.products.count_documents({"is_parent": True, "public_visible": False}),
            "cus_products": await db.products.count_documents({"is_custom": True}),
        },
        "edge_cases": {
            "orphan_variants": await db.products.count_documents({"is_parent": {"$ne": True}, "parent_id": {"$exists": False}}),
            "familyless": await db.products.count_documents({"family": None}),
            "auto_promoted_parents": await db.products.count_documents({"promoted_to_parent": True}),
            "medium_confidence_families": await db.products.count_documents({"family_assigned_by": {"$regex": "ld_model|brand_name"}}),
        },
    }



@router.get("/autocomplete")
async def autocomplete_search(q: str = "", limit: int = 8):
    """
    Fast autocomplete endpoint for global search.
    Searches by base_code, family name, product name, and searchable_text.
    Returns grouped results with thumbnails for instant preview.
    """
    if not q or len(q) < 2:
        return {"results": [], "query": q}

    escaped = re.escape(q)

    # Strategy 1: Regex prefix match on base_code (highest precision)
    base_code_results = await db.search_documents.find(
        {"base_code": {"$regex": f"^{escaped}", "$options": "i"}},
        {"_id": 0, "product_id": 1, "base_code": 1, "family": 1, "family_slug": 1,
         "canonical_slug": 1, "primary_image": 1, "primary_collection": 1,
         "primary_category_name": 1, "variant_count": 1, "name": 1}
    ).limit(limit).to_list(length=limit)

    # Strategy 2: Regex match on family name
    family_results = await db.search_documents.find(
        {"family": {"$regex": escaped, "$options": "i"},
         "base_code": {"$nin": [r["base_code"] for r in base_code_results]}},
        {"_id": 0, "product_id": 1, "base_code": 1, "family": 1, "family_slug": 1,
         "canonical_slug": 1, "primary_image": 1, "primary_collection": 1,
         "primary_category_name": 1, "variant_count": 1, "name": 1}
    ).limit(limit).to_list(length=limit)

    # Strategy 3: Full-text search as fallback (catches partial name matches)
    seen_codes = {r["base_code"] for r in base_code_results + family_results}
    remaining = limit - len(base_code_results) - len(family_results)
    text_results = []
    if remaining > 0:
        try:
            text_results = await db.search_documents.find(
                {"$text": {"$search": q}, "base_code": {"$nin": list(seen_codes)}},
                {"_id": 0, "product_id": 1, "base_code": 1, "family": 1, "family_slug": 1,
                 "canonical_slug": 1, "primary_image": 1, "primary_collection": 1,
                 "primary_category_name": 1, "variant_count": 1, "name": 1,
                 "score": {"$meta": "textScore"}}
            ).sort([("score", {"$meta": "textScore"})]).limit(remaining).to_list(length=remaining)
        except Exception:
            pass

    # Merge and deduplicate, prioritize base_code matches
    all_results = base_code_results + family_results + text_results
    seen = set()
    deduped = []
    for r in all_results:
        key = r.get("canonical_slug") or r.get("base_code")
        if key not in seen:
            seen.add(key)
            r.pop("score", None)
            # Build the navigation URL
            col = r.get("primary_collection", "")
            slug = r.get("canonical_slug") or r.get("family_slug", "")
            r["url"] = f"/{col}/{slug}" if col and slug else f"/products/catalog?q={q}"
            deduped.append(r)
        if len(deduped) >= limit:
            break

    return {"results": deduped, "query": q, "total": len(deduped)}


@router.post("/track-click")
async def track_search_click(data: dict):
    """Track when a user clicks a search result for popularity ranking."""
    from datetime import datetime, timezone
    family = data.get("family")
    base_code = data.get("base_code")
    query = data.get("query", "")
    if not family:
        return {"ok": False}

    await db.search_analytics.update_one(
        {"family": family, "base_code": base_code},
        {
            "$inc": {"click_count": 1},
            "$set": {"last_clicked": datetime.now(timezone.utc).isoformat(), "last_query": query},
            "$setOnInsert": {"first_clicked": datetime.now(timezone.utc).isoformat()}
        },
        upsert=True
    )
    return {"ok": True}


@router.get("/popular")
async def get_popular_searches(limit: int = 8):
    """Return popular/trending product families based on click data, with fallback to variant count."""
    # Try click-based popularity first
    popular_clicks = await db.search_analytics.find(
        {}, {"_id": 0, "family": 1, "base_code": 1, "click_count": 1}
    ).sort("click_count", -1).limit(limit).to_list(length=limit)

    results = []
    seen_families = set()

    # Add click-based results
    for click in popular_clicks:
        fam = click.get("family")
        if fam in seen_families:
            continue
        sd = await db.search_documents.find_one(
            {"family": fam},
            {"_id": 0, "family": 1, "base_code": 1, "canonical_slug": 1, "primary_image": 1,
             "primary_collection": 1, "primary_category_name": 1, "variant_count": 1}
        )
        if sd:
            col = sd.get("primary_collection", "")
            slug = sd.get("canonical_slug") or ""
            sd["url"] = f"/{col}/{slug}" if col and slug else ""
            sd["click_count"] = click.get("click_count", 0)
            results.append(sd)
            seen_families.add(fam)

    # Fill remaining slots with top families by variant count
    if len(results) < limit:
        remaining = limit - len(results)
        fallback = await db.search_documents.find(
            {"family": {"$nin": list(seen_families)}, "variant_count": {"$gt": 5},
             "primary_collection": {"$in": ["lumi-indoor", "lumi-outdoor", "lumi-deco", "lumi-arc"]}},
            {"_id": 0, "family": 1, "base_code": 1, "canonical_slug": 1, "primary_image": 1,
             "primary_collection": 1, "primary_category_name": 1, "variant_count": 1}
        ).sort("variant_count", -1).limit(remaining * 3).to_list(length=remaining * 3)

        # Deduplicate by family
        for sd in fallback:
            fam = sd.get("family")
            if fam in seen_families:
                continue
            col = sd.get("primary_collection", "")
            slug = sd.get("canonical_slug") or ""
            sd["url"] = f"/{col}/{slug}" if col and slug else ""
            sd["click_count"] = 0
            results.append(sd)
            seen_families.add(fam)
            if len(results) >= limit:
                break

    # Quick search tags (top categories)
    tags = [
        {"label": "Spot Light", "query": "spot light"},
        {"label": "Down Light", "query": "down light"},
        {"label": "Wall Light", "query": "wall light"},
        {"label": "Pendant Light", "query": "pendant"},
        {"label": "Linear Light", "query": "linear"},
        {"label": "Track Light", "query": "track light"},
    ]

    return {"popular": results, "tags": tags}


@router.get("/family/{family_slug}")
async def get_family_detail(family_slug: str, collection: Optional[str] = None):
    """
    Get a family's parent product + all variant products.
    Looks up by canonical_slug first, then family_slug.
    If family_slug matches multiple docs, returns disambiguation list.
    """
    # Normalize collection slug (e.g. lumiarc → lumi-arc)
    collection = _normalize_collection(collection)
    # Projection for variant documents
    variant_projection = {
        "_id": 0,
        "product_id": 1,
        "base_code": 1,
        "name": 1,
        "family": 1,
        "power_numeric": 1,
        "lumen_numeric": 1,
        "beam_angle_numeric": 1,
        "cri_numeric": 1,
        "cct_values": 1,
        "ip_rating_normalized": 1,
        "ip_rating": 1,
        "body_finish_normalized": 1,
        "input_voltage_normalized": 1,
        "primary_image": 1,
        "images": 1,
        "image_url": 1,
        "display_image": 1,
        "description": 1,
        "skus": 1,
        "base_specifications": 1,
        "mounting_type_slug": 1,
        "collection_slug": 1,
    }

    # 1. Try canonical_slug first (exact unique match)
    parent = await db.search_documents.find_one(
        {"canonical_slug": family_slug},
        {"_id": 0, "searchable_text": 0}
    )

    if not parent:
        # 2. Try family_slug — might match multiple docs (multi-article family)
        query = {"family_slug": family_slug}
        if collection:
            query["primary_collection"] = collection
        matches = await db.search_documents.find(
            query,
            {"_id": 0, "searchable_text": 0}
        ).sort("variant_count", -1).to_list(length=200)

        # Fallback: if collection filter returned nothing, try without it (supports redirects)
        if not matches and collection:
            matches = await db.search_documents.find(
                {"family_slug": family_slug},
                {"_id": 0, "searchable_text": 0}
            ).sort("variant_count", -1).to_list(length=200)

        if not matches:
            raise HTTPException(status_code=404, detail=f"Family '{family_slug}' not found")

        if len(matches) == 1:
            parent = matches[0]
        else:
            # Multi-article family (e.g. GARDEN has 13 articles in lumi-outdoor)
            # The best representative becomes the parent
            parent = matches[0]
            # All matched products become the "variants" — each is a different article
            # We fetch actual DB variants for each article and merge them
            all_variants = []
            for m in matches:
                variant_query = {"parent_id": m["product_id"], "is_custom": {"$ne": True}}
                if collection:
                    variant_query["collection_slug"] = collection
                product_variants = await db.products.find(
                    variant_query,
                    variant_projection
                ).to_list(length=500)
                if product_variants:
                    all_variants.extend(product_variants)
                else:
                    # If no child variants, treat the article itself as a variant entry
                    all_variants.append({
                        "product_id": m.get("product_id"),
                        "base_code": m.get("base_code"),
                        "name": m.get("name"),
                        "family": m.get("family"),
                        "power_numeric": m.get("power_numeric"),
                        "lumen_numeric": m.get("lumen_numeric"),
                        "beam_angle_numeric": m.get("beam_angle_numeric"),
                        "cri_numeric": m.get("cri_numeric"),
                        "cct_values": m.get("cct_values"),
                        "ip_rating_normalized": m.get("ip_rating_normalized"),
                        "body_finish_normalized": m.get("body_finish_normalized"),
                        "input_voltage_normalized": m.get("input_voltage_normalized"),
                        "primary_image": m.get("primary_image"),
                        "images": m.get("images"),
                        "skus": m.get("skus"),
                        "base_specifications": m.get("base_specifications"),
                        "mounting_type_slug": m.get("mounting_type_slug"),
                    })

            # Build attribute options from all variants
            attr_options = {
                "power": sorted(set(v.get("power_numeric") for v in all_variants if v.get("power_numeric") is not None)),
                "beam_angle": sorted(set(v.get("beam_angle_numeric") for v in all_variants if v.get("beam_angle_numeric") is not None)),
                "cri": sorted(set(v.get("cri_numeric") for v in all_variants if v.get("cri_numeric") is not None)),
                "cct": sorted(set(c for v in all_variants for c in (v.get("cct_values") or []))),
                "ip_rating": sorted(set(
                    r for v in all_variants
                    for r in (v.get("ip_rating_normalized") if isinstance(v.get("ip_rating_normalized"), list) else [v.get("ip_rating_normalized")] if v.get("ip_rating_normalized") else [])
                )),
                "body_finish": sorted(set(
                    f for v in all_variants
                    for f in ([v.get("body_finish_normalized")] if isinstance(v.get("body_finish_normalized"), str) else (v.get("body_finish_normalized") or []))
                    if f
                )),
                "voltage": sorted(set(
                    vol for v in all_variants
                    for vol in ([v.get("input_voltage_normalized")] if isinstance(v.get("input_voltage_normalized"), str) else (v.get("input_voltage_normalized") or []))
                    if vol
                )),
            }

            # Sibling families — same collection AND same category
            sibling_query = {
                "primary_collection": parent.get("primary_collection"),
                "object_class": parent.get("object_class"),
                "primary_category": parent.get("primary_category"),
                "family_slug": {"$ne": parent.get("family_slug")},
            }
            siblings = await db.search_documents.find(
                sibling_query,
                {"_id": 0, "family": 1, "canonical_slug": 1, "family_slug": 1, "primary_image": 1, "primary_category_name": 1, "variant_count": 1}
            ).sort("family", 1).limit(8).to_list(length=8)
            # Deduplicate siblings by family name
            seen_families = set()
            unique_siblings = []
            for s in siblings:
                if s.get("family") not in seen_families:
                    seen_families.add(s.get("family"))
                    unique_siblings.append(s)

            return {
                "parent": parent,
                "variants": all_variants,
                "variant_count": len(all_variants),
                "attribute_options": attr_options,
                "sibling_families": unique_siblings,
                "system_family_type": None,
                "multi_article_family": True,
                "article_count": len(matches),
            }

    # 3. Get all variants from products collection
    variant_query = {"parent_id": parent["product_id"], "is_custom": {"$ne": True}}
    if collection:
        variant_query["collection_slug"] = collection
    variants_cursor = db.products.find(
        variant_query,
        variant_projection
    ).sort("name", 1)
    variants = await variants_cursor.to_list(length=500)

    # 3b. If no child variants, include the parent itself as a variant entry
    if not variants:
        parent_product = await db.products.find_one(
            {"product_id": parent["product_id"]},
            variant_projection
        )
        if parent_product:
            variants = [parent_product]

    # 4. Extract unique variant attribute options for selectors
    attr_options = {
        "power": sorted(set(v.get("power_numeric") for v in variants if v.get("power_numeric") is not None)),
        "beam_angle": sorted(set(v.get("beam_angle_numeric") for v in variants if v.get("beam_angle_numeric") is not None)),
        "cri": sorted(set(v.get("cri_numeric") for v in variants if v.get("cri_numeric") is not None)),
        "cct": sorted(set(c for v in variants for c in (v.get("cct_values") or []))),
        "ip_rating": sorted(set(v.get("ip_rating_normalized") for v in variants if v.get("ip_rating_normalized"))),
        "body_finish": sorted(set(v.get("body_finish_normalized") for v in variants if v.get("body_finish_normalized"))),
        "voltage": sorted(set(v.get("input_voltage_normalized") for v in variants if v.get("input_voltage_normalized"))),
    }

    # 5. Get sibling families — same collection AND same category (e.g. other wall-lights)
    sibling_query = {
        "primary_collection": parent.get("primary_collection"),
        "object_class": parent.get("object_class"),
        "primary_category": parent.get("primary_category"),
        "family_slug": {"$ne": parent.get("family_slug")},
    }
    siblings_cursor = db.search_documents.find(
        sibling_query,
        {"_id": 0, "family": 1, "canonical_slug": 1, "family_slug": 1, "primary_image": 1, "primary_category_name": 1, "variant_count": 1}
    ).sort("family", 1).limit(50)
    raw_siblings = await siblings_cursor.to_list(length=50)
    # Deduplicate by family name
    seen_fam = set()
    siblings = []
    for s in raw_siblings:
        if s.get("family") not in seen_fam:
            seen_fam.add(s.get("family"))
            siblings.append(s)
            if len(siblings) >= 8:
                break

    # 6. Classify system family type for configurator rendering
    system_family_type = None
    obj_class = parent.get("object_class", "")
    p_cat = (parent.get("primary_category") or "").lower()
    p_collection = (parent.get("primary_collection") or "").lower()

    if obj_class == "system" or (p_collection == "lumi-sys" and "magnetic" in p_cat):
        system_family_type = "magnetic-track"
    elif obj_class == "system" or (p_collection == "lumi-sys" and ("linear" in p_cat or "profile" in p_cat)):
        system_family_type = "linear-system"
    elif "modular" in p_cat or "neon" in p_cat:
        system_family_type = "modular-system"

    return {
        "parent": parent,
        "variants": variants,
        "variant_count": len(variants),
        "attribute_options": attr_options,
        "sibling_families": siblings,
        "system_family_type": system_family_type,
    }


@router.get("/collections")
async def get_collections_summary():
    """
    Get all collections with product counts and sample families.
    Powers the products landing / discovery page.
    """
    pipeline = [
        {"$match": {"object_class": "luminaire"}},
        {"$group": {
            "_id": "$primary_collection",
            "count": {"$sum": 1},
            "categories": {"$addToSet": "$primary_category"},
            "sample_image": {"$first": "$primary_image"},
        }},
        {"$sort": {"count": -1}},
    ]
    results = await db.search_documents.aggregate(pipeline).to_list(length=30)

    collections = []
    for r in results:
        if r["_id"]:
            collections.append({
                "slug": r["_id"],
                "name": r["_id"].replace("-", " ").title(),
                "product_count": r["count"],
                "categories": sorted(r["categories"])[:10],
                "sample_image": r["sample_image"],
            })

    return {"collections": collections}


@router.get("/resolve/{product_ref}")
async def resolve_product_to_family(product_ref: str):
    """
    Resolve a product_id, base_code, or slug to its canonical family URL.
    Used for legacy UUID URL redirects.
    """
    # Try product_id match first (UUID format)
    product = await db.products.find_one(
        {"product_id": product_ref},
        {"_id": 0, "product_id": 1, "family": 1, "parent_id": 1, "is_parent": 1}
    )
    # Fall back to base_code match (case-insensitive)
    if not product:
        product = await db.products.find_one(
            {"base_code": {"$regex": f"^{product_ref}$", "$options": "i"}},
            {"_id": 0, "product_id": 1, "family": 1, "parent_id": 1, "is_parent": 1}
        )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Resolve to parent family
    parent_id = product.get("parent_id") if not product.get("is_parent") else product["product_id"]
    if parent_id:
        parent_doc = await db.search_documents.find_one(
            {"product_id": parent_id},
            {"_id": 0, "canonical_slug": 1, "family_slug": 1, "primary_collection": 1}
        )
        if parent_doc:
            slug = parent_doc.get("canonical_slug") or parent_doc["family_slug"]
            return {
                "canonical_slug": slug,
                "collection": parent_doc["primary_collection"],
                "redirect_url": f"/{parent_doc['primary_collection']}/{slug}"
            }

    # If no parent linkage, try to find in search_documents directly
    search_doc = await db.search_documents.find_one(
        {"product_id": product["product_id"]},
        {"_id": 0, "canonical_slug": 1, "family_slug": 1, "primary_collection": 1}
    )
    if search_doc:
        slug = search_doc.get("canonical_slug") or search_doc["family_slug"]
        return {
            "canonical_slug": slug,
            "collection": search_doc["primary_collection"],
            "redirect_url": f"/{search_doc['primary_collection']}/{slug}"
        }

    raise HTTPException(status_code=404, detail="Cannot resolve to canonical family URL")


@router.get("/featured-families")
async def get_featured_families(limit: int = 8):
    """
    Get featured family products for homepage widget.
    Prioritizes families with images and high variant counts.
    """
    pipeline = [
        {"$match": {
            "object_class": "luminaire",
            "primary_image": {"$ne": None},
        }},
        {"$sort": {"variant_count": -1}},
        {"$limit": limit},
        {"$project": {
            "_id": 0,
            "product_id": 1,
            "family": 1,
            "family_slug": 1,
            "canonical_slug": 1,
            "primary_collection": 1,
            "primary_category": 1,
            "primary_category_name": 1,
            "primary_image": 1,
            "variant_count": 1,
            "power_numeric": 1,
            "ip_rating_normalized": 1,
        }}
    ]
    results = await db.search_documents.aggregate(pipeline).to_list(length=limit)
    return {"families": results}


@router.get("/manual-review")
async def get_manual_review_queue():
    """
    Returns counts and samples for all items requiring manual review.
    Must remain visible across all phases per user requirement.
    """
    familyless_count = await db.products.count_documents({"family": None, "is_custom": {"$ne": True}})
    orphan_count = await db.products.count_documents({"is_parent": {"$ne": True}, "parent_id": {"$exists": False}, "is_custom": {"$ne": True}})
    auto_promoted_count = await db.products.count_documents({"promoted_to_parent": True})
    no_basecode_count = await db.search_documents.count_documents({"base_code": None})
    zero_sku_parents = await db.search_documents.count_documents({"variant_count": 0})

    # Samples for each queue
    familyless_samples = await db.products.find(
        {"family": None, "is_custom": {"$ne": True}},
        {"_id": 0, "product_id": 1, "name": 1, "base_code": 1, "primary_category": 1}
    ).limit(10).to_list(length=10)

    orphan_samples = await db.products.find(
        {"is_parent": {"$ne": True}, "parent_id": {"$exists": False}, "is_custom": {"$ne": True}},
        {"_id": 0, "product_id": 1, "name": 1, "base_code": 1, "family": 1}
    ).limit(10).to_list(length=10)

    return {
        "summary": {
            "familyless_products": familyless_count,
            "orphan_variants": orphan_count,
            "auto_promoted_parents": auto_promoted_count,
            "no_basecode_parents": no_basecode_count,
            "zero_sku_parents": zero_sku_parents,
            "total_review_items": familyless_count + orphan_count,
        },
        "samples": {
            "familyless": familyless_samples,
            "orphans": orphan_samples,
        }
    }


@router.get("/accessories")
async def get_accessories(
    collection: Optional[str] = None,
    category: Optional[str] = None,
    page: int = 1,
    page_size: int = 24,
):
    """
    Get accessories/components, optionally filtered by collection.
    Used for the dedicated accessories page and the 'Compatible Components' section.
    """
    query = {"object_class": {"$in": ["accessory", "light_engine", "driver", "connector", "diffuser", "end_cap", "track", "profile"]}}
    if collection:
        query["primary_collection"] = collection
    if category:
        query["primary_category"] = category

    total = await db.search_documents.count_documents(query)
    skip = (page - 1) * page_size
    results = await db.search_documents.find(
        query,
        {"_id": 0, "searchable_text": 0}
    ).sort("name", 1).skip(skip).limit(page_size).to_list(length=page_size)

    # Facets for accessories
    cat_pipeline = [
        {"$match": query},
        {"$group": {"_id": "$primary_category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    categories = [{"value": r["_id"], "count": r["count"]} for r in await db.search_documents.aggregate(cat_pipeline).to_list(length=20) if r["_id"]]

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "results": results,
        "categories": categories,
    }


@router.get("/compatible-accessories/{family_slug}")
async def get_compatible_accessories(family_slug: str):
    """
    Public endpoint: returns compatible accessories for a luminaire family.
    Merges manual BOM entries + auto-detected same-collection accessories.
    """
    # 1. Manual BOM entries (admin-curated)
    manual_entries = await db.bom_compatibility.find(
        {"luminaire_family_slug": family_slug}, {"_id": 0}
    ).to_list(length=100)

    manual_slugs = set()
    manual_accessories = []
    for e in manual_entries:
        acc = await db.search_documents.find_one(
            {"canonical_slug": e["accessory_slug"]},
            {"_id": 0, "family": 1, "canonical_slug": 1, "primary_image": 1,
             "name": 1, "object_class": 1, "primary_category_name": 1,
             "primary_collection": 1, "variant_count": 1}
        )
        if acc:
            manual_accessories.append({
                "relationship": e.get("relationship", "compatible"),
                "notes": e.get("notes"),
                **acc,
            })
            manual_slugs.add(e["accessory_slug"])

    # 2. Only show manually curated BOM entries — no auto-detection
    # Auto-detection by collection was too broad and returned irrelevant accessories

    # Separate by relationship tier
    required = [a for a in manual_accessories if a.get("relationship") == "required"]
    recommended = [a for a in manual_accessories if a.get("relationship") == "recommended"]
    compatible = [a for a in manual_accessories if a.get("relationship") == "compatible"]

    return {
        "family_slug": family_slug,
        "required": required,
        "recommended": recommended,
        "compatible": compatible,
        "total": len(required) + len(recommended) + len(compatible),
    }


# ─── Curated Application Families ───────────────────────────────────────────
APPLICATION_FAMILIES = {
    "retail": [
        {"family": "TUBE", "reason": "Track Spotlight System"},
        {"family": "RAYOS", "reason": "Recessed Adjustable Spot"},
        {"family": "GRAIN", "reason": "Compact Display Spotlight"},
        {"family": "DILKON", "reason": "Linear LED System"},
        {"family": "GORDO", "reason": "Architectural Downlight"},
        {"family": "WALL WASHER", "reason": "Display Wall Illumination"},
    ],
    "hospitality": [
        {"family": "EGG", "reason": "Decorative Pendant"},
        {"family": "STRIKE", "reason": "Modern Pendant"},
        {"family": "LAGOON", "reason": "Feature Pendant"},
        {"family": "GORDO", "reason": "Ambient Downlight"},
        {"family": "TUBE", "reason": "Track Accent System"},
        {"family": "LOFT", "reason": "Slim Downlight"},
    ],
    "office": [
        {"family": "DILKON", "reason": "Open-Plan Linear System"},
        {"family": "GLENORA", "reason": "Suspended Linear"},
        {"family": "LOFT", "reason": "Slim Workstation Downlight"},
        {"family": "GORDO", "reason": "Architectural Downlight"},
        {"family": "RAYOS", "reason": "Breakout Area Spotlight"},
        {"family": "GRAIN", "reason": "Task Spotlight"},
    ],
    "healthcare": [
        {"family": "GORDO", "reason": "Anti-Glare Downlight"},
        {"family": "LOFT", "reason": "Slim Panel Downlight"},
        {"family": "DILKON", "reason": "Corridor Linear System"},
        {"family": "GLENORA", "reason": "Ward Linear System"},
        {"family": "RAYOS", "reason": "Examination Spotlight"},
        {"family": "GRAIN", "reason": "Clinical Task Spot"},
    ],
    "education": [
        {"family": "DILKON", "reason": "Classroom Linear System"},
        {"family": "GLENORA", "reason": "Lecture Hall Linear"},
        {"family": "GORDO", "reason": "Library Downlight"},
        {"family": "LOFT", "reason": "Study Area Downlight"},
        {"family": "GRAIN", "reason": "Presentation Spotlight"},
        {"family": "TUBE", "reason": "Gallery Track System"},
    ],
    "residential": [
        {"family": "EGG", "reason": "Decorative Pendant"},
        {"family": "STRIKE", "reason": "Modern Pendant"},
        {"family": "LAGOON", "reason": "Feature Pendant"},
        {"family": "GORDO", "reason": "Ambient Downlight"},
        {"family": "RAYOS", "reason": "Accent Spotlight"},
        {"family": "LOFT", "reason": "Slim Downlight"},
    ],
    "industrial": [
        {"family": "DILKON", "reason": "High-Bay Linear System"},
        {"family": "GLENORA", "reason": "Warehouse Linear"},
        {"family": "TUBE", "reason": "Track Spotlight System"},
        {"family": "GORDO", "reason": "Utility Downlight"},
        {"family": "GRAIN", "reason": "High-Output Spotlight"},
        {"family": "LOFT", "reason": "Flush Downlight"},
    ],
    "outdoor": [
        {"family": "ALISTAIR", "reason": "Architectural Wall Light"},
        {"family": "FOKIDA", "reason": "Garden Spike Light"},
        {"family": "CASPER", "reason": "Path Garden Light"},
        {"family": "ALFIO", "reason": "Bollard Light"},
        {"family": "AARON", "reason": "Street Pole Light"},
        {"family": "FLOOD", "reason": "Area Flood Light"},
    ],
    "museum-gallery": [
        {"family": "TUBE", "reason": "Track Spotlight System"},
        {"family": "RAYOS", "reason": "Precision Recessed Spot"},
        {"family": "WISDOM", "reason": "Wide-Beam Artwork Spot"},
        {"family": "WALL WASHER", "reason": "Even Wall Illumination"},
        {"family": "DILKON", "reason": "Linear Wash System"},
        {"family": "GRAIN", "reason": "Compact Accent Spot"},
    ],
    "jewellery-display": [
        {"family": "GRAIN", "reason": "Compact Showcase Spotlight — ideal for cabinet displays"},
        {"family": "RAYOS", "reason": "Recessed Adjustable Spot — precision aiming for jewellery cases"},
        {"family": "TUBE", "reason": "Track Spotlight System — flexible window & counter accent"},
        {"family": "WISDOM", "reason": "Wide-Beam Display Spot — even illumination for vitrines"},
        {"family": "GORDO", "reason": "Architectural Downlight — ambient store lighting"},
        {"family": "DILKON", "reason": "Linear LED System — counter & shelf illumination"},
        {"family": "REFLEXO", "reason": "High-CRI Recessed Spot — gemstone colour rendering"},
        {"family": "NICE", "reason": "Compact Spot — discreet showcase integration"},
    ],
    "outdoor-guide": [
        {"family": "OVIEDO", "reason": "Projector Series — 15W-500W facade & landscape flood"},
        {"family": "RIBE", "reason": "Inground Uplight — IP67/IP68 walk-over tree & column accent"},
        {"family": "VEJLE", "reason": "High-Power Inground — adjustable tilt for precision uplighting"},
        {"family": "CASTLE", "reason": "Bollard Light — classic architectural pathway guidance"},
        {"family": "RAMSEY", "reason": "Contemporary Bollard — modern urban pathway lighting"},
        {"family": "CALGARY", "reason": "Garden Spike Light — flexible landscape accent"},
        {"family": "FERNIE", "reason": "Wall Light — architectural entrance & facade wash"},
        {"family": "DIKON", "reason": "Step & Linear — recessed wayfinding & step safety"},
    ],
}


@router.get("/application-families/{app_slug}")
async def get_application_families(app_slug: str):
    """Return curated product families for a specific application."""
    db_ref = db
    curated = APPLICATION_FAMILIES.get(app_slug, APPLICATION_FAMILIES.get("retail", []))
    families_out = []

    for entry in curated:
        fam_name = entry["family"]
        sd = await db_ref.search_documents.find_one(
            {"family": fam_name},
            {"_id": 0, "family": 1, "family_slug": 1, "canonical_slug": 1,
             "primary_collection": 1, "primary_image": 1, "display_image": 1,
             "variant_count": 1, "primary_category": 1},
        )
        if not sd:
            continue
        img = sd.get("display_image") or sd.get("primary_image") or ""
        families_out.append({
            "family": sd["family"],
            "family_slug": sd.get("family_slug", ""),
            "canonical_slug": sd.get("canonical_slug", ""),
            "collection": sd.get("primary_collection", ""),
            "image": img,
            "variant_count": sd.get("variant_count", 0),
            "category": sd.get("primary_category", ""),
            "reason": entry["reason"],
        })

    return {"application": app_slug, "families": families_out}
