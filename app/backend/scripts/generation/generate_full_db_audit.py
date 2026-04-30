"""
Comprehensive Product Database Audit Generator
Generates a multi-sheet Excel file with full database structure,
product data, URL mappings, and data quality analysis.
"""
import os
import sys
from datetime import datetime
from pymongo import MongoClient
import pandas as pd
from collections import Counter, defaultdict

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
OUTPUT_PATH = "/app/FULL_DATABASE_AUDIT.xlsx"

client = MongoClient(MONGO_URL)
db = client[DB_NAME]


def get_summary_sheet():
    """Sheet 1: High-level overview of the entire database."""
    rows = []
    collections_info = [
        ("products", "All product data (parents + variants)"),
        ("product_families", "Grouped product families"),
        ("brands", "Brand/Collection definitions"),
        ("applications", "Application categories (Office, Retail, etc.)"),
        ("mounting_types", "Mounting type taxonomy"),
        ("families", "System families (ILUME-DIM, etc.)"),
        ("saved_configurations", "User-saved system configurations"),
        ("brochure_requests", "Brochure request submissions"),
        ("downloads", "Downloadable resources"),
        ("projects", "Showcase project case studies"),
        ("news", "News/blog posts"),
        ("configurator_families", "Configurator family definitions"),
        ("configurator_components", "Configurator component catalog"),
        ("configurator_variants", "Configurator variant options"),
    ]
    for coll_name, desc in collections_info:
        count = db[coll_name].count_documents({})
        rows.append({
            "Collection": coll_name,
            "Description": desc,
            "Document Count": count,
        })

    # Add summary stats
    parent_count = db.products.count_documents({"is_parent": True})
    variant_count = db.products.count_documents({"is_parent": {"$ne": True}})
    rows.append({"Collection": "---", "Description": "---", "Document Count": "---"})
    rows.append({"Collection": "STATS", "Description": "Parent products", "Document Count": parent_count})
    rows.append({"Collection": "STATS", "Description": "Variant products", "Document Count": variant_count})

    # Collection slug breakdown
    pipeline = [
        {"$group": {"_id": "$collection_slug", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    rows.append({"Collection": "---", "Description": "---", "Document Count": "---"})
    for r in db.products.aggregate(pipeline):
        slug = r["_id"] or "(no collection)"
        rows.append({
            "Collection": "BY COLLECTION",
            "Description": slug,
            "Document Count": r["count"],
        })

    return pd.DataFrame(rows)


def get_collections_sheet():
    """Sheet 2: Breakdown by collection_slug with categories and families."""
    pipeline = [
        {"$group": {
            "_id": {
                "collection": "$collection_slug",
                "category": "$category",
            },
            "total": {"$sum": 1},
            "parents": {"$sum": {"$cond": [{"$eq": ["$is_parent", True]}, 1, 0]}},
            "families": {"$addToSet": "$family"},
        }},
        {"$sort": {"_id.collection": 1, "_id.category": 1}},
    ]
    rows = []
    for r in db.products.aggregate(pipeline):
        coll = (r["_id"].get("collection") or "(no collection)")
        cat = (r["_id"].get("category") or "(no category)")
        fams = [f for f in r["families"] if f]
        rows.append({
            "Collection Slug": coll,
            "Category": cat,
            "Total Products": r["total"],
            "Parent Products": r["parents"],
            "Variant Products": r["total"] - r["parents"],
            "Unique Families": len(fams),
            "Family Names": ", ".join(sorted(fams)[:10]) + ("..." if len(fams) > 10 else ""),
        })
    return pd.DataFrame(rows)


def get_families_sheet():
    """Sheet 3: Product families with counts and sample data."""
    pipeline = [
        {"$group": {
            "_id": "$family",
            "count": {"$sum": 1},
            "parents": {"$sum": {"$cond": [{"$eq": ["$is_parent", True]}, 1, 0]}},
            "collections": {"$addToSet": "$collection_slug"},
            "categories": {"$addToSet": "$category"},
            "sample_base_codes": {"$addToSet": "$base_code"},
        }},
        {"$sort": {"count": -1}},
    ]
    rows = []
    for r in db.products.aggregate(pipeline):
        fam = r["_id"] or "(no family)"
        colls = [c for c in r["collections"] if c]
        cats = [c for c in r["categories"] if c]
        codes = [c for c in r["sample_base_codes"] if c][:5]
        rows.append({
            "Family": fam,
            "Total Products": r["count"],
            "Parent Products": r["parents"],
            "Collections": ", ".join(sorted(colls)),
            "Categories": ", ".join(sorted(cats)[:5]),
            "Sample Base Codes": ", ".join(sorted(codes)),
        })
    return pd.DataFrame(rows)


def get_parent_products_sheet():
    """Sheet 4: All parent products with key fields."""
    parents = list(db.products.find(
        {"is_parent": True},
        {
            "_id": 0, "product_id": 1, "base_code": 1, "name": 1,
            "family": 1, "category": 1, "category_slug": 1,
            "collection_slug": 1, "mounting_type_slug": 1,
            "primary_image": 1, "description": 1, "sku_count": 1,
            "product_type": 1, "application": 1, "is_parent": 1,
            "component_type": 1, "sub_component_type": 1,
        }
    ).sort([("collection_slug", 1), ("family", 1), ("name", 1)]))

    rows = []
    for p in parents:
        has_image = bool(p.get("primary_image") and p["primary_image"] != "/product-images/placeholder.jpg")
        rows.append({
            "Product ID": p.get("product_id", ""),
            "Base Code": p.get("base_code", ""),
            "Name": p.get("name", ""),
            "Family": p.get("family", ""),
            "Category": p.get("category", ""),
            "Category Slug": p.get("category_slug", ""),
            "Collection Slug": p.get("collection_slug", ""),
            "Mounting Type": p.get("mounting_type_slug", ""),
            "Application": p.get("application", ""),
            "Product Type": p.get("product_type", ""),
            "Component Type": p.get("component_type", ""),
            "Sub Component Type": p.get("sub_component_type", ""),
            "SKU Count": p.get("sku_count", 0),
            "Has Image": "Yes" if has_image else "No",
            "Primary Image": p.get("primary_image", ""),
            "Description": (p.get("description", "") or "")[:200],
        })
    return pd.DataFrame(rows)


def get_url_mapping_sheet():
    """Sheet 5: URL routing logic from the frontend."""
    rows = [
        {
            "Route Pattern": "/",
            "Page Component": "PublicHome",
            "Description": "Homepage with hero, featured products, catalogues widget",
            "URL Example": "/",
        },
        {
            "Route Pattern": "/products",
            "Page Component": "ProductsLandingPage",
            "Description": "Products landing page with collection grid",
            "URL Example": "/products",
        },
        {
            "Route Pattern": "/products/catalog",
            "Page Component": "ProductListingShell",
            "Description": "Unified product catalog with filters",
            "URL Example": "/products/catalog",
        },
        {
            "Route Pattern": "/products/accessories",
            "Page Component": "AccessoriesPage",
            "Description": "Accessories listing page",
            "URL Example": "/products/accessories",
        },
        {
            "Route Pattern": "/:collection",
            "Page Component": "ProductListingShell",
            "Description": "Collection listing showing all products in a collection. Uses collection_slug from DB.",
            "URL Example": "/lumi-indoor, /lumi-outdoor, /lumi-flex",
        },
        {
            "Route Pattern": "/:collection/:family",
            "Page Component": "FamilyListingPage",
            "Description": "Family listing within a collection. Shows all products of that family.",
            "URL Example": "/lumi-arc/adler, /lumi-indoor/reflexo",
        },
        {
            "Route Pattern": "/:collection/:family/:productId",
            "Page Component": "ProductDetailPageEnhanced",
            "Description": "Product detail page. productId is the product_id UUID.",
            "URL Example": "/lumi-indoor/reflexo/<uuid>",
        },
        {
            "Route Pattern": "/products/:productId",
            "Page Component": "ProductDetailPageEnhanced",
            "Description": "Legacy product detail route (backward compat)",
            "URL Example": "/products/<uuid>",
        },
        {
            "Route Pattern": "/collections",
            "Page Component": "Collections",
            "Description": "Collections overview page",
            "URL Example": "/collections",
        },
        {
            "Route Pattern": "/collections/:slug",
            "Page Component": "CollectionDetailPage",
            "Description": "Collection detail with filtering",
            "URL Example": "/collections/lumi-flex",
        },
        {
            "Route Pattern": "/catalogues",
            "Page Component": "CataloguesPage",
            "Description": "Brochures/catalogues listing with thumbnails",
            "URL Example": "/catalogues",
        },
        {
            "Route Pattern": "/catalogues/:type/:id",
            "Page Component": "PDFFlipbookViewer",
            "Description": "Fullscreen PDF viewer (dual-page, no download). Type=brochure/catalogue.",
            "URL Example": "/catalogues/brochure/lumibright-main",
        },
        {
            "Route Pattern": "/applications",
            "Page Component": "Applications",
            "Description": "Application categories listing",
            "URL Example": "/applications",
        },
        {
            "Route Pattern": "/applications/:applicationSlug",
            "Page Component": "ApplicationDetailEnhanced",
            "Description": "Application detail with product recommendations",
            "URL Example": "/applications/office",
        },
        {
            "Route Pattern": "/systems",
            "Page Component": "SystemsLanding",
            "Description": "Systems landing page (ILUME-DIM, etc.)",
            "URL Example": "/systems",
        },
        {
            "Route Pattern": "/systems/:familyName",
            "Page Component": "SystemFamilyDetail",
            "Description": "System family detail + Visual Configurator launcher",
            "URL Example": "/systems/ILUME-DIM",
        },
        {
            "Route Pattern": "/shared-config/:shareCode",
            "Page Component": "SharedConfigViewer",
            "Description": "Read-only shared configuration viewer (fullscreen)",
            "URL Example": "/shared-config/S3X8S068",
        },
        {
            "Route Pattern": "/configurator",
            "Page Component": "ConfiguratorLanding",
            "Description": "Legacy configurator landing",
            "URL Example": "/configurator",
        },
        {
            "Route Pattern": "/projects",
            "Page Component": "Projects",
            "Description": "Project showcase listing",
            "URL Example": "/projects",
        },
        {
            "Route Pattern": "/projects/:slug",
            "Page Component": "ProjectDetail",
            "Description": "Project detail page",
            "URL Example": "/projects/dubai-marina-towers",
        },
        {
            "Route Pattern": "/downloads",
            "Page Component": "Downloads",
            "Description": "Downloadable resources",
            "URL Example": "/downloads",
        },
        {
            "Route Pattern": "/news",
            "Page Component": "News",
            "Description": "News/blog listing",
            "URL Example": "/news",
        },
        {
            "Route Pattern": "/news/:slug",
            "Page Component": "NewsDetail",
            "Description": "News article detail",
            "URL Example": "/news/led-lighting-trends-2026",
        },
        {
            "Route Pattern": "/company",
            "Page Component": "Company",
            "Description": "Company/About page",
            "URL Example": "/company",
        },
        {
            "Route Pattern": "/contact",
            "Page Component": "Contact",
            "Description": "Contact page",
            "URL Example": "/contact",
        },
        {
            "Route Pattern": "/admin/data-audit",
            "Page Component": "DataAuditDownload",
            "Description": "Admin page for downloading audit Excel files",
            "URL Example": "/admin/data-audit",
        },
        {
            "Route Pattern": "/admin/*",
            "Page Component": "AdminShell",
            "Description": "Admin dashboard (protected, requires login)",
            "URL Example": "/admin",
        },
    ]
    return pd.DataFrame(rows)


def get_data_schema_sheet():
    """Sheet 6: Field inventory with completeness percentages."""
    # Sample 500 products across different collections to get field inventory
    sample = list(db.products.aggregate([{"$sample": {"size": 500}}]))

    field_counts = Counter()
    field_types = {}
    for doc in sample:
        for key, val in doc.items():
            if key == "_id":
                continue
            field_counts[key] += 1
            if key not in field_types and val is not None:
                field_types[key] = type(val).__name__

    total = len(sample)
    rows = []
    for field in sorted(field_counts.keys()):
        rows.append({
            "Field Name": field,
            "Present In (of 500 sample)": field_counts[field],
            "Completeness %": f"{field_counts[field] / total * 100:.1f}%",
            "Python Type": field_types.get(field, "unknown"),
            "Notes": get_field_notes(field),
        })
    return pd.DataFrame(rows)


def get_field_notes(field):
    """Return human-readable notes for known fields."""
    notes = {
        "product_id": "UUID, primary identifier",
        "base_code": "Product base code (e.g., LB5400)",
        "name": "Display name",
        "family": "Product family grouping (e.g., REFLEXO, ADLER, ILUME-DIM)",
        "category": "Product category (e.g., SPOT LIGHT, TRACK LIGHT)",
        "category_slug": "URL-safe category slug",
        "collection_slug": "Maps to brand/collection (e.g., lumi-indoor, lumi-arc)",
        "primary_image": "Main product image path",
        "images": "Array of image paths",
        "description": "Product description text",
        "skus": "Array of SKU variants with specs",
        "sku_count": "Number of SKU variants",
        "is_parent": "True for parent products, False/missing for variants",
        "mounting_type_slug": "Mounting type slug for filtering",
        "mounting_types": "Array of mounting type slugs",
        "application_slugs": "Array of application category slugs",
        "product_type": "luminaire, accessory, driver, etc.",
        "component_type": "For system products: fixture, track, driver, connector, accessory",
        "sub_component_type": "Sub-classification for components",
        "configurator": "Configurator-related data object",
        "base_specifications": "Core technical specs object",
        "cct_options": "Array of color temperature options",
        "colors": "Array of available colors",
        "created_at": "Creation timestamp",
        "updated_at": "Last update timestamp",
        "searchable_name": "Lowercase searchable name string",
        "display_image": "Resolved display image URL",
        "image_url": "Alternative image URL field",
    }
    return notes.get(field, "")


def get_ilume_dim_sheet():
    """Sheet 7: ILUME-DIM system components breakdown."""
    ilume_products = list(db.products.find(
        {"family": "ILUME-DIM"},
        {"_id": 0}
    ).sort([("component_type", 1), ("name", 1)]))

    rows = []
    for p in ilume_products:
        rows.append({
            "Base Code": p.get("base_code", ""),
            "Name": p.get("name", ""),
            "Component Type": p.get("component_type", ""),
            "Sub Component Type": p.get("sub_component_type", ""),
            "Category": p.get("category", ""),
            "SKU": p.get("sku", ""),
            "Power": p.get("power", ""),
            "Input Voltage": p.get("input_voltage", ""),
            "Description": (p.get("description", "") or "")[:200],
            "Is Parent": p.get("is_parent", ""),
            "Mounting Type": p.get("mounting_type", ""),
            "Material": p.get("material", ""),
            "IP Rating": p.get("ip_rating", ""),
            "Body Finish Options": str(p.get("body_finish_options", "")),
            "Has Image": "Yes" if p.get("primary_image") else "No",
        })
    return pd.DataFrame(rows)


def get_brands_sheet():
    """Sheet 8: All brands/collections."""
    brands = list(db.brands.find({}, {"_id": 0}).sort("name", 1))
    rows = []
    for b in brands:
        # Count products for this brand
        slug = b.get("slug", "")
        product_count = db.products.count_documents({"collection_slug": slug})
        parent_count = db.products.count_documents({"collection_slug": slug, "is_parent": True})
        rows.append({
            "Brand ID": b.get("brand_id", ""),
            "Name": b.get("name", ""),
            "Slug": slug,
            "Tagline": b.get("tagline", ""),
            "Total Products": product_count,
            "Parent Products": parent_count,
            "Categories": ", ".join(b.get("categories", [])[:5]),
            "Has Hero Image": "Yes" if b.get("hero_image") else "No",
        })
    return pd.DataFrame(rows)


def get_mounting_types_sheet():
    """Sheet 9: All mounting types with product counts."""
    mts = list(db.mounting_types.find({}, {"_id": 0}).sort("display_order", 1))
    rows = []
    for mt in mts:
        slug = mt.get("slug", "")
        count = db.products.count_documents({"mounting_type_slug": slug})
        rows.append({
            "Slug": slug,
            "Name": mt.get("name", ""),
            "Display Order": mt.get("display_order", ""),
            "Product Count (by mounting_type_slug)": count,
            "Parent Count (from DB)": mt.get("parent_product_count", ""),
        })
    return pd.DataFrame(rows)


def get_applications_sheet():
    """Sheet 10: Application categories."""
    apps = list(db.applications.find({}, {"_id": 0}).sort("display_order", 1))
    rows = []
    for a in apps:
        rows.append({
            "Application ID": a.get("application_id", ""),
            "Name": a.get("name", ""),
            "Slug": a.get("slug", ""),
            "Tagline": a.get("tagline", ""),
            "Recommended Categories": ", ".join(str(x) for x in a.get("recommended_categories", [])),
            "Featured Collections": ", ".join(str(x) for x in a.get("featured_collections", [])),
            "Display Order": a.get("display_order", ""),
        })
    return pd.DataFrame(rows)


def get_data_quality_sheet():
    """Sheet 11: Data quality red flags and completeness analysis."""
    rows = []

    # Check for products without collection
    no_collection = db.products.count_documents({"collection_slug": None})
    rows.append({
        "Check": "Products without collection_slug",
        "Count": no_collection,
        "Severity": "HIGH" if no_collection > 100 else "MEDIUM",
        "Notes": "These products won't appear in any collection page",
    })

    # Products without family
    no_family = db.products.count_documents({"family": None})
    rows.append({
        "Check": "Products without family",
        "Count": no_family,
        "Severity": "MEDIUM",
        "Notes": "Won't be grouped in family listing pages",
    })

    # Products without images
    no_image = db.products.count_documents({
        "$or": [
            {"primary_image": None},
            {"primary_image": ""},
            {"primary_image": "/product-images/placeholder.jpg"},
        ]
    })
    rows.append({
        "Check": "Products without primary image",
        "Count": no_image,
        "Severity": "HIGH" if no_image > 500 else "MEDIUM",
        "Notes": "Will show placeholder image on frontend",
    })

    # Products without description
    no_desc = db.products.count_documents({
        "$or": [
            {"description": None},
            {"description": ""},
        ]
    })
    rows.append({
        "Check": "Products without description",
        "Count": no_desc,
        "Severity": "LOW",
        "Notes": "Missing product descriptions",
    })

    # Parents without SKUs
    no_skus = db.products.count_documents({
        "is_parent": True,
        "$or": [
            {"skus": None},
            {"skus": []},
            {"sku_count": 0},
        ]
    })
    rows.append({
        "Check": "Parent products without SKUs",
        "Count": no_skus,
        "Severity": "MEDIUM",
        "Notes": "Parent products should have at least one SKU variant",
    })

    # Products without category
    no_cat = db.products.count_documents({"category": None})
    rows.append({
        "Check": "Products without category",
        "Count": no_cat,
        "Severity": "MEDIUM",
        "Notes": "Won't appear under category filters",
    })

    # Products without mounting_type_slug
    no_mount = db.products.count_documents({
        "$or": [
            {"mounting_type_slug": None},
            {"mounting_type_slug": ""},
        ]
    })
    rows.append({
        "Check": "Products without mounting_type_slug",
        "Count": no_mount,
        "Severity": "LOW",
        "Notes": "Won't be filterable by mounting type",
    })

    # Duplicate base_codes
    dup_pipeline = [
        {"$match": {"is_parent": True}},
        {"$group": {"_id": "$base_code", "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 1}}},
        {"$count": "duplicates"},
    ]
    dup_result = list(db.products.aggregate(dup_pipeline))
    dup_count = dup_result[0]["duplicates"] if dup_result else 0
    rows.append({
        "Check": "Duplicate base_codes among parents",
        "Count": dup_count,
        "Severity": "HIGH" if dup_count > 10 else "LOW",
        "Notes": "Same base_code used by multiple parent products",
    })

    return pd.DataFrame(rows)


def generate_audit():
    """Main function to generate the comprehensive audit Excel."""
    print(f"Starting comprehensive database audit at {datetime.now()}")
    print(f"Database: {DB_NAME}")
    print(f"Output: {OUTPUT_PATH}")
    print()

    sheets = {}

    print("1/11 Generating Summary...")
    sheets["Summary"] = get_summary_sheet()

    print("2/11 Generating Collections Breakdown...")
    sheets["Collections x Categories"] = get_collections_sheet()

    print("3/11 Generating Families...")
    sheets["Product Families"] = get_families_sheet()

    print("4/11 Generating Parent Products...")
    sheets["Parent Products"] = get_parent_products_sheet()

    print("5/11 Generating URL Mapping...")
    sheets["URL Routing Logic"] = get_url_mapping_sheet()

    print("6/11 Generating Data Schema...")
    sheets["Data Schema (Fields)"] = get_data_schema_sheet()

    print("7/11 Generating ILUME-DIM System...")
    sheets["ILUME-DIM Components"] = get_ilume_dim_sheet()

    print("8/11 Generating Brands...")
    sheets["Brands"] = get_brands_sheet()

    print("9/11 Generating Mounting Types...")
    sheets["Mounting Types"] = get_mounting_types_sheet()

    print("10/11 Generating Applications...")
    sheets["Applications"] = get_applications_sheet()

    print("11/11 Generating Data Quality...")
    sheets["Data Quality Checks"] = get_data_quality_sheet()

    # Write to Excel with formatting
    print(f"\nWriting Excel file to {OUTPUT_PATH}...")
    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        for sheet_name, df in sheets.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)  # Excel 31 char sheet name limit

            # Auto-adjust column widths
            worksheet = writer.sheets[sheet_name[:31]]
            for col_idx, col in enumerate(df.columns, 1):
                max_len = max(
                    len(str(col)),
                    df[col].astype(str).str.len().max() if len(df) > 0 else 0,
                )
                worksheet.column_dimensions[chr(64 + col_idx) if col_idx <= 26 else "A"].width = min(max_len + 2, 60)

    file_size = os.path.getsize(OUTPUT_PATH)
    print(f"\nAudit complete! File size: {file_size / 1024:.1f} KB")
    print(f"Sheets: {list(sheets.keys())}")
    for name, df in sheets.items():
        print(f"  {name}: {len(df)} rows")


if __name__ == "__main__":
    generate_audit()
