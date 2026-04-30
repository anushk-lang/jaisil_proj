"""
Fix 3 mounting type images with correct logic
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

IMAGES_TO_FIX = {
    'bracket-mounted': {
        'prompt': 'Technical illustration: LED spotlight fixture mounted on adjustable bracket arm on FLOOR, floor-mounted uplight with bracket allowing angle adjustment, prominent light fixture head with warm white beam shooting upward, minimalist line drawing on white background, side view showing fixture on floor surface with bracket mechanism, warm golden glow from fixture, floor base visible, architectural diagram quality, fixture is main focus'
    },
    'surface-mounted': {
        'prompt': 'Technical illustration: LED downlight fixture surface-mounted on CEILING above floor, circular or square fixture mounted flush to ceiling surface, prominent light fixture with warm white beam shooting downward toward floor, minimalist line drawing on white background, side view showing ceiling and floor for context, fixture mounted on ceiling above, warm golden glow from fixture creating downward cone, architectural diagram quality, fixture is main focus'
    },
    'pole-mounted': {
        'prompt': 'Technical illustration: SMALL compact LED light fixture mounted on top of pole, show only UPPER HALF of pole (crop bottom half), small sleek fixture head with warm white downward beam, minimalist line drawing on white background, side view showing top section of pole with compact light fixture, visible mounting bracket, warm golden glow from small fixture, architectural diagram quality, emphasize compact fixture size and show only top portion of pole'
    }
}

async def regenerate_images():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    for slug, spec in IMAGES_TO_FIX.items():
        print(f"\nGenerating: {slug}...")
        
        try:
            images = await image_gen.generate_images(
                prompt=spec['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images:
                output_path = f'/app/frontend/public/images/mounting-types/mounting-{slug}.png'
                with open(output_path, 'wb') as f:
                    f.write(images[0])
                print(f"✓ Saved: {output_path}")
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print("\n✓ All 3 images regenerated!")

asyncio.run(regenerate_images())
