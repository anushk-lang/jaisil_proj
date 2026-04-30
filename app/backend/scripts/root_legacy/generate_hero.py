import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv('/app/backend/.env')

async def generate_hero_image():
    """Generate premium architectural lighting hero image for Lumibright"""
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found")
        return
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    # Premium Lumibright hero image prompt
    prompt = """Professional 3D render of premium architectural lighting fixtures in warm brass and gold finishes, arranged on dark charcoal gray geometric platforms. Include track spotlights, linear LED systems, and modern pendant lights. Minimalist composition with dramatic shadows and warm accent lighting. Studio photography style, high-end catalog aesthetic, sophisticated and elegant. Dark background with subtle depth, premium materials, architectural precision."""
    
    print("Generating Lumibright hero image...")
    print(f"Prompt: {prompt[:100]}...\n")
    
    try:
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            output_path = '/app/frontend/public/hero-lumibright.jpg'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            print(f"✓ Hero image saved: {output_path}")
            return output_path
        else:
            print("✗ No image generated")
            return None
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return None

if __name__ == "__main__":
    asyncio.run(generate_hero_image())
