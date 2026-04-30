"""
Generate 10 category images for product navigation
"""
import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

async def generate_category_images():
    """Generate 10 product category images matching XAL style"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    
    print("🎨 Generating 10 product category images (XAL style)...\n")
    
    categories = [
        {"name": "ceiling-luminaires", "prompt": "Clean minimalist product photography of modern black circular ceiling recessed LED downlight on white background, professional studio lighting, architectural lighting fixture, simple composition, XAL design style"},
        {"name": "wallwasher", "prompt": "Professional product photo of sleek black linear LED wallwasher fixture on white background, architectural lighting, minimal design, clean studio shot, XAL quality"},
        {"name": "ceiling-spotlights", "prompt": "Modern black cylindrical LED ceiling spotlight product photography on white background, adjustable head, architectural fixture, professional studio lighting, XAL design"},
        {"name": "wall-luminaires", "prompt": "Minimalist black rectangular wall-mounted LED luminaire on white background, architectural lighting fixture, clean product photography, XAL style"},
        {"name": "track-spotlights", "prompt": "Professional photo of black LED track spotlight fixture on white background, adjustable magnetic track light, architectural design, studio lighting, XAL quality"},
        {"name": "profile-systems", "prompt": "Sleek black LED linear profile lighting fixture on white background, architectural system luminaire, Z-shaped or angular design, professional product photo, XAL style"},
        {"name": "free-standing", "prompt": "Modern black floor standing LED luminaire on white background, tall architectural lamp, minimalist design, professional studio photography, XAL quality"},
        {"name": "showcase-lighting", "prompt": "Precision LED showcase lighting fixture on white background, museum-quality display lighting, architectural design, professional product photo, XAL style"},
        {"name": "acoustic-lighting", "prompt": "Modern hexagonal or geometric acoustic lighting panel on white background, sound-absorbing LED fixture, architectural design, professional photo, XAL quality"},
        {"name": "outdoor-lighting", "prompt": "Professional product photo of robust outdoor LED wall light fixture on white background, IP65 rated, architectural design, weatherproof housing, XAL style"}
    ]
    
    generated = []
    
    for i, cat in enumerate(categories, 1):
        print(f"[{i}/10] Generating: {cat['name']}")
        print(f"   Prompt: {cat['prompt'][:70]}...")
        
        try:
            chat = LlmChat(
                api_key=api_key,
                session_id=f"category-{cat['name']}",
                system_message="You are a professional product photographer specializing in architectural lighting fixtures."
            )
            
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
                modalities=["image", "text"]
            )
            
            msg = UserMessage(text=cat['prompt'])
            text, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                image_data = images[0]['data']
                image_bytes = base64.b64decode(image_data)
                
                output_path = f"/app/frontend/public/category-{cat['name']}.png"
                with open(output_path, 'wb') as f:
                    f.write(image_bytes)
                
                size_mb = len(image_bytes) / (1024 * 1024)
                print(f"   ✅ Saved ({size_mb:.2f} MB)\n")
                generated.append(cat['name'])
            else:
                print(f"   ❌ Failed\n")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}\n")
    
    print(f"🎉 Generated {len(generated)}/10 category images")
    return generated

if __name__ == "__main__":
    asyncio.run(generate_category_images())
