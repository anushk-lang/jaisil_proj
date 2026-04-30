"""
Extract application images for the Outdoor Lighting Guide and set up the application.
"""
import asyncio
import os
import fitz
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone

MONGO_URL = os.environ.get("MONGO_URL")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
PDF_PATH = "/tmp/outdoor_catalogue.pdf"
IMG_DIR = "/app/frontend/public/applications/outdoor-guide"

def extract_images():
    os.makedirs(f"{IMG_DIR}/projects", exist_ok=True)
    doc = fitz.open(PDF_PATH)
    
    pages = {
        "hero": 0,                # Cover - OUTDOOR SERIES
        "bollard-zone": 1,        # Castle bollard hero
        "inground-zone": 18,      # Inground Light section
        "garden-zone": 43,        # Calgary/garden page
        "projector-zone": 100,    # Projector lifestyle
        "wall-zone": 148,         # Wall light section - Fernie
        "linear-zone": 187,       # Linear step lights
        "facade-accent": 50,      # Oviedo projector intro
        "pathway-ambient": 13,    # Purley bollard
        # Project images from lifestyle pages
        "projects/facade-lighting": 95,
        "projects/garden-landscape": 44,
        "projects/pathway-bollard": 8,
        "projects/architectural": 101,
        "projects/urban-plaza": 92,
        "projects/wall-accent": 150,
        "projects/step-linear": 186,
        "projects/inground-uplight": 33,
        "projects/heritage": 151,
    }
    
    for name, pg in pages.items():
        if pg < len(doc):
            page = doc[pg]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            path = f"{IMG_DIR}/{name}.jpg"
            pix.save(path)
            print(f"  {name}: page {pg+1}")
    
    doc.close()


async def setup_application():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    app_data = {
        "application_id": "outdoor-guide",
        "slug": "outdoor-guide",
        "name": "OUTDOOR LIGHTING",
        "tagline": "Architectural outdoor LED solutions for landscape, facade & urban environments",
        "hero_image": "/applications/outdoor-guide/hero.jpg",
        "description": (
            "Complete outdoor lighting solutions engineered for durability and performance in all weather conditions. "
            "From bollard pathway lighting to high-power facade projectors, every fixture is IP65-IP68 rated with "
            "marine-grade finishes. Die-cast aluminium construction, UV-stable coatings, and corrosion-resistant "
            "hardware ensure decades of maintenance-free operation in the harshest environments."
        ),
        "key_benefits": [
            "IP65-IP68 weatherproof across the entire range",
            "Die-cast aluminium with marine-grade corrosion resistance",
            "Multiple CCT options: 2700K warm to 6500K daylight",
            "Beam angles from 5° ultra-narrow to 120° wide flood",
            "Dark Grey, Sanded Black & Silver finish options",
            "IK08-IK10 impact resistance for public spaces"
        ],
        "recommended_categories": [
            "bollard-light", "inground-light", "garden-light", "projector-light",
            "flood-light", "wall-light", "linear-light", "spike-light"
        ],
        "featured_collections": ["lumi-outdoor"],
        "display_order": 11,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    existing = await db.applications.find_one({"slug": "outdoor-guide"})
    if existing:
        await db.applications.update_one({"slug": "outdoor-guide"}, {"$set": app_data})
        print("Updated outdoor-guide application")
    else:
        await db.applications.insert_one(app_data)
        print("Created outdoor-guide application")
    
    # Tag outdoor products
    outdoor_cats = ["bollard-light", "inground-light", "garden-light", "projector-light",
                    "flood-light", "spike-light", "street-light"]
    
    result = await db.products.update_many(
        {"collection_slug": "lumi-outdoor", "application_slugs": {"$ne": "outdoor-guide"}},
        {"$addToSet": {"application_slugs": "outdoor-guide"}}
    )
    print(f"Tagged {result.modified_count} outdoor products")
    
    # Update search docs too
    result2 = await db.search_documents.update_many(
        {"collection_slug": "lumi-outdoor", "application_slugs": {"$ne": "outdoor-guide"}},
        {"$addToSet": {"application_slugs": "outdoor-guide"}}
    )
    print(f"Tagged {result2.modified_count} search documents")
    
    client.close()


async def main():
    print("=== Outdoor Lighting Guide Setup ===\n")
    print("Step 1: Extracting images...")
    extract_images()
    print("\nStep 2: Setting up application...")
    await setup_application()
    print("\nDone!")

if __name__ == "__main__":
    asyncio.run(main())
