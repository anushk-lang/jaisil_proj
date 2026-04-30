#!/usr/bin/env python3
"""
Regenerate ALL ADLER application images using OpenAI DALL-E 3
Following DUSTIN LA1163 benchmark approach for consistency and quality
"""

import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv
import aiohttp
from pathlib import Path

load_dotenv()

# Image generation specifications (following DUSTIN pattern)
ADLER_IMAGE_SPECS = {
    "LA9403": {
        "product_id": "f7258e47-dbc0-4752-8958-fbe246db2860",
        "power": "500W",
        "description": "massive high-power architectural flood light",
        "scenes": [
            {
                "filename": "la9403_stadium.jpg",
                "title": "Stadium Full Illumination",
                "prompt": "Professional architectural night photography of a modern sports stadium fully illuminated by powerful ADLER LA9403 500W flood lights. Multiple large die-cast aluminum fixtures (420mm × 535mm) mounted on tall poles around the perimeter, creating brilliant uniform coverage across the entire field. Cool 6000K white light, 75,000 lumens per fixture, wide 90-degree beam angles overlapping for seamless illumination. Premium IP66-rated fixtures with black powder-coated finish clearly visible. Photorealistic detail, ultra-sharp clarity, shot with Phase One XF IQ4 150MP camera, architectural lighting photography excellence"
            },
            {
                "filename": "la9403_building.jpg",
                "title": "Commercial Building Facade",
                "prompt": "Stunning architectural photograph of a premium Dubai office tower at night, dramatically illuminated by ADLER LA9403 500W high-power flood lights. Multiple robust die-cast aluminum fixtures mounted at ground level creating powerful upward light wash highlighting the building's modern glass and steel architecture. Warm 3000K color temperature, 60-degree beam angles for controlled vertical coverage. Premium commercial lighting installation, fixtures with black powder-coat finish, professional architectural excellence. Ultra-realistic, shot with Hasselblad H6D-400c camera, 8K quality"
            },
            {
                "filename": "la9403_industrial.jpg",
                "title": "Industrial Facility Perimeter",
                "prompt": "Professional night photograph of a large industrial manufacturing facility with comprehensive perimeter security lighting using ADLER LA9403 500W flood lights. Massive fixtures mounted on 10-meter steel masts creating overlapping zones of brilliant illumination. 90-degree wide flood beams, 6000K daylight color temperature, exceptional 150 lm/W efficiency. Die-cast aluminum IP66 fixtures clearly visible against night sky. Industrial-grade professional installation, photorealistic rendering, shot with Canon EOS R5 with 24mm lens"
            }
        ]
    },
    "LA9410": {
        "product_id": "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7",
        "power": "300W",
        "description": "medium-power architectural flood light",
        "scenes": [
            {
                "filename": "la9410_parking.jpg",
                "title": "Multi-Level Parking Structure",
                "prompt": "Professional architectural photograph of a modern multi-level parking structure at night, uniformly illuminated by ADLER LA9410 300W flood lights. Premium die-cast aluminum fixtures (420mm × 320mm) mounted on concrete columns, providing bright, safe lighting with 90-degree wide beam coverage. Cool 6000K white light, 45,000 lumens per fixture, CRI 80+ for excellent color rendering. Black powder-coated IP66-rated fixtures, professional commercial installation. Clean, well-lit environment, photorealistic detail, shot with Sony A7R V camera"
            },
            {
                "filename": "la9410_loading.jpg",
                "title": "Commercial Loading Dock",
                "prompt": "Ultra-realistic night photograph of an active commercial loading dock and warehouse area, brightly illuminated by ADLER LA9410 300W flood lights for safe operations. Multiple robust fixtures with black finish mounted overhead and on walls, creating uniform work lighting with 90-degree beam spread. 6000K cool white, SMD 5050 LED technology, professional-grade illumination. Forklift and loading activities clearly visible under bright, even lighting. Industrial architectural photography, shot with Nikon Z9 camera, photorealistic quality"
            }
        ]
    },
    "LA9417": {
        "product_id": "5d10b2c7-e9f1-4304-bed6-900e102e2870",
        "power": "50W",
        "description": "compact modular accent flood light",
        "scenes": [
            {
                "filename": "la9417_hotel.jpg",
                "title": "Luxury Hotel Entrance Accent",
                "prompt": "Elegant architectural photograph of a five-star boutique hotel entrance in Dubai at night, with sophisticated accent lighting using compact ADLER LA9417 50W modular flood lights. Small premium fixtures (270mm × 107mm) with silver-grey finish discreetly bracket-mounted on limestone facade, creating dramatic 15-degree narrow-beam spotlighting on architectural columns and entrance details. Warm 3000K lighting, 7,500 lumens, Philips LED technology. Luxury hospitality design, premium subtle installation, shot with Leica SL2 camera, architectural photography excellence"
            },
            {
                "filename": "la9417_retail.jpg",
                "title": "Premium Retail Facade Lighting",
                "prompt": "Professional night photograph of an upscale retail boutique storefront in Dubai Mall district, featuring precision accent lighting with ADLER LA9417 compact 50W flood lights. Multiple small modular fixtures creating dramatic highlighting of architectural features, brand signage, and window displays. 30-degree beam angles, warm 4000K neutral white, compact bracket-mounted design. Premium retail lighting installation, discrete fixtures with black finish, sophisticated commercial lighting. Photorealistic quality, shot with Fujifilm GFX 100 II camera"
            }
        ]
    },
    "LA9419": {
        "product_id": "ec8fb556-b3e6-4445-b14d-c7349dcf16f2",
        "power": "600W",
        "description": "ultra high-power flagship flood light with DALI control",
        "scenes": [
            {
                "filename": "la9419_stadium.jpg",
                "title": "Professional Stadium Ultra-Bright",
                "prompt": "Dramatic architectural photograph of a world-class football stadium at night, illuminated to broadcast-quality standards by ADLER LA9419 600W ultra-high-power flood lights. Massive professional-grade fixtures (353mm × 447mm) mounted on towering masts, delivering exceptional 90,000 lumens of uniform illumination across the entire playing field. Cool 6000K daylight color temperature, 60-degree precision beam control, DALI dimming protocol for intelligent control. Premium die-cast aluminum IP66 construction. Professional sports lighting installation, photorealistic excellence, shot with Phase One IQ4 camera system"
            },
            {
                "filename": "la9419_industrial.jpg",
                "title": "Large-Scale Industrial Complex",
                "prompt": "Professional wide-angle night photograph of a massive industrial petrochemical facility in UAE, with comprehensive area lighting using ADLER LA9419 600W flagship flood lights. Multiple large fixtures with DALI dimming control creating intelligent zoned illumination across processing units, storage tanks, and access roads. 90-degree wide flood coverage, 5000K neutral white for clear visibility, 90,000 lumens output. Robust black powder-coated fixtures on tall poles. Industrial-grade professional installation, shot with Hasselblad H6D camera, ultra-realistic rendering"
            }
        ]
    },
    "LA9420": {
        "product_id": "f97e068e-7b75-4aa5-8480-4bc38df2e0c4",
        "power": "350W",
        "description": "high-efficiency architectural flood light",
        "scenes": [
            {
                "filename": "la9420_commercial.jpg",
                "title": "Modern Office Complex Perimeter",
                "prompt": "Professional architectural photograph of a contemporary glass and steel office complex in Dubai at dusk, with perimeter security and aesthetic lighting using ADLER LA9420 350W high-efficiency flood lights. Premium die-cast aluminum fixtures (351mm × 340mm slim profile) with black finish mounted at ground level, providing uniform coverage with 90-degree beam spread. Neutral 4000K white light, exceptional 171 lm/W efficiency, 60,000 lumens. Clean architectural installation, professional commercial lighting. Shot with Canon EOS R5 camera, photorealistic quality, architectural photography excellence"
            },
            {
                "filename": "la9420_landscape.jpg",
                "title": "Premium Landscape and Hardscape",
                "prompt": "Elegant night photograph of a luxury Dubai villa's landscaped garden and outdoor entertainment area, beautifully illuminated by ADLER LA9420 350W architectural flood lights. Multiple fixtures with silver-grey powder-coat finish creating layered illumination of palm trees, water features, and hardscaped pathways. 5000K neutral white light, 90-degree wide coverage, sophisticated outdoor lighting design. Premium residential installation, high-efficiency performance, architectural landscape lighting. Ultra-realistic, shot with Sony A1 camera, professional quality"
            }
        ]
    }
}

async def download_image(session, url, filepath):
    """Download image from URL"""
    try:
        async with session.get(url) as response:
            if response.status == 200:
                content = await response.read()
                with open(filepath, 'wb') as f:
                    f.write(content)
                return True
            else:
                print(f"   ❌ HTTP {response.status}")
                return False
    except Exception as e:
        print(f"   ❌ Download error: {str(e)}")
        return False

async def regenerate_adler_images():
    """Regenerate all ADLER images using OpenAI DALL-E 3"""
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERROR: OPENAI_API_KEY not found")
        return
    
    client = AsyncOpenAI(api_key=api_key)
    output_dir = Path("/app/frontend/public/generated-applications/adler")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*80}")
    print(f"ADLER IMAGE REGENERATION - OpenAI DALL-E 3")
    print(f"Following DUSTIN LA1163 benchmark approach")
    print(f"{'='*80}\n")
    
    total_generated = 0
    
    async with aiohttp.ClientSession() as session:
        for base_code, specs in ADLER_IMAGE_SPECS.items():
            print(f"\n{'─'*80}")
            print(f"{base_code} - {specs['power']} {specs['description']}")
            print(f"{'─'*80}\n")
            
            for idx, scene in enumerate(specs['scenes'], 1):
                print(f"🎨 Scene {idx}/{len(specs['scenes'])}: {scene['title']}")
                
                try:
                    # Generate image using DALL-E 3
                    response = await client.images.generate(
                        model="dall-e-3",
                        prompt=scene['prompt'],
                        size="1792x1024",
                        quality="hd",
                        n=1
                    )
                    
                    if response.data and len(response.data) > 0:
                        image_url = response.data[0].url
                        filepath = output_dir / scene['filename']
                        
                        # Download image
                        print(f"   ⬇️  Downloading...")
                        success = await download_image(session, image_url, filepath)
                        
                        if success:
                            print(f"   ✅ Saved: {scene['filename']}")
                            total_generated += 1
                        else:
                            print(f"   ❌ Failed to download")
                    else:
                        print(f"   ❌ No image URL in response")
                        
                except Exception as e:
                    print(f"   ❌ Error: {str(e)}")
                
                # Small delay between generations
                await asyncio.sleep(2)
            
            print(f"\n✅ {base_code}: Generated {len(specs['scenes'])} images")
    
    print(f"\n{'='*80}")
    print(f"IMAGE GENERATION COMPLETE")
    print(f"{'='*80}")
    print(f"Total images generated: {total_generated}/{sum(len(s['scenes']) for s in ADLER_IMAGE_SPECS.values())}")
    print(f"Output directory: /app/frontend/public/generated-applications/adler/")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    asyncio.run(regenerate_adler_images())
