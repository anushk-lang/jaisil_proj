"""
Generate 5 AI hero banners for Products page using OpenAI Image Generation
"""
import sys
import os
import asyncio
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(''))

from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

# Load environment variables
load_dotenv()

async def generate_product_hero_banners():
    """Generate 5 professional hero banners for LUMIBRIGHT products page"""
    
    # Prompts for 5 different architectural LED lighting scenes
    prompts = [
        "Modern minimalist living room with sleek LED linear profiles illuminating white walls, warm ambient lighting, architectural photography, professional commercial space, clean geometric lines, high-end interior design, cinematic lighting",
        
        "Contemporary office workspace with sophisticated LED track lighting, glass partitions, minimalist desk setups, cool-toned professional lighting, architectural photography, commercial LED installation, modern corporate interior",
        
        "Luxury hotel lobby with dramatic LED accent lighting, marble floors, high ceilings, warm welcoming ambiance, architectural LED strips integrated into ceiling design, premium hospitality lighting, professional photography",
        
        "Modern residential staircase with integrated LED strip lighting, floating steps, architectural LED profiles, warm ambient glow, minimalist contemporary home, clean lines, professional interior photography",
        
        "High-end retail showroom with precision LED spotlights, product displays, architectural track lighting system, professional commercial space, modern minimalist design, dramatic accent lighting"
    ]
    
    print("🎨 Generating 5 hero banners for Products page...")
    
    try:
        # Use Emergent LLM key for OpenAI
        api_key = os.environ.get('EMERGENT_LLM_KEY') or os.environ.get('OPENAI_API_KEY')
        
        if not api_key:
            print("❌ ERROR: No API key found. Please set EMERGENT_LLM_KEY or OPENAI_API_KEY in .env")
            return None
        
        # Create image generator instance
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        generated_paths = []
        
        for i, prompt in enumerate(prompts, 1):
            print(f"\n📝 Generating banner {i}/5...")
            print(f"   Prompt: {prompt[:80]}...")
            
            # Generate image
            images = await image_gen.generate_images(
                prompt=prompt,
                model="gpt-image-1",  # Latest OpenAI image model
                number_of_images=1
            )
            
            if images and len(images) > 0:
                # Save to frontend public directory
                output_path = f'/app/frontend/public/hero-banner-{i}.png'
                with open(output_path, 'wb') as f:
                    f.write(images[0])
                
                print(f"   ✅ Banner {i} saved: {output_path}")
                print(f"   📦 Size: {len(images[0]) / (1024*1024):.2f} MB")
                generated_paths.append(output_path)
            else:
                print(f"   ❌ Banner {i} generation failed - no image returned")
        
        return generated_paths
            
    except Exception as e:
        print(f"❌ ERROR during banner generation: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


async def main():
    result = await generate_product_hero_banners()
    if result and len(result) == 5:
        print(f"\n🎉 SUCCESS! Generated all 5 hero banners:")
        for path in result:
            print(f"   • {path}")
        print("\n💡 Update ProductsXAL.js to use these banners in carousel")
    else:
        print("\n❌ Banner generation incomplete. Check errors above.")

if __name__ == "__main__":
    asyncio.run(main())
