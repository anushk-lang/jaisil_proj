import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv('/app/backend/.env')

# Application scenes with proper image prompts
APPLICATIONS = [
    {"slug": "office", "name": "Office", "prompt": "Modern office space with architectural LED lighting fixtures, clean professional interior, warm ambient lighting, contemporary workspace, high-end commercial photography style"},
    {"slug": "retail", "name": "Retail", "prompt": "Luxury retail store interior with track lighting and spotlights, premium commercial space, architectural lighting design, modern storefront, professional photography"},
    {"slug": "hospitality", "name": "Hospitality", "prompt": "Elegant hotel lobby or restaurant interior with sophisticated lighting fixtures, warm ambient atmosphere, premium hospitality design, architectural photography"},
    {"slug": "residential", "name": "Residential", "prompt": "Modern residential interior with premium lighting fixtures, contemporary home design, warm atmospheric lighting, architectural interior photography"},
    {"slug": "education", "name": "Education", "prompt": "Modern school or university interior with professional lighting, clean educational space, bright learning environment, architectural photography"},
    {"slug": "healthcare", "name": "Healthcare", "prompt": "Modern hospital or medical facility interior with clean clinical lighting, professional healthcare environment, bright sterile space, architectural photography"},
    {"slug": "industrial", "name": "Industrial", "prompt": "Industrial warehouse or factory with professional LED lighting, high bay fixtures, modern industrial architecture, commercial photography"},
    {"slug": "outdoor", "name": "Outdoor", "prompt": "Modern outdoor architectural lighting, landscape lighting on pathway and building facade, evening scene, professional architectural photography"},
]

# Collection visuals with product-focused prompts
COLLECTIONS = [
    {"slug": "lumi-indoor", "name": "LUMI INDOOR", "prompt": "Premium indoor LED lighting fixtures display, modern recessed downlights and track lights, warm brass finishes on dark background, product photography catalog style"},
    {"slug": "lumi-outdoor", "name": "LUMI OUTDOOR", "prompt": "Outdoor architectural lighting fixtures, wall washers and path lights in premium brass finish, modern exterior lighting products, catalog photography"},
    {"slug": "lumi-pro", "name": "LUMI PRO", "prompt": "Professional commercial lighting fixtures, high-end track spotlights and linear systems, premium brass and black finishes, product catalog photography"},
    {"slug": "lumi-retro", "name": "LUMI RETRO", "prompt": "LED retrofit conversion kits and modules, professional lighting upgrade components, modern efficient technology, product catalog style"},
    {"slug": "lumi-flex", "name": "LUMI FLEX", "prompt": "Flexible LED strip lights and tape lighting, continuous linear lighting systems, modern architectural cove lighting, product photography"},
    {"slug": "lumi-tronix", "name": "LUMI TRONIX", "prompt": "LED drivers and control systems, professional lighting electronics and dimmers, technical components display, product catalog photography"},
]

async def generate_images():
    """Generate application and collection images"""
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found")
        return
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    # Generate Application Images
    print("="*60)
    print("GENERATING APPLICATION IMAGES")
    print("="*60 + "\n")
    
    app_dir = '/app/frontend/public/images/applications'
    os.makedirs(app_dir, exist_ok=True)
    
    for i, app in enumerate(APPLICATIONS, 1):
        try:
            print(f"[{i}/{len(APPLICATIONS)}] {app['name']}...")
            
            images = await image_gen.generate_images(
                prompt=app['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images and len(images) > 0:
                filename = f"{app['slug']}.jpg"
                filepath = os.path.join(app_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(images[0])
                
                print(f"  ✓ Saved: {filename}\n")
                
        except Exception as e:
            print(f"  ✗ Error: {str(e)}\n")
    
    # Generate Collection Images
    print("\n" + "="*60)
    print("GENERATING COLLECTION IMAGES")
    print("="*60 + "\n")
    
    col_dir = '/app/frontend/public/images/collections'
    os.makedirs(col_dir, exist_ok=True)
    
    for i, col in enumerate(COLLECTIONS, 1):
        try:
            print(f"[{i}/{len(COLLECTIONS)}] {col['name']}...")
            
            images = await image_gen.generate_images(
                prompt=col['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images and len(images) > 0:
                filename = f"{col['slug']}.jpg"
                filepath = os.path.join(col_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(images[0])
                
                print(f"  ✓ Saved: {filename}\n")
                
        except Exception as e:
            print(f"  ✗ Error: {str(e)}\n")
    
    print("\n✓ ALL IMAGES GENERATED!")

if __name__ == "__main__":
    asyncio.run(generate_images())
