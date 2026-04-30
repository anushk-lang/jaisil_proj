"""
Refine jewellery-display application product tagging.
Remove overly broad tags and only keep products genuinely relevant for jewellery/display.
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")

# Categories that ARE relevant for jewellery & display lighting
RELEVANT_CATEGORIES = [
    "down-light",
    "spot-light",
    "track-light",
    "ceiling-recessed-light",
    "linear-light",
    "strip-light",
    "panel-light",
    "linear-system",
    "track-accessories",
    "magnetic-light",
    "led-modules",
    "ceiling-light",
    "ceiling-surface-light",
    "combo-light",
    "picture-light",
]

async def refine_tagging():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Step 1: Remove jewellery-display from ALL products first
    result = await db.products.update_many(
        {"application_slugs": "jewellery-display"},
        {"$pull": {"application_slugs": "jewellery-display"}}
    )
    print(f"Cleared jewellery-display from {result.modified_count} products")
    
    # Also clear from search_documents
    result = await db.search_documents.update_many(
        {"application_slugs": "jewellery-display"},
        {"$pull": {"application_slugs": "jewellery-display"}}
    )
    print(f"Cleared from {result.modified_count} search documents")
    
    # Step 2: Re-tag only relevant categories
    total = 0
    for cat in RELEVANT_CATEGORIES:
        result = await db.products.update_many(
            {"category_slug": cat},
            {"$addToSet": {"application_slugs": "jewellery-display"}}
        )
        if result.modified_count > 0:
            print(f"  Tagged {result.modified_count} products in '{cat}'")
            total += result.modified_count
        
        # Also tag search_documents
        await db.search_documents.update_many(
            {"category_slug": cat},
            {"$addToSet": {"application_slugs": "jewellery-display"}}
        )
    
    # Step 3: Final count
    product_count = await db.products.count_documents({"application_slugs": "jewellery-display"})
    search_count = await db.search_documents.count_documents({"application_slugs": "jewellery-display"})
    
    print(f"\n=== Refined Summary ===")
    print(f"Products tagged: {product_count}")
    print(f"Search docs tagged: {search_count}")
    
    # Breakdown
    pipeline = [
        {"$match": {"application_slugs": "jewellery-display"}},
        {"$group": {"_id": "$category_slug", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    breakdown = await db.products.aggregate(pipeline).to_list(20)
    print("\nCategory breakdown:")
    for item in breakdown:
        print(f"  {item['_id']}: {item['count']} products")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(refine_tagging())
