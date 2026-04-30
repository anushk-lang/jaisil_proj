import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv('/app/backend/.env')

# Missing collections
COLLECTIONS = [
    {"slug": "lumi-deco", "name": "LUMI DECO", "prompt": "Decorative architectural lighting fixtures, premium brass pendant lights and chandeliers, luxury decorative lighting products, catalog photography on dark background"},
    {"slug": "lumi-arc", "name": "LUMI ARC", "prompt": "Architectural LED lighting fixtures, facade lighting and wall washers in premium brass finish, modern architectural products, professional catalog photography"},
    {"slug": "lumi-sys", "name": "LUMI SYS", "prompt": "Lighting control systems and smart automation, modern control panels and sensors, professional technical components display, product catalog style"},
    {"slug": "lumi-ville", "name": "LUMI VILLE", "prompt": "Urban street lighting and city fixtures, pole mounted lights and bollards in modern design, municipal lighting products, catalog photography"},
    {"slug": "lumi-brick", "name": "LUMI BRICK", "prompt": "Brick and masonry lighting fixtures, recessed wall lights and step lights, architectural detail lighting in brass finish, product catalog photography"},
    {"slug": "lumi-solar", "name": "LUMI SOLAR", "prompt": "Solar powered outdoor lighting fixtures, sustainable LED pathway and garden lights, modern solar lighting products, catalog photography"},
    {"slug": "lb-pro", "name": "LB PRO", "prompt": "Professional high-performance LED fixtures, premium commercial spotlights and downlights in brass finish, high-end lighting products, catalog photography"},
]

# Missing application
APPLICATIONS = [
    {"slug": "museum-gallery", "name": "Museum & Gallery", "prompt": "Art gallery or museum interior with professional accent lighting, artwork illumination with track lights and spotlights, sophisticated cultural space, architectural photography"},
]

async def generate_missing_images():
    """Generate missing collection and application images"""
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found")
        return
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    # Generate missing collections
    print("="*60)
    print("GENERATING MISSING COLLECTION IMAGES")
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
    
    # Generate missing application
    print("\n" + "="*60)
    print("GENERATING MISSING APPLICATION IMAGE")
    print("="*60 + "\n")
    
    app_dir = '/app/frontend/public/images/applications'
    os.makedirs(app_dir, exist_ok=True)
    
    for app in APPLICATIONS:
        try:
            print(f"Generating {app['name']}...")
            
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
    
    print("\n✓ ALL MISSING IMAGES GENERATED!")

if __name__ == "__main__":
    asyncio.run(generate_missing_images())
