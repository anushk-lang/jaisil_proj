#!/usr/bin/env python3
"""
Premium Dubai-style architectural lighting images
Focus: LIGHT PLAY, SHADOWS, DRAMATIC EFFECTS - not the fixtures themselves
Award-winning architectural photography style
"""

import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import sys

# Load environment from /app/backend/.env
with open('/app/backend/.env', 'r') as f:
    for line in f:
        if '=' in line and not line.startswith('#'):
            key, value = line.strip().split('=', 1)
            os.environ[key] = value

# Premium architectural lighting images - Dubai award-winning style
# Emphasis on LIGHT EFFECTS, SHADOWS, ATMOSPHERE
PREMIUM_APPLICATION_IMAGES = {
    #"office": "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=1200&q=92",  # Modern office with layered lighting - dramatic shadows
    "office": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200&q=92",  # Dubai office towers at dusk - light patterns on glass
    "retail": "https://images.unsplash.com/photo-1555529669-e69e7aa0ba9a?w=1200&q=92",  # Luxury mall with dramatic ceiling lighting and reflections
    "hospitality": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=1200&q=92",  # Luxury hotel lobby with golden hour light streaming through
    "residential": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=1200&q=92",  # Modern home interior with cove lighting and shadows
    "education": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=1200&q=92",  # Modern library with dramatic natural + artificial light mix
    "healthcare": "https://images.unsplash.com/photo-1632833239869-a37e3a5806d2?w=1200&q=92",  # Modern hospital corridor with soft ambient glow
    "industrial": "https://images.unsplash.com/photo-1504917595217-d4dc5ebe6122?w=1200&q=92",  # Industrial space with dramatic high-bay lighting creating patterns
    "outdoor": "https://images.unsplash.com/photo-1514539079130-25950c84af65?w=1200&q=92",  # Building facade at night with architectural uplighting
    "museum-gallery": "https://images.unsplash.com/photo-1565532907148-b1c0d076cf4c?w=1200&q=92",  # Art gallery with perfect spotlight creating dramatic shadows
}

async def update_images():
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client['lumibright_cms']
    
    print("=== Updating to Premium Dubai-Style Lighting Images ===\n")
    
    for slug, image_url in PREMIUM_APPLICATION_IMAGES.items():
        result = await db.applications.update_one(
            {"slug": slug},
            {"$set": {"hero_image": image_url}}
        )
        
        if result.matched_count > 0:
            app_name = await db.applications.find_one({"slug": slug}, {"name": 1})
            print(f"✅ {app_name['name']} ({slug})")
            print(f"   {image_url}")
        else:
            print(f"⚠️  {slug} - not found in database")
        print()
    
    print("✅ All application images updated to premium Dubai style!")
    client.close()

asyncio.run(update_images())
