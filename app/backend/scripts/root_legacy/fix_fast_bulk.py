#!/usr/bin/env python3
"""
FAST BULK FIX - Use bulk operations for speed
Simple strategy: All BOLLARD LIGHT → floor-surface, all STREET LIGHT → pole-mounted
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / 'backend' / '.env')

async def main():
    print("FAST BULK FIX - Category-based mounting assignment")
    print("=" * 70)
    
    client = AsyncIOMotorClient(os.environ['MONGO_URL'])
    db = client[os.environ.get('DB_NAME', 'lumibright_cms')]  # CRITICAL: Use same DB as backend!
    
    category_mappings = [
        ('STREET LIGHT', 'pole-mounted'),
        ('BOLLARD LIGHT', 'floor-surface'),
        ('GARDEN LIGHT', 'spike-mounted'),
        ('WALL LIGHT', 'wall-mounted'),
        ('WALL WASHER', 'wall-mounted'),
        ('PANEL LIGHT', 'ceiling-recessed'),
        ('DOWN LIGHT', 'ceiling-recessed'),
        ('DOWNLIGHT', 'ceiling-recessed'),
        ('PENDANT LIGHT', 'suspended-pendant'),
        ('TRACK LIGHT', 'track-mounted'),
        ('SPOT LIGHT', 'ceiling-recessed'),
        ('UNDERWATER LIGHT', 'underwater-recessed'),
        ('INGROUND LIGHT', 'floor-recessed'),
        ('FLOOD LIGHT', 'bracket-mounted'),
        ('INDUSTRIAL LIGHT', 'bracket-mounted'),
    ]
    
    total_updated = 0
    
    for category, mounting_slug in category_mappings:
        result = await db.products.update_many(
            {"category": category},
            {
                "$set": {
                    "mounting_type_slug": mounting_slug,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                },
                "$unset": {"mounting_type": ""}
            }
        )
        print(f"  {category:25} → {mounting_slug:20} ({result.modified_count} products)")
        total_updated += result.modified_count
    
    print(f"\n✓ Updated {total_updated} products total")
    
    # Verify
    pole = await db.products.count_documents({'mounting_type_slug': 'pole-mounted', 'variant_of': None})
    floor = await db.products.count_documents({'mounting_type_slug': 'floor-surface', 'variant_of': None})
    old_field = await db.products.count_documents({"mounting_type": {"$exists": True}})
    
    print(f"\nVerification:")
    print(f"  Pole-mounted parents: {pole}")
    print(f"  Floor-surface parents: {floor}")
    print(f"  Old field remaining: {old_field}")
    
    # Update mounting_types collection
    all_slugs = await db.products.distinct('mounting_type_slug', {'variant_of': None})
    for slug in all_slugs:
        if slug:
            count = await db.products.count_documents({'mounting_type_slug': slug, 'variant_of': None})
            await db.mounting_types.update_one(
                {'slug': slug},
                {'$set': {'parent_product_count': count}},
                upsert=True
            )
    
    print(f"  ✓ Updated mounting_types collection")
    print("\n" + "=" * 70)
    print("COMPLETE!")
    
    client.close()

asyncio.run(main())
