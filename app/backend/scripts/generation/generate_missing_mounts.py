"""
Generate all missing mounting type images with correct logical concepts
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

# Define ALL mounting type images with correct logical concepts
MOUNTING_IMAGES = {
    'floor-surface': {
        'prompt': 'Technical illustration: Compact LED uplight fixture sitting ON floor surface (not recessed), small cylindrical fixture with base plate mounted above ground, dramatic warm white light beam shooting UPWARD, minimalist line drawing on white background, side view showing fixture on top of floor with visible mounting base, warm golden glow creating upward column of light, architectural diagram quality, surface-mounted not recessed'
    },
    'floor-mounted': {
        'prompt': 'Technical illustration: LED spotlight or uplight fixture mounted ON floor with base plate, fixture sitting on floor surface with adjustable head angled upward, warm white light beam shooting up, minimalist line drawing on white background, side view showing complete fixture on floor with mounting base, warm golden glow creating directional uplight, architectural diagram quality'
    }
}

async def generate_missing_images():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    output_dir = '/app/frontend/public/images/mounting-types'
    os.makedirs(output_dir, exist_ok=True)
    
    for slug, spec in MOUNTING_IMAGES.items():
        print(f"\nGenerating: {slug}...")
        
        try:
            images = await image_gen.generate_images(
                prompt=spec['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images:
                output_path = f'{output_dir}/mounting-{slug}.png'
                with open(output_path, 'wb') as f:
                    f.write(images[0])
                print(f"✓ Saved: {output_path}")
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print("\n✓ All missing images generated!")

asyncio.run(generate_missing_images())
