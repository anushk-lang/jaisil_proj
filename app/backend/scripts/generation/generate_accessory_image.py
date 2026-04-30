"""
Generate AI image for Accessories mounting type
Uses OpenAI GPT-Image-1 for consistent symbolic diagram
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

async def generate_accessory_image():
    """Generate accessories mounting type illustration"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    print("\nGenerating: Accessories mounting type image")
    
    # Accessories should show various LED accessories like connectors, power supplies, dimmer switches
    prompt = """Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: 
    LED lighting accessories arrangement showing power supply unit, connector cables, dimmer switch, and mounting brackets 
    neatly arranged in a flat-lay composition, warm golden accent lighting highlighting the technical components, 
    clean minimalist line drawing style on pure white background, top-down view, 
    COMPLETE accessory kit fully visible with visible connection points and terminals, 
    subtle warm glow from power indicator LED creating professional product photography feel, 
    ensure entire composition fits comfortably within frame with 20% margin on all sides, 
    architectural diagram quality, technical precision"""
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            print(f"  ✓ Generated")
            
            output_dir = '/app/frontend/public/images/mounting-types'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/mounting-accessory.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            print(f"  ✓ Saved: {output_path}")
            print("\n=== SUCCESS: Accessory image generated ===")
            return True
        else:
            print("  ✗ No image returned")
            return False
            
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(generate_accessory_image())
