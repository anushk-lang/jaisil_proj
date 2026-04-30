"""
Generate ultra-realistic hero image for homepage
"""
import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

async def generate_realistic_hero():
    """Generate photorealistic architectural LED hero image"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        print("❌ ERROR: No EMERGENT_LLM_KEY found")
        return
    
    print("🎨 Generating ultra-realistic hero image...")
    
    prompt = """Ultra-photorealistic architectural photography of modern commercial interior with dramatic LED linear lighting installation. 
    Professional office lobby or corporate space with floor-to-ceiling windows, polished concrete floors, and sleek LED light strips integrated into the ceiling architecture creating geometric light patterns. 
    Warm golden hour natural light mixing with cool LED accent lighting, creating depth and atmosphere. 
    Shot with professional camera, shallow depth of field, architectural digest quality, 8K resolution, hyper-detailed, photojournalism style, absolutely realistic, no AI artifacts, natural lighting gradients from warm to cool tones across the space."""
    
    try:
        chat = LlmChat(
            api_key=api_key,
            session_id="hero-realistic",
            system_message="You are a professional architectural photographer specializing in ultra-realistic commercial interiors with LED lighting."
        )
        
        chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
            modalities=["image", "text"]
        )
        
        msg = UserMessage(text=prompt)
        text, images = await chat.send_message_multimodal_response(msg)
        
        if images and len(images) > 0:
            image_data = images[0]['data']
            image_bytes = base64.b64decode(image_data)
            
            output_path = "/app/frontend/public/hero-realistic.png"
            with open(output_path, 'wb') as f:
                f.write(image_bytes)
            
            size_mb = len(image_bytes) / (1024 * 1024)
            print(f"✅ Saved: {output_path} ({size_mb:.2f} MB)")
            return output_path
        else:
            print("❌ Failed to generate image")
            return None
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    asyncio.run(generate_realistic_hero())
