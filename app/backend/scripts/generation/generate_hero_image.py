"""
Generate a cinematic hero image for homepage using OpenAI DALL-E
"""
import os
import asyncio
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

async def generate_hero_image():
    """Generate hero image for homepage"""
    
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        print("❌ ERROR: No OPENAI_API_KEY found")
        return None
    
    print("🎨 Generating cinematic hero image for homepage...")
    
    prompt = """Cinematic ultra-wide panoramic shot of a modern architectural interior with dramatic LED lighting installation. 
    Sleek minimalist space with linear LED profiles creating geometric light patterns on white walls. 
    Soft ambient lighting transitioning from warm golden tones to cool blues. 
    Professional architectural photography, high-end commercial space, clean lines, depth of field. 
    Photorealistic, 8K quality, film grain, moody atmosphere."""
    
    print(f"📝 Prompt: {prompt[:100]}...")
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="dall-e-3",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            output_path = '/app/frontend/public/hero-background.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            print(f"✅ Hero image saved: {output_path}")
            print(f"📦 Size: {len(images[0]) / (1024*1024):.2f} MB")
            return output_path
        else:
            print("❌ No image generated")
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = asyncio.run(generate_hero_image())
    if result:
        print(f"\n🎉 SUCCESS! Hero image ready at: {result}")
    else:
        print("\n❌ Generation failed")
