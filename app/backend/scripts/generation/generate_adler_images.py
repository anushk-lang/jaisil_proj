#!/usr/bin/env python3
"""
Generate ultra-realistic application images for ADLER flood lights
Uses Gemini Nano Banana via emergentintegrations for AI image generation
"""

import asyncio
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import base64
import uuid
from pathlib import Path

load_dotenv()

# Image generation specs for each ADLER product
ADLER_IMAGE_SPECS = {
    "LA9403": {
        "power": "500W",
        "context": "massive high-power architectural flood light",
        "scenes": [
            {
                "title": "Sports Stadium Illumination",
                "prompt": "Ultra-realistic photograph of a massive 500W architectural flood light illuminating a modern sports stadium at night. The powerful ADLER LA9403 fixture is mounted on a tall pole, creating dramatic wide-angle coverage across the field. Show the intense, uniform light distribution with warm 3000K glow. Professional sports lighting installation, premium die-cast aluminum fixture visible in foreground, perfect beam control, photorealistic rendering, architectural photography, shot with Phase One XF camera"
            },
            {
                "title": "Building Facade Flood Lighting",
                "prompt": "Professional architectural photograph of a large commercial building facade illuminated by powerful ADLER LA9403 500W flood lights. Multiple fixtures mounted at ground level creating dramatic upward wash of light. Cool 6000K color temperature highlighting the building's modern architecture. Night photography, premium lighting installation, die-cast aluminum fixtures, perfect light distribution, architectural excellence, shot with Hasselblad H6D camera"
            },
            {
                "title": "Industrial Facility Perimeter Lighting",
                "prompt": "Ultra-realistic night photograph of an industrial facility with ADLER LA9403 500W flood lights providing high-output perimeter security lighting. Fixtures mounted on tall masts creating overlapping coverage zones. Bright, uniform illumination across large open area. Professional industrial lighting, powerful architectural fixtures, wide 90-degree beam angles, photorealistic detail, shot with Canon EOS R5 in low light"
            }
        ]
    },
    "LA9410": {
        "power": "300W",
        "context": "medium-power architectural flood light",
        "scenes": [
            {
                "title": "Parking Structure Illumination",
                "prompt": "Professional photograph of a modern parking structure illuminated by ADLER LA9410 300W architectural flood lights. Fixtures mounted on columns providing uniform coverage with 90-degree beam spread. Cool 6000K light creating safe, well-lit environment. Commercial lighting installation, IP66-rated fixtures, clean architectural design, photorealistic rendering, shot with Sony A7R IV"
            },
            {
                "title": "Loading Dock Area Lighting",
                "prompt": "Ultra-realistic photograph of a commercial loading dock area at night, illuminated by ADLER LA9410 300W flood lights. Multiple fixtures providing bright, uniform work lighting with excellent color rendering (CRI 80+). Professional industrial installation, die-cast aluminum fixtures visible, practical outdoor lighting, photorealistic detail, shot with Nikon Z9"
            }
        ]
    },
    "LA9417": {
        "power": "50W",
        "context": "compact modular flood light for accent lighting",
        "scenes": [
            {
                "title": "Boutique Hotel Entrance Accent",
                "prompt": "Elegant architectural photograph of a luxury boutique hotel entrance at night, with compact ADLER LA9417 50W flood lights creating dramatic narrow-beam accent lighting. Small modular fixtures (270mm) discreetly mounted on facade, highlighting architectural details with 15-degree spot beams. Warm 3000K light, premium hospitality lighting, sophisticated installation, shot with Leica SL2"
            },
            {
                "title": "Retail Facade Feature Lighting",
                "prompt": "Professional night photograph of an upscale retail storefront with ADLER LA9417 compact 50W flood lights creating precision accent lighting. Multiple small fixtures creating dramatic highlighting of architectural features and signage. Warm 4000K illumination, premium modular design, discrete bracket-mounted fixtures, photorealistic detail, shot with Fujifilm GFX 100S"
            }
        ]
    },
    "LA9419": {
        "power": "600W",
        "context": "ultra high-power flagship flood light with DALI control",
        "scenes": [
            {
                "title": "Stadium Perimeter Ultra-Bright",
                "prompt": "Dramatic ultra-realistic photograph of a professional stadium at night, illuminated by ADLER LA9419 600W ultra-high-power flood lights. Massive architectural fixtures mounted on tall towers delivering 90,000 lumens of brilliant illumination. Cool 6000K light creating daylight-like visibility. Premium DALI-controlled installation, professional sports lighting, exceptional power and precision, shot with Phase One IQ4 camera"
            },
            {
                "title": "Large Industrial Complex Lighting",
                "prompt": "Professional architectural photograph of a large industrial manufacturing complex at night, with ADLER LA9419 600W flagship flood lights providing comprehensive area lighting. Multiple fixtures with DALI dimming control creating intelligent, zoned illumination. Powerful yet controlled lighting, premium die-cast aluminum fixtures, professional installation, photorealistic rendering, shot with Hasselblad H6D"
            }
        ]
    },
    "LA9420": {
        "power": "350W",
        "context": "high-efficiency architectural flood light",
        "scenes": [
            {
                "title": "Commercial Building Perimeter",
                "prompt": "Professional night photograph of a modern commercial office building with ADLER LA9420 350W high-efficiency flood lights illuminating the perimeter. Fixtures creating uniform security and aesthetic lighting with neutral 4000K color temperature. Clean architectural installation, wide beam coverage, premium die-cast aluminum fixtures, photorealistic quality, shot with Canon EOS R5"
            },
            {
                "title": "Landscape Feature Illumination",
                "prompt": "Elegant architectural photograph of a premium landscaped outdoor space at night, with ADLER LA9420 350W flood lights providing sophisticated area and feature lighting. Fixtures creating layered illumination with 5000K neutral white light. Professional landscape lighting installation, balanced beam distribution, high-efficiency performance, shot with Sony A1"
            }
        ]
    }
}

async def generate_images():
    """Generate AI images for all ADLER products"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        print("❌ ERROR: EMERGENT_LLM_KEY not found in environment")
        return {}
    
    output_dir = Path("/app/processed_images")
    output_dir.mkdir(exist_ok=True)
    
    print(f"\n{'='*80}")
    print(f"ADLER FLOOD LIGHT IMAGE GENERATION")
    print(f"Using: Gemini Nano Banana via Emergent LLM")
    print(f"{'='*80}\n")
    
    all_images = {}
    
    for base_code, image_spec in ADLER_IMAGE_SPECS.items():
        print(f"\n{'─'*80}")
        print(f"Generating images for {base_code} ({image_spec['power']} {image_spec['context']})")
        print(f"{'─'*80}\n")
        
        product_images = []
        
        for idx, scene in enumerate(image_spec['scenes'], 1):
            print(f"🎨 Scene {idx}/{len(image_spec['scenes'])}: {scene['title']}")
            
            try:
                # Create new chat session for each image
                session_id = f"adler_{base_code}_{idx}_{uuid.uuid4().hex[:8]}"
                chat = LlmChat(
                    api_key=api_key,
                    session_id=session_id,
                    system_message="You are an expert architectural photographer specializing in professional lighting installations."
                )
                
                # Configure for image generation
                chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(modalities=["image", "text"])
                
                # Generate image
                msg = UserMessage(text=scene['prompt'])
                text_response, images = await chat.send_message_multimodal_response(msg)
                
                if images and len(images) > 0:
                    image_data = images[0]
                    
                    # Save image
                    image_id = str(uuid.uuid4())
                    image_path = output_dir / f"{image_id}.png"
                    
                    # Decode and save
                    image_bytes = base64.b64decode(image_data['data'])
                    with open(image_path, 'wb') as f:
                        f.write(image_bytes)
                    
                    image_url = f"/processed_images/{image_id}.png"
                    product_images.append({
                        "url": image_url,
                        "alt": scene['title'],
                        "context": image_spec['context']
                    })
                    
                    print(f"   ✅ Generated: {image_url}")
                else:
                    print(f"   ❌ No image data returned")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
        
        all_images[base_code] = product_images
        print(f"\n✅ {base_code}: {len(product_images)} images generated")
    
    # Save image mappings for next script
    print(f"\n{'='*80}")
    print(f"IMAGE GENERATION SUMMARY")
    print(f"{'='*80}\n")
    
    for base_code, images in all_images.items():
        print(f"{base_code}: {len(images)} images")
    
    print(f"\n✅ Total images generated: {sum(len(imgs) for imgs in all_images.values())}")
    print(f"{'='*80}\n")
    
    # Return mapping for update script
    return all_images

if __name__ == "__main__":
    asyncio.run(generate_images())
