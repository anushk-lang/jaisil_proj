#!/usr/bin/env python3
"""
Generate missing ADLER application images
LA9403: 3 images, LA9410: 2 images, LA9417: 1 image (hotel scene)
"""

import asyncio
import os
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import base64
import uuid
from pathlib import Path

load_dotenv()

MISSING_IMAGES = {
    "LA9403": [
        {
            "filename": "la9403_stadium.png",
            "title": "Sports Stadium Illumination",
            "prompt": "Ultra-realistic photograph of a massive 500W architectural flood light illuminating a modern sports stadium at night. The powerful ADLER LA9403 fixture is mounted on a tall pole, creating dramatic wide-angle coverage across the field. Show the intense, uniform light distribution with warm 3000K glow. Professional sports lighting installation, premium die-cast aluminum fixture visible in foreground, perfect beam control, photorealistic rendering, architectural photography, shot with Phase One XF camera"
        },
        {
            "filename": "la9403_facade.png",
            "title": "Building Facade Flood Lighting",
            "prompt": "Professional architectural photograph of a large commercial building facade illuminated by powerful ADLER LA9403 500W flood lights. Multiple fixtures mounted at ground level creating dramatic upward wash of light. Cool 6000K color temperature highlighting the building's modern architecture. Night photography, premium lighting installation, die-cast aluminum fixtures, perfect light distribution, architectural excellence, shot with Hasselblad H6D camera"
        },
        {
            "filename": "la9403_industrial.png",
            "title": "Industrial Facility Perimeter Lighting",
            "prompt": "Ultra-realistic night photograph of an industrial facility with ADLER LA9403 500W flood lights providing high-output perimeter security lighting. Fixtures mounted on tall masts creating overlapping coverage zones. Bright, uniform illumination across large open area. Professional industrial lighting, powerful architectural fixtures, wide 90-degree beam angles, photorealistic detail, shot with Canon EOS R5 in low light"
        }
    ],
    "LA9410": [
        {
            "filename": "la9410_parking.png",
            "title": "Parking Structure Illumination",
            "prompt": "Professional photograph of a modern parking structure illuminated by ADLER LA9410 300W architectural flood lights. Fixtures mounted on columns providing uniform coverage with 90-degree beam spread. Cool 6000K light creating safe, well-lit environment. Commercial lighting installation, IP66-rated fixtures, clean architectural design, photorealistic rendering, shot with Sony A7R IV"
        },
        {
            "filename": "la9410_loading.png",
            "title": "Loading Dock Area Lighting",
            "prompt": "Ultra-realistic photograph of a commercial loading dock area at night, illuminated by ADLER LA9410 300W flood lights. Multiple fixtures providing bright, uniform work lighting with excellent color rendering (CRI 80+). Professional industrial installation, die-cast aluminum fixtures visible, practical outdoor lighting, photorealistic detail, shot with Nikon Z9"
        }
    ],
    "LA9417": [
        {
            "filename": "la9417_hotel.png",
            "title": "Boutique Hotel Entrance Accent",
            "prompt": "Elegant architectural photograph of a luxury boutique hotel entrance at night, with compact ADLER LA9417 50W flood lights creating dramatic narrow-beam accent lighting. Small modular fixtures (270mm) discreetly mounted on facade, highlighting architectural details with 15-degree spot beams. Warm 3000K light, premium hospitality lighting, sophisticated installation, shot with Leica SL2"
        }
    ]
}

async def generate_missing_images():
    """Generate missing ADLER images"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    output_dir = Path("/app/frontend/public/generated-applications/adler")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*80}")
    print(f"GENERATING MISSING ADLER IMAGES")
    print(f"{'='*80}\n")
    
    generated_urls = {}
    
    for base_code, scenes in MISSING_IMAGES.items():
        print(f"\n📦 {base_code}: Generating {len(scenes)} images\n")
        
        product_images = []
        
        for scene in scenes:
            print(f"🎨 {scene['title']}")
            
            try:
                session_id = f"adler_{base_code}_{uuid.uuid4().hex[:8]}"
                chat = LlmChat(
                    api_key=api_key,
                    session_id=session_id,
                    system_message="You are an expert architectural photographer specializing in professional lighting installations."
                )
                
                chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(modalities=["image", "text"])
                
                msg = UserMessage(text=scene['prompt'])
                text_response, images = await chat.send_message_multimodal_response(msg)
                
                if images and len(images) > 0:
                    image_data = images[0]
                    image_path = output_dir / scene['filename']
                    
                    image_bytes = base64.b64decode(image_data['data'])
                    with open(image_path, 'wb') as f:
                        f.write(image_bytes)
                    
                    image_url = f"/generated-applications/adler/{scene['filename']}"
                    product_images.append({
                        "url": image_url,
                        "alt": scene['title']
                    })
                    
                    print(f"   ✅ Saved: {scene['filename']}")
                else:
                    print(f"   ❌ No image data returned")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
        
        generated_urls[base_code] = product_images
        print(f"\n✅ {base_code}: {len(product_images)}/{len(scenes)} images generated")
    
    print(f"\n{'='*80}")
    print(f"GENERATION COMPLETE")
    print(f"{'='*80}\n")
    
    for base_code, images in generated_urls.items():
        print(f"{base_code}: {len(images)} images")
        for img in images:
            print(f"  - {img['url']}")
    
    print()
    return generated_urls

if __name__ == "__main__":
    result = asyncio.run(generate_missing_images())
