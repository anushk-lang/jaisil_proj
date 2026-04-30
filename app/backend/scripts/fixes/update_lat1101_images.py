"""
Update LAT1101 with application images and final enhancements
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import os
from dotenv import load_dotenv

load_dotenv()

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client['lumibright_cms']

async def update_lat1101_images():
    """Add application images to LAT1101"""
    
    product_id = "f8095eb6-f4fc-42e3-8e9b-4ea54243bd0f"
    
    # Application images
    application_images = [
        {
            'url': '/generated-applications/lat1101_pathway_lighting.jpg',
            'alt': 'LAT1101 Linear Inground Light - Pathway Lighting Application',
            'title': 'Modern Pathway Lighting',
            'scene': 'pathway'
        },
        {
            'url': '/generated-applications/lat1101_building_facade.jpg',
            'alt': 'LAT1101 Linear Inground Light - Building Facade Uplighting',
            'title': 'Architectural Facade Lighting',
            'scene': 'facade'
        },
        {
            'url': '/generated-applications/lat1101_plaza_rgb.jpg',
            'alt': 'LAT1101 Linear Inground Light - RGB Color Changing Plaza',
            'title': 'Dynamic RGB Plaza Lighting',
            'scene': 'plaza'
        },
        {
            'url': '/generated-applications/lat1101_garden_steps.jpg',
            'alt': 'LAT1101 Linear Inground Light - Garden Steps Safety Lighting',
            'title': 'Step & Stairway Accent',
            'scene': 'steps'
        }
    ]
    
    # Update product
    result = await db.products.update_one(
        {'product_id': product_id},
        {
            '$set': {
                'application_images': application_images,
                'updated_at': datetime.now(timezone.utc)
            }
        }
    )
    
    print(f"✅ LAT1101 updated with {len(application_images)} application images")
    print(f"   Matched: {result.matched_count}, Modified: {result.modified_count}")

if __name__ == "__main__":
    asyncio.run(update_lat1101_images())
