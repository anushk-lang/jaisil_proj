import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv('/app/backend/.env')

# Application types with icon prompts
APPLICATIONS = [
    {"slug": "office", "name": "Office", "prompt": "Minimalist symbolic icon of an office building, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "retail", "name": "Retail", "prompt": "Minimalist symbolic icon of a retail store storefront, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "hospitality", "name": "Hospitality", "prompt": "Minimalist symbolic icon of a hotel or restaurant, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "residential", "name": "Residential", "prompt": "Minimalist symbolic icon of a modern house, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "education", "name": "Education", "prompt": "Minimalist symbolic icon of a school or university building, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "healthcare", "name": "Healthcare", "prompt": "Minimalist symbolic icon of a hospital or medical facility, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "industrial", "name": "Industrial", "prompt": "Minimalist symbolic icon of an industrial factory or warehouse, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
    {"slug": "outdoor", "name": "Outdoor", "prompt": "Minimalist symbolic icon of outdoor landscape with pathway, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration"},
]

async def generate_application_icons():
    """Generate application type icons"""
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found")
        return
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    output_dir = '/app/frontend/public/icons/applications'
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating {len(APPLICATIONS)} application icons...\n")
    
    for i, app in enumerate(APPLICATIONS, 1):
        try:
            print(f"[{i}/{len(APPLICATIONS)}] Generating: {app['name']}...")
            
            images = await image_gen.generate_images(
                prompt=app['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images and len(images) > 0:
                filename = f"{app['slug']}.png"
                filepath = os.path.join(output_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(images[0])
                
                print(f"  ✓ Saved: {filename}\n")
            else:
                print(f"  ✗ No image generated\n")
                
        except Exception as e:
            print(f"  ✗ Error: {str(e)}\n")
    
    print("✓ Application icons complete!")

if __name__ == "__main__":
    asyncio.run(generate_application_icons())
