#!/usr/bin/env python3
"""Generate LA9410 and LA9417 images (batch 2)"""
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

async def generate_batch2():
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    output_dir = Path("/app/frontend/public/generated-applications/adler")
    
    scenes = [
        ("la9410_parking.jpg", "Professional architectural photograph of a modern multi-level parking structure at night, uniformly illuminated by ADLER LA9410 300W flood lights. Premium die-cast aluminum fixtures (420mm × 320mm) mounted on concrete columns, providing bright, safe lighting with 90-degree wide beam coverage. Cool 6000K white light, 45,000 lumens per fixture, CRI 80+ for excellent color rendering. Black powder-coated IP66-rated fixtures, professional commercial installation. Clean, well-lit environment, photorealistic detail, shot with Sony A7R V camera"),
        ("la9410_loading.jpg", "Ultra-realistic night photograph of an active commercial loading dock and warehouse area, brightly illuminated by ADLER LA9410 300W flood lights for safe operations. Multiple robust fixtures with black finish mounted overhead and on walls, creating uniform work lighting with 90-degree beam spread. 6000K cool white, SMD 5050 LED technology, professional-grade illumination. Forklift and loading activities clearly visible under bright, even lighting. Industrial architectural photography, shot with Nikon Z9 camera, photorealistic quality"),
        ("la9417_hotel.jpg", "Elegant architectural photograph of a five-star boutique hotel entrance in Dubai at night, with sophisticated accent lighting using compact ADLER LA9417 50W modular flood lights. Small premium fixtures (270mm × 107mm) with silver-grey finish discreetly bracket-mounted on limestone facade, creating dramatic 15-degree narrow-beam spotlighting on architectural columns and entrance details. Warm 3000K lighting, 7,500 lumens, Philips LED technology. Luxury hospitality design, premium subtle installation, shot with Leica SL2 camera, architectural photography excellence")
    ]
    
    print("\\n🎨 Generating LA9410 and LA9417 images (3 total)\\n")
    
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
    
    print("✅ Batch 2 complete\\n")

asyncio.run(generate_batch2())
