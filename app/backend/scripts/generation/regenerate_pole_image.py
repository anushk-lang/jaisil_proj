"""
Regenerate only the Pole Mounted image
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

async def regenerate_pole_image():
    """Generate pole mounted image with better framing"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    spec = {
        'name': 'Pole Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space: Modern LED street/area light fixture mounted on top of cylindrical pole, prominent fixture head with dramatic downward warm white light beam glowing and creating wide light distribution, clean minimalist line drawing style on pure white background, side view showing COMPLETE pole from ground base plate to fixture top, fixture is large and clearly detailed with housing and lens visible, visible mounting arm connecting fixture to pole, warm golden dramatic glow emanating downward creating cone of illumination, ensure full pole height and complete luminaire fixture fits within frame with 25% breathing space on all sides, architectural diagram quality, focus on making the light fixture prominent and detailed'
    }
    
    print(f"\nRegenerating: {spec['name']}")
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        images = await image_gen.generate_images(
            prompt=spec['prompt'],
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            print(f"  ✓ Generated")
            
            output_dir = '/app/frontend/public/images/mounting-types'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/mounting-pole-mounted.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            print(f"  ✓ Saved: {output_path}")
            return True
        else:
            print(f"  ✗ No image generated")
            return False
            
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(regenerate_pole_image())
    if result:
        print("\n✓ Pole Mounted image regenerated successfully!")
    else:
        print("\n✗ Failed to regenerate image")
