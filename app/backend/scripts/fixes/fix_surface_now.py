"""
Fix Surface Mounted - uplight on ground surface (not in ground)
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

async def fix_surface_mounted():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    
    # Surface mounted = fixture ON ground surface shooting light UP
    prompt = 'Technical illustration: Compact LED uplight fixture surface-mounted ON TOP of ground floor, small cylindrical or square fixture sitting on floor surface shooting dramatic warm white light beam UPWARD, minimalist line drawing on white background, side view showing fixture sitting above ground with visible base plate, warm golden glow shooting upward creating column of light, architectural diagram quality, fixture mounted on surface not recessed into floor, prominent upward light beam'
    
    print("Generating Surface Mounted (ground-based uplight)...")
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    images = await image_gen.generate_images(
        prompt=prompt,
        model="gpt-image-1",
        number_of_images=1
    )
    
    if images:
        output_path = '/app/frontend/public/images/mounting-types/mounting-surface-mounted.png'
        with open(output_path, 'wb') as f:
            f.write(images[0])
        print(f"✓ SAVED: {output_path}")

asyncio.run(fix_surface_mounted())
