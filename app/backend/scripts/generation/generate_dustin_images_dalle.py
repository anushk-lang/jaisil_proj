#!/usr/bin/env python3
"""
Generate AI application images for DUSTIN LA1163 using OpenAI DALL-E
Shows the ACTUAL product (colorful linear RGB LED inground light) in Dubai luxury settings
"""
import asyncio
import os
import aiohttp
from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from openai import AsyncOpenAI

load_dotenv()

async def generate_image_dalle(prompt, output_path):
    """Generate image using OpenAI DALL-E 3"""
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    try:
        print(f"  Generating with DALL-E 3...")
        
        response = await client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1792x1024",
            quality="hd",
            n=1
        )
        
        image_url = response.data[0].url
        print(f"  ✓ Image generated, downloading...")
        
        # Download the image
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    image_bytes = await resp.read()
                    with open(output_path, "wb") as f:
                        f.write(image_bytes)
                    print(f"  ✅ Success: {output_path.name} ({len(image_bytes):,} bytes)")
                    return True
                else:
                    print(f"  ❌ Download failed: {resp.status}")
                    return False
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False


async def main():
    """Generate realistic application images showing ACTUAL DUSTIN LA1163 product"""
    
    output_dir = Path("/app/frontend/public/generated-applications")
    output_dir.mkdir(exist_ok=True)
    
    product_id = "68813923-06c4-4b93-9eba-8e286826a488"
    
    # CRITICAL: Show the ACTUAL DUSTIN LA1163 - a COLORFUL LINEAR RGB LED STRIP
    scenarios = [
        {
            "prompt": "Professional architectural photography of a luxury 5-star Dubai hotel entrance at night. Polished Italian marble grand walkway with stunning linear RGB LED inground lights installed flush in the marble surface. The lights are sleek 1-meter long colorful LED strips creating vibrant rainbow spectrum effects (pink, magenta, blue, cyan, green, yellow, orange) along both sides of the pathway. Each inground fixture is a thin linear strip (1000mm x 36mm) creating continuous lines of multicolor illumination. Modern glass and steel architecture, palm trees, warm ambient lighting. The RGB LED strips transform the entrance with spectacular color-changing effects. Ultra-realistic, 8K quality, magazine-worthy luxury hospitality lighting design showcase.",
            "filename": f"{product_id}_hospitality.jpg",
            "context": "Hotel Entrance - RGB LED Pathway"
        },
        {
            "prompt": "Professional architectural photography of an exclusive Dubai luxury villa infinity pool at twilight. Travertine stone deck with stunning linear RGB LED inground lights embedded flush around the pool perimeter. The lights are sleek colorful LED strips (1000mm long) showing vibrant multicolor illumination (purple, blue, cyan, pink gradient) creating ambient pool surround lighting. Contemporary Arabian architecture with floor-to-ceiling glass walls, designer outdoor furniture, lush tropical landscaping. The multicolor LED strips provide spectacular color-changing ambiance lighting. Ultra-realistic, 8K quality, professional outdoor lighting installation showcase.",
            "filename": f"{product_id}_residential.jpg",
            "context": "Villa Pool - RGB Ambient Lighting"
        }
    ]
    
    print("=" * 80)
    print("🎨 GENERATING AI IMAGES WITH DALL-E 3 - DUSTIN LA1163")
    print("   Showing ACTUAL PRODUCT: Colorful Linear RGB LED Inground Light")
    print("=" * 80)
    print()
    
    success_count = 0
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📸 Image {i}/2: {scenario['context']}")
        output_path = output_dir / scenario['filename']
        
        success = await generate_image_dalle(scenario['prompt'], output_path)
        if success:
            success_count += 1
        
        # Delay between requests
        if i < len(scenarios):
            print(f"  Waiting 3s before next generation...")
            await asyncio.sleep(3)
    
    # Update database with application images
    if success_count > 0:
        print(f"\n💾 Updating database with {success_count} images...")
        mongo_url = os.getenv('MONGO_URL')
        client = AsyncIOMotorClient(mongo_url)
        db = client.lumibright_cms
        
        app_images = []
        for scenario in scenarios:
            img_path = output_dir / scenario['filename']
            if img_path.exists():
                app_images.append({
                    "url": f"/generated-applications/{scenario['filename']}",
                    "context": scenario['context'],
                    "alt": f"DUSTIN LA1163 RGB LED installed in {scenario['context']}"
                })
        
        result = await db.products.update_one(
            {"product_id": product_id},
            {"$set": {"application_images": app_images}}
        )
        
        print(f"   ✅ Database updated (matched: {result.matched_count}, modified: {result.modified_count})")
        client.close()
    
    print()
    print("=" * 80)
    print(f"✅ COMPLETE: Generated {success_count}/2 realistic application images")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
