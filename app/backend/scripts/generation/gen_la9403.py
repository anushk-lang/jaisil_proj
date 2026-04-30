#!/usr/bin/env python3
"""Generate LA9403 images only (batch 1)"""
import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv
import aiohttp
from pathlib import Path

load_dotenv()

async def download_image(session, url, filepath):
    async with session.get(url) as response:
        if response.status == 200:
            with open(filepath, 'wb') as f:
                f.write(await response.read())
            return True
    return False

async def generate_la9403():
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    output_dir = Path("/app/frontend/public/generated-applications/adler")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    scenes = [
        ("la9403_stadium.jpg", "Professional architectural night photography of a modern sports stadium fully illuminated by powerful ADLER LA9403 500W flood lights. Multiple large die-cast aluminum fixtures (420mm × 535mm) mounted on tall poles around the perimeter, creating brilliant uniform coverage across the entire field. Cool 6000K white light, 75,000 lumens per fixture, wide 90-degree beam angles overlapping for seamless illumination. Premium IP66-rated fixtures with black powder-coated finish clearly visible. Photorealistic detail, ultra-sharp clarity, shot with Phase One XF IQ4 150MP camera, architectural lighting photography excellence"),
        ("la9403_building.jpg", "Stunning architectural photograph of a premium Dubai office tower at night, dramatically illuminated by ADLER LA9403 500W high-power flood lights. Multiple robust die-cast aluminum fixtures mounted at ground level creating powerful upward light wash highlighting the building's modern glass and steel architecture. Warm 3000K color temperature, 60-degree beam angles for controlled vertical coverage. Premium commercial lighting installation, fixtures with black powder-coat finish, professional architectural excellence. Ultra-realistic, shot with Hasselblad H6D-400c camera, 8K quality"),
        ("la9403_industrial.jpg", "Professional night photograph of a large industrial manufacturing facility with comprehensive perimeter security lighting using ADLER LA9403 500W flood lights. Massive fixtures mounted on 10-meter steel masts creating overlapping zones of brilliant illumination. 90-degree wide flood beams, 6000K daylight color temperature, exceptional 150 lm/W efficiency. Die-cast aluminum IP66 fixtures clearly visible against night sky. Industrial-grade professional installation, photorealistic rendering, shot with Canon EOS R5 with 24mm lens")
    ]
    
    print("\\n🎨 Generating LA9403 images (3 total)\\n")
    
    async with aiohttp.ClientSession() as session:
        for idx, (filename, prompt) in enumerate(scenes, 1):
            print(f"{idx}/3: {filename}")
            
            try:
                response = await client.images.generate(
                    model="dall-e-3",
                    prompt=prompt,
                    size="1792x1024",
                    quality="hd",
                    n=1
                )
                
                url = response.data[0].url
                filepath = output_dir / filename
                
                if await download_image(session, url, filepath):
                    print(f"   ✅ Saved\\n")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}\\n")
            
            await asyncio.sleep(2)
    
    print("✅ LA9403 images complete\\n")

asyncio.run(generate_la9403())
