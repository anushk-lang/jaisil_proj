"""
Set up the Jewellery & Display Lighting application:
1. Create the application record in MongoDB
2. Tag relevant existing products with 'jewellery-display' application slug
3. Products are matched by category + specs relevant to jewellery/display lighting
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

async def setup_jewellery_application():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # ── 1. Create or update the application record ──
    app_data = {
        "application_id": "jewellery-display",
        "slug": "jewellery-display",
        "name": "JEWELLERY & DISPLAY",
        "tagline": "Precision LED lighting for luxury retail & showcase displays",
        "hero_image": "/applications/jewellery-display/hero.jpg",
        "description": (
            "Specialist LED lighting solutions engineered to enhance the brilliance of jewellery, "
            "watches, gemstones, and luxury goods. High CRI (90+) ensures true colour rendering, "
            "while low-heat, UV-free technology protects precious items. From intimate showcase cabinets "
            "to grand retail interiors, every fixture is designed to make your merchandise sparkle."
        ),
        "key_benefits": [
            "High CRI 90+ for true colour rendering of gemstones & metals",
            "Low heat & UV-free — protects precious merchandise",
            "Narrow beam angles (10°-25°) for precise accent lighting",
            "Energy efficient with 50,000+ hour lifespan",
            "Miniature form factors for discreet showcase integration"
        ],
        "recommended_categories": [
            "down-light", "spot-light", "linear-light", "cabinet-light",
            "track-light", "ceiling-recessed-light"
        ],
        "featured_collections": ["lumi-indoor", "lumi-pro", "lumi-deco"],
        "typical_requirements": {
            "cri": "90+ (97 for diamond & gemstone displays)",
            "cct": "3000K-4000K warm white for gold, 5000K-6500K daylight for diamonds",
            "beam_angles": "10°-25° narrow for showcase, 45°-60° wide for ambient",
            "ip_rating": "IP20-IP40 (indoor controlled environments)",
            "dimming": "DALI, 0-10V, Triac for scene control"
        },
        "display_order": 10,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    existing = await db.applications.find_one({"slug": "jewellery-display"})
    if existing:
        await db.applications.update_one({"slug": "jewellery-display"}, {"$set": app_data})
        print("Updated existing jewellery-display application")
    else:
        await db.applications.insert_one(app_data)
        print("Created new jewellery-display application")
    
    # ── 2. Tag existing products ──
    # Strategy: Tag products that are relevant to jewellery/display lighting
    # based on their category, specs, and existing application tags
    
    # Categories most relevant to jewellery display lighting
    jewellery_categories = [
        "down-light",
        "spot-light", 
        "track-light",
        "ceiling-recessed-light",
        "linear-light",
        "strip-light",
        "panel-light",
        "cabinet-light",
    ]
    
    # Also tag products already in 'retail' or 'museum-gallery' application
    # that have specs suitable for jewellery (small wattage, high CRI)
    
    total_tagged = 0
    
    # Method 1: Tag by relevant categories with suitable specs
    for cat_slug in jewellery_categories:
        result = await db.products.update_many(
            {
                "category_slug": cat_slug,
                "application_slugs": {"$ne": "jewellery-display"}
            },
            {
                "$addToSet": {"application_slugs": "jewellery-display"}
            }
        )
        if result.modified_count > 0:
            print(f"  Tagged {result.modified_count} products in category '{cat_slug}'")
            total_tagged += result.modified_count
    
    # Method 2: Tag products in retail/museum-gallery applications
    result = await db.products.update_many(
        {
            "application_slugs": {"$in": ["retail", "museum-gallery"]},
            "application_slugs": {"$ne": "jewellery-display"}
        },
        {
            "$addToSet": {"application_slugs": "jewellery-display"}
        }
    )
    if result.modified_count > 0:
        print(f"  Tagged {result.modified_count} retail/museum products")
        total_tagged += result.modified_count
    
    # Method 3: Tag products with small wattage suitable for showcase 
    # (1-10W, typical for cabinet/showcase lighting)
    result = await db.products.update_many(
        {
            "wattage": {"$lte": 10, "$gte": 1},
            "category_slug": {"$in": ["spot-light", "down-light", "ceiling-recessed-light"]},
            "application_slugs": {"$ne": "jewellery-display"}
        },
        {
            "$addToSet": {"application_slugs": "jewellery-display"}
        }
    )
    if result.modified_count > 0:
        print(f"  Tagged {result.modified_count} small-wattage display products")
        total_tagged += result.modified_count
    
    # ── 3. Update search_documents to include the new application ──
    result = await db.search_documents.update_many(
        {
            "category_slug": {"$in": jewellery_categories},
            "application_slugs": {"$ne": "jewellery-display"}
        },
        {
            "$addToSet": {"application_slugs": "jewellery-display"}
        }
    )
    print(f"  Updated {result.modified_count} search documents")
    
    # Also update search docs for retail/museum products
    result = await db.search_documents.update_many(
        {
            "application_slugs": {"$in": ["retail", "museum-gallery"]},
            "application_slugs": {"$ne": "jewellery-display"}
        },
        {
            "$addToSet": {"application_slugs": "jewellery-display"}
        }
    )
    print(f"  Updated {result.modified_count} retail/museum search documents")
    
    # ── 4. Verify counts ──
    product_count = await db.products.count_documents({"application_slugs": "jewellery-display"})
    search_count = await db.search_documents.count_documents({"application_slugs": "jewellery-display"})
    
    print(f"\n=== Summary ===")
    print(f"Total products tagged with jewellery-display: {product_count}")
    print(f"Total search documents updated: {search_count}")
    
    # Show breakdown by category
    pipeline = [
        {"$match": {"application_slugs": "jewellery-display"}},
        {"$group": {"_id": "$category_slug", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 15}
    ]
    breakdown = await db.products.aggregate(pipeline).to_list(15)
    print("\nCategory breakdown:")
    for item in breakdown:
        print(f"  {item['_id']}: {item['count']} products")
    
    # Show breakdown by collection
    pipeline2 = [
        {"$match": {"application_slugs": "jewellery-display"}},
        {"$group": {"_id": "$collection_slug", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    breakdown2 = await db.products.aggregate(pipeline2).to_list(10)
    print("\nCollection breakdown:")
    for item in breakdown2:
        print(f"  {item['_id']}: {item['count']} products")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(setup_jewellery_application())
