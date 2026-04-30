import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv('/app/backend/.env')

# Mounting types with detailed prompts for symbolic icon generation
MOUNTING_TYPES = [
    {
        "slug": "track-spot",
        "name": "Track Spot",
        "prompt": "Minimalist symbolic icon of a track lighting spotlight fixture, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple geometry"
    },
    {
        "slug": "recessed-downlight",
        "name": "Recessed Downlight",
        "prompt": "Minimalist symbolic icon of a recessed ceiling downlight, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple circular geometry with light beam"
    },
    {
        "slug": "surface-mounted",
        "name": "Surface Mounted",
        "prompt": "Minimalist symbolic icon of a surface mounted ceiling light fixture, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple geometric form"
    },
    {
        "slug": "suspended-pendant",
        "name": "Suspended Pendant",
        "prompt": "Minimalist symbolic icon of a hanging pendant light fixture, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple suspended form"
    },
    {
        "slug": "linear-system",
        "name": "Linear System",
        "prompt": "Minimalist symbolic icon of a linear lighting system, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple elongated rectangular form"
    },
    {
        "slug": "magnetic-track",
        "name": "Magnetic Track",
        "prompt": "Minimalist symbolic icon of a magnetic track lighting system, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, modular track with magnetic connection"
    },
    {
        "slug": "panel-light",
        "name": "Panel Light",
        "prompt": "Minimalist symbolic icon of an LED panel light, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple square panel geometry"
    },
    {
        "slug": "wall-washer",
        "name": "Wall Washer",
        "prompt": "Minimalist symbolic icon of a wall washer light fixture, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, angled light beam on wall surface"
    },
    {
        "slug": "ground-inground",
        "name": "Ground/In-Ground",
        "prompt": "Minimalist symbolic icon of an in-ground uplight fixture, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, upward light beam from ground"
    },
    {
        "slug": "pole-mounted",
        "name": "Pole Mounted",
        "prompt": "Minimalist symbolic icon of a pole mounted street light, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, simple pole with luminaire"
    },
    {
        "slug": "strip-tape",
        "name": "Strip/Tape Light",
        "prompt": "Minimalist symbolic icon of an LED strip tape light, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, flexible linear strip form"
    },
    {
        "slug": "retrofit",
        "name": "Retrofit/Conversion",
        "prompt": "Minimalist symbolic icon of an LED retrofit conversion kit, clean line art style, architectural drawing aesthetic, white icon on transparent background, professional technical illustration, modular replacement component"
    }
]

async def generate_all_icons():
    """Generate all mounting type icons using AI"""
    
    # Initialize image generator with user's OpenAI API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found in environment")
        return
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    # Create output directory
    output_dir = '/app/frontend/public/icons/mounting-types'
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating {len(MOUNTING_TYPES)} symbolic icons...")
    print(f"Output directory: {output_dir}\n")
    
    results = []
    
    for i, mounting_type in enumerate(MOUNTING_TYPES, 1):
        try:
            print(f"[{i}/{len(MOUNTING_TYPES)}] Generating: {mounting_type['name']}...")
            print(f"  Prompt: {mounting_type['prompt'][:80]}...")
            
            # Generate image
            images = await image_gen.generate_images(
                prompt=mounting_type['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images and len(images) > 0:
                # Save as PNG
                filename = f"{mounting_type['slug']}.png"
                filepath = os.path.join(output_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(images[0])
                
                print(f"  ✓ Saved: {filename}\n")
                
                results.append({
                    'slug': mounting_type['slug'],
                    'name': mounting_type['name'],
                    'path': f"/icons/mounting-types/{filename}",
                    'status': 'success'
                })
            else:
                print(f"  ✗ No image generated\n")
                results.append({
                    'slug': mounting_type['slug'],
                    'name': mounting_type['name'],
                    'status': 'failed'
                })
                
        except Exception as e:
            print(f"  ✗ Error: {str(e)}\n")
            results.append({
                'slug': mounting_type['slug'],
                'name': mounting_type['name'],
                'status': 'error',
                'error': str(e)
            })
    
    # Print summary
    print("\n" + "="*60)
    print("GENERATION COMPLETE")
    print("="*60)
    
    successful = [r for r in results if r['status'] == 'success']
    failed = [r for r in results if r['status'] != 'success']
    
    print(f"✓ Successful: {len(successful)}/{len(MOUNTING_TYPES)}")
    if failed:
        print(f"✗ Failed: {len(failed)}")
        for f in failed:
            print(f"  - {f['name']}: {f.get('error', 'Unknown error')}")
    
    print("\nIcon paths for frontend:")
    for r in successful:
        print(f"  '{r['slug']}': '{r['path']}'")

if __name__ == "__main__":
    asyncio.run(generate_all_icons())
