"""
Generate 12 professional project images for Projects page
"""
import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

async def generate_project_images():
    """Generate 12 photorealistic project images"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    
    print("🎨 Generating 12 professional project images...\n")
    
    projects = [
        {"name": "luxury-hotel-lobby", "prompt": "Ultra-photorealistic luxury hotel lobby interior with sophisticated LED lighting. Marble floors, high ceilings, chandelier with integrated LED, warm ambient glow, 5-star hospitality design, architectural photography, 8K quality"},
        {"name": "modern-office-space", "prompt": "Photorealistic modern corporate office with linear LED suspended fixtures. Open plan workspace, glass partitions, natural light mixing with LED, contemporary design, professional photography"},
        {"name": "high-end-retail", "prompt": "Ultra-realistic luxury retail store interior with precision LED track lighting. Product displays, spotlights, modern minimalist design, high-end boutique, architectural photography"},
        {"name": "restaurant-dining", "prompt": "Photorealistic upscale restaurant interior with warm LED pendant lighting. Dining area, ambient atmosphere, contemporary design, hospitality lighting, professional photography"},
        {"name": "residential-living", "prompt": "Ultra-realistic modern residential living room with integrated LED lighting. Recessed lighting, linear profiles, luxury home interior, warm ambiance, architectural photography"},
        {"name": "corporate-reception", "prompt": "Photorealistic corporate headquarters reception area with dramatic LED feature lighting. Modern lobby, architectural lighting installation, professional photography, 8K quality"},
        {"name": "boutique-hotel-room", "prompt": "Ultra-realistic boutique hotel room interior with ambient LED lighting. Bedside lighting, accent lights, luxury hospitality design, warm atmosphere, professional photography"},
        {"name": "retail-facade", "prompt": "Photorealistic retail storefront exterior at night with LED facade lighting. Modern architectural lighting, urban setting, dramatic illumination, professional photography"},
        {"name": "workspace-collaboration", "prompt": "Ultra-realistic modern office collaboration space with LED lighting. Meeting area, suspended fixtures, contemporary workspace, natural and artificial light mix, architectural photography"},
        {"name": "hospitality-bar", "prompt": "Photorealistic upscale bar interior with creative LED lighting design. Back-lit bar shelves, accent lighting, modern hospitality space, atmospheric lighting, professional photography"},
        {"name": "residential-kitchen", "prompt": "Ultra-realistic modern kitchen with under-cabinet LED lighting and pendant fixtures. High-end residential design, task lighting, warm ambiance, architectural photography"},
        {"name": "office-corridor", "prompt": "Photorealistic modern office corridor with linear LED ceiling lights. Clean architectural lines, professional workspace, contemporary design, architectural photography"}
    ]
    
    generated = []
    
    for i, project in enumerate(projects, 1):
        print(f"[{i}/12] Generating: {project['name']}")
        print(f"   Prompt: {project['prompt'][:70]}...")
        
        try:
            chat = LlmChat(
                api_key=api_key,
                session_id=f"project-{project['name']}",
                system_message="You are a professional architectural photographer."
            )
            
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
                modalities=["image", "text"]
            )
            
            msg = UserMessage(text=project['prompt'])
            text, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                image_data = images[0]['data']
                image_bytes = base64.b64decode(image_data)
                
                output_path = f"/app/frontend/public/{project['name']}.png"
                with open(output_path, 'wb') as f:
                    f.write(image_bytes)
                
                size_mb = len(image_bytes) / (1024 * 1024)
                print(f"   ✅ Saved ({size_mb:.2f} MB)\n")
                generated.append(project['name'])
            else:
                print(f"   ❌ Failed\n")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}\n")
    
    print(f"🎉 Generated {len(generated)}/12 project images")
    return generated

if __name__ == "__main__":
    asyncio.run(generate_project_images())
