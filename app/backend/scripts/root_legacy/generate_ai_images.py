"""
Generate clean product images for problematic Lumi-Ville families using GPT Image 1.
"""
import asyncio
import os
import sys
from dotenv import load_dotenv
load_dotenv("/app/backend/.env")

from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration
from pymongo import MongoClient

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lumibright_cms")
API_KEY = os.environ.get("EMERGENT_LLM_KEY")
IMG_DIR = "/app/frontend/public/product-images"

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

# Products that need AI-generated images with specific prompts
PRODUCTS = [
    {"family": "ALFIO", "code": "LVU9807", "prompt": "Professional product photo of a tall modern outdoor LED bollard light fixture, cylindrical aluminum body, E27 base, dark grey finish, garden landscape lighting, isolated on pure white background, studio lighting, architectural product catalog"},
    {"family": "AMBIT", "code": "LVU4026", "prompt": "Professional product photo of a modern rectangular outdoor wall-mounted LED light fixture, die-cast aluminum body, contemporary design, dark graphite finish, isolated on pure white background, studio lighting, architectural product catalog"},
    {"family": "ARCO", "code": "LVU4059", "prompt": "Professional product photo of a modern outdoor adjustable wall-mounted spotlight, curved arm design, GU10 lamp, dark aluminum body, architectural exterior wall light, isolated on pure white background, studio lighting, product catalog"},
    {"family": "BACKSPIN", "code": "LVU6106", "prompt": "Professional product photo of an outdoor LED ground spike spotlight, adjustable tilt head, cylindrical body with ground spike mount, MR16 lamp, dark bronze finish, landscape garden accent light, isolated on pure white background, studio lighting"},
    {"family": "BOND", "code": "LVU4094", "prompt": "Professional product photo of a modern outdoor wall-mounted LED step light, rectangular aluminum body, surface mounted wall light for pathways and stairs, dark grey finish, isolated on pure white background, studio lighting, product catalog"},
    {"family": "BRUCO", "code": "LVU9815", "prompt": "Professional product photo of a contemporary outdoor LED bollard light, tall slim cylindrical design, die-cast aluminum, GU10 base, dark graphite finish, garden pathway bollard, isolated on pure white background, studio lighting"},
    {"family": "ACCESSORIES", "code": "LVA1001", "prompt": "Professional product photo of outdoor lighting accessories kit, surface mount junction box and cable connectors for landscape lighting system, black anodized aluminum, isolated on pure white background, product catalog"},
    {"family": "LEDGE", "code": "LVL5000", "prompt": "Professional product photo of an in-ground recessed LED uplighter, circular stainless steel trim ring, flush mount ground light, IP67 rated, isolated on pure white background, studio lighting, architectural lighting product catalog"},
    {"family": "PILZ", "code": "LVL7015", "prompt": "Professional product photo of a modern mushroom-shaped outdoor LED bollard light, short mushroom cap design, aluminum body, dark grey finish, garden pathway bollard, isolated on pure white background, studio lighting"},
    {"family": "SPINGS", "code": "LVUTR017", "prompt": "Professional product photo of an outdoor LED spike spotlight, adjustable directional head on spike mount, compact design, dark aluminum finish, landscape accent lighting, isolated on pure white background, studio lighting"},
    {"family": "STEPPY", "code": "LVL9412", "prompt": "Professional product photo of a modern outdoor LED step bollard light, short rectangular column design with light window, G4 lamp, dark aluminum body, pathway step light, isolated on pure white background, studio lighting"},
    {"family": "URBAN", "code": "LVUTR019", "prompt": "Professional product photo of a modern outdoor LED track-mount spotlight, urban architectural lighting, adjustable head on rail mount, dark aluminum body, isolated on pure white background, studio lighting, product catalog"},
]

async def generate_images():
    image_gen = OpenAIImageGeneration(api_key=API_KEY)
    
    generated = 0
    failed = []
    
    for product in PRODUCTS:
        family = product["family"]
        code = product["code"]
        prompt = product["prompt"]
        
        print(f"Generating: {family} ({code})...")
        
        try:
            images = await image_gen.generate_images(
                prompt=prompt,
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images and len(images) > 0:
                filename = f"{code}_ai.png"
                filepath = os.path.join(IMG_DIR, filename)
                
                with open(filepath, "wb") as f:
                    f.write(images[0])
                
                img_path = f"/product-images/{filename}"
                
                # Update all products in this family
                result = db.products.update_many(
                    {"family": family, "base_code": {"$regex": "^LV", "$options": "i"}},
                    {"$set": {"primary_image": img_path, "hero_image": img_path}}
                )
                
                # Also update the images array - put AI image first
                for doc_item in db.products.find({"family": family, "base_code": {"$regex": "^LV"}}, {"_id": 1, "images": 1}):
                    existing = doc_item.get("images", [])
                    new_imgs = [img_path] + [i for i in existing if i != img_path]
                    db.products.update_one({"_id": doc_item["_id"]}, {"$set": {"images": new_imgs}})
                
                generated += 1
                print(f"  OK: {filename} | Updated {result.modified_count} products")
            else:
                failed.append(family)
                print(f"  FAIL: No image generated")
        except Exception as e:
            failed.append(family)
            print(f"  ERROR: {e}")
        
        # Brief pause between generations
        await asyncio.sleep(2)
    
    print(f"\nGenerated: {generated}/{len(PRODUCTS)}")
    if failed:
        print(f"Failed: {failed}")

asyncio.run(generate_images())
