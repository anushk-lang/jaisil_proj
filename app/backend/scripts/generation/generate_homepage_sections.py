"""
Generate professional XAL-level images for homepage sections using Gemini AI
"""
import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

async def generate_section_images():
    """Generate images for: Featured Projects, Innovation, Applications, Design Philosophy"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        print("❌ ERROR: No EMERGENT_LLM_KEY found")
        return
    
    print("🎨 Generating XAL-level professional images for homepage sections...\n")
    
    # Define image prompts for each section
    image_specs = [
        # Featured Projects (3 images)
        {
            "name": "project-luxury-hotel",
            "prompt": "Ultra-high-end luxury hotel lobby interior with sophisticated architectural LED lighting installation. Linear LED profiles integrated into ceiling design, warm ambient glow, marble floors, high ceilings, dramatic accent lighting on architectural features. Professional architectural photography, photorealistic, 8K quality, XAL lighting style, commercial grade installation."
        },
        {
            "name": "project-modern-office",
            "prompt": "Contemporary corporate office space with precision LED track lighting system. Glass partitions, minimalist desk setups, clean lines, cool-toned professional lighting, suspended linear LED fixtures, modern workspace design. Professional architectural photography, photorealistic, commercial lighting installation, XAL quality."
        },
        {
            "name": "project-retail-showroom",
            "prompt": "High-end retail showroom with premium LED spotlights and track lighting. Product displays illuminated with precision LED fixtures, architectural lighting design, modern minimalist interior, dramatic product highlighting. Professional commercial photography, XAL lighting installation quality, photorealistic 8K."
        },
        
        # Innovation/New Products (2 images)
        {
            "name": "innovation-led-profile",
            "prompt": "Close-up product photography of premium linear LED profile lighting fixture. Sleek aluminum housing, minimalist design, clean geometric lines, professional product shot on white background, studio lighting, XAL product design quality, ultra-detailed, 8K resolution, architectural lighting product."
        },
        {
            "name": "innovation-collection",
            "prompt": "Modern LED lighting collection showcase. Multiple architectural lighting fixtures arranged artistically, linear profiles and spotlights, premium materials, aluminum and glass, professional product photography, clean white background, XAL design language, high-end lighting products, studio shot."
        },
        
        # Applications by Room Type (4 images)
        {
            "name": "application-office",
            "prompt": "Modern office space with architectural LED lighting. Suspended linear LED fixtures, desk task lighting, ambient ceiling lights, professional workspace, clean and bright atmosphere, contemporary office design. Architectural photography, commercial LED installation, XAL lighting quality."
        },
        {
            "name": "application-retail",
            "prompt": "Upscale retail store interior with precision LED track lighting and spotlights. Product displays professionally lit, accent lighting, architectural lighting design, modern retail environment. Commercial architectural photography, high-end LED lighting installation, XAL quality."
        },
        {
            "name": "application-hospitality",
            "prompt": "Luxury restaurant or hotel dining area with warm ambient LED lighting. Architectural pendant lights, linear LED profiles creating atmosphere, warm welcoming ambiance, high-end hospitality design. Professional interior photography, commercial LED lighting, XAL installation quality."
        },
        {
            "name": "application-residential",
            "prompt": "High-end residential interior with integrated LED lighting. Modern home with linear LED profiles, recessed lighting, architectural illumination, warm ambient glow, luxury residential design. Professional architectural photography, premium LED installation, XAL quality lighting."
        },
        
        # Design Philosophy/About (2 images)
        {
            "name": "philosophy-precision",
            "prompt": "Abstract close-up of precision LED lighting manufacturing. Technical engineering details, aluminum components, lens optics, clean minimal aesthetic, professional industrial photography, emphasizing craftsmanship and precision engineering, XAL manufacturing quality, ultra-detailed macro shot."
        },
        {
            "name": "philosophy-design",
            "prompt": "Architectural design studio scene with lighting fixture prototypes and technical drawings. Modern minimalist workspace, LED lighting products in development, design sketches, clean professional environment. Professional photography emphasizing innovation and design process, XAL brand aesthetic."
        }
    ]
    
    generated_images = []
    
    for i, spec in enumerate(image_specs, 1):
        print(f"📝 [{i}/{len(image_specs)}] Generating: {spec['name']}")
        print(f"   Prompt: {spec['prompt'][:80]}...")
        
        try:
            # Create new chat instance for each image
            chat = LlmChat(
                api_key=api_key,
                session_id=f"image-gen-{spec['name']}",
                system_message="You are an expert architectural photographer specializing in commercial LED lighting installations."
            )
            
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
                modalities=["image", "text"]
            )
            
            msg = UserMessage(text=spec['prompt'])
            
            text, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                # Save image
                image_data = images[0]['data']
                image_bytes = base64.b64decode(image_data)
                
                output_path = f"/app/frontend/public/{spec['name']}.png"
                with open(output_path, 'wb') as f:
                    f.write(image_bytes)
                
                size_mb = len(image_bytes) / (1024 * 1024)
                print(f"   ✅ Saved: {output_path} ({size_mb:.2f} MB)\n")
                generated_images.append(spec['name'])
            else:
                print(f"   ❌ Failed: No image generated\n")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}\n")
    
    print(f"\n🎉 Generation complete! Generated {len(generated_images)}/{len(image_specs)} images")
    for name in generated_images:
        print(f"   ✅ {name}.png")

if __name__ == "__main__":
    asyncio.run(generate_section_images())
