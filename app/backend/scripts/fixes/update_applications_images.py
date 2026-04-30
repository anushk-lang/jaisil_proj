#!/usr/bin/env python3
"""
Update application hero images with stunning Dubai-style architectural lighting
Emphasis on LIGHT PLAY, SHADOWS, and dramatic effects - not luminaires
"""

import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

# Dubai-style award-winning architectural lighting images
# Focus on light play, shadows, dramatic effects
APPLICATION_IMAGES = {
    "office": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=1200&q=90",  # Modern office with dramatic window lighting
    "retail": "https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=1200&q=90",  # Luxury retail with perfect lighting
    "hospitality": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=1200&q=90",  # Hotel lobby with dramatic chandelier
    "healthcare": "https://images.unsplash.com/photo-1538108149393-fbbd81895907?w=1200&q=90",  # Modern healthcare with soft ambient lighting
    "education": "https://images.unsplash.com/photo-1523580494863-6f3031224c94?w=1200&q=90",  # Library with architectural lighting
    "residential": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=1200&q=90",  # Luxury residence with cove lighting
    "industrial": "https://images.unsplash.com/photo-1565015772551-6bd82d9d1e0e?w=1200&q=90",  # Industrial space with dramatic shadows
    "landscape": "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200&q=90",  # Architectural outdoor lighting at dusk
    "museum": "https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=1200&q=90",  # Museum gallery with perfect accent lighting
    "sports": "https://images.unsplash.com/photo-1579952363873-27f3bade9f55?w=1200&q=90",  # Stadium with dramatic floodlighting
}

async def update_applications():
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client['lumibright_cms']
    
    print("=== Updating Application Hero Images ===\n")
    
    # Get all applications
    applications = await db.applications.find({}).to_list(100)
    
    print(f"Found {len(applications)} applications\n")
    
    for app in applications:
        slug = app.get('slug')
        name = app.get('name', 'Unknown')
        current_image = app.get('hero_image', '')
        
        if slug in APPLICATION_IMAGES:
            new_image = APPLICATION_IMAGES[slug]
            
            # Update the application
            result = await db.applications.update_one(
                {"slug": slug},
                {"$set": {"hero_image": new_image}}
            )
            
            if result.modified_count > 0:
                print(f"✅ {name} ({slug})")
                print(f"   Old: {current_image[:60]}...")
                print(f"   New: {new_image}")
                print()
            else:
                print(f"⚠️  {name} ({slug}) - no change needed")
        else:
            print(f"⚠️  {name} ({slug}) - no image mapping defined")
    
    print("\n✅ Application images updated!")
    client.close()

if __name__ == "__main__":
    asyncio.run(update_applications())
