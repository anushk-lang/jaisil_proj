#!/usr/bin/env python3
"""
Script to add LUMI PRO (LUMI ACOUSTIC) collection to the brands database
"""

import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

async def add_lumi_pro():
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client['lumibright_cms']
    
    # Check if LUMI PRO already exists
    existing = await db.brands.find_one({"slug": "lumi-pro"})
    
    if existing:
        print("✅ LUMI PRO already exists in brands collection")
        print(f"   Name: {existing.get('name')}")
        print(f"   Active: {existing.get('active', True)}")
        print(f"   Hidden: {existing.get('hidden', False)}")
        
        # Update it to make sure it's not hidden
        result = await db.brands.update_one(
            {"slug": "lumi-pro"},
            {
                "$set": {
                    "active": True,
                    "hidden": False,
                    "display_order": 4  # After OUTDOOR, before RETRO
                }
            }
        )
        print(f"✅ Updated LUMI PRO to ensure it's visible")
        
    else:
        print("Creating new LUMI PRO collection in brands...")
        
        # Create LUMI PRO brand document
        lumi_pro = {
            "brand_id": "lumipro",
            "name": "LUMI PRO",
            "slug": "lumi-pro",
            "tagline": "Professional architectural lighting and acoustic solutions",
            "description": "LUMI PRO combines high-performance LED lighting with innovative acoustic absorption technology, perfect for modern office spaces, commercial environments, and architectural projects requiring both illumination and sound management.",
            "hero_image": "/images/collections/dramatic/collection-lumi-pro.png",
            "style": "deltalight",
            "categories": [
                "Acoustic Light",
                "Recessed Profile",
                "Surface Profile",
                "Pendant Profile",
                "Linear Light",
                "Office Light",
                "Wall Profile"
            ],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "active": True,
            "hidden": False,
            "display_order": 4
        }
        
        result = await db.brands.insert_one(lumi_pro)
        print(f"✅ Created LUMI PRO collection")
        print(f"   ID: {result.inserted_id}")
    
    # Count products in LUMI PRO
    product_count = await db.products.count_documents({
        "collection_slug": "lumi-pro",
        "$or": [
            {"variant_of": {"$exists": False}},
            {"variant_of": None}
        ]
    })
    
    print(f"\n✅ LUMI PRO has {product_count} products in database")
    
    # Get sample families
    families = await db.products.distinct("family", {"collection_slug": "lumi-pro"})
    print(f"✅ LUMI PRO has {len(families)} families")
    print(f"\nSample families:")
    for f in sorted(families)[:10]:
        if f:
            count = await db.products.count_documents({
                "collection_slug": "lumi-pro",
                "family": f,
                "$or": [
                    {"variant_of": {"$exists": False}},
                    {"variant_of": None}
                ]
            })
            print(f"  - {f}: {count} products")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(add_lumi_pro())
