#!/usr/bin/env python3
"""
1. Shorten product description to 1/3 length
2. Regenerate REALISTIC application images showing ACTUAL DUSTIN LA1163 creating the lighting effect
"""
import asyncio
import os
import aiohttp
from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from openai import AsyncOpenAI

load_dotenv()

async def generate_short_description():
    """Generate SHORT, punchy product description (1/3 original length)"""
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    try:
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a copywriter. Write SHORT, punchy product descriptions."},
                {"role": "user", "content": """Write a SHORT (max 400 characters) compelling description for DUSTIN LA1163:

- Linear inground RGB/RGBW LED light
- 1000mm x 36mm, IP67
- Multiple color modes: 3000K, 4000K, RGB, RGBW, Tunable White
- High-end hospitality and luxury residential
- Dubai-style projects

Make it punchy, technical, and inspiring. MAX 2-3 sentences. Focus on the multicolor capability and luxury applications."""}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        description = response.choices[0].message.content
        print(f"✅ Short description ({len(description)} chars): {description[:100]}...")
        return description
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return "Premium linear inground LED with RGB/RGBW multicolor capability. IP67 rated, perfect for luxury hospitality and residential projects in Dubai-style architecture."


async def generate_realistic_image(prompt, output_path):
    """Generate REALISTIC image showing ACTUAL product creating lighting effect"""
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    try:
        print(f"  Generating ultra-realistic image...")
        
        response = await client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1792x1024",
            quality="hd",
            n=1
        )
        
        image_url = response.data[0].url
        
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    image_bytes = await resp.read()
                    with open(output_path, "wb") as f:
                        f.write(image_bytes)
                    print(f"  ✅ {output_path.name} ({len(image_bytes):,} bytes)")
                    return True
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False


async def main():
    """Fix description and regenerate REALISTIC product application images"""
    
    product_id = "68813923-06c4-4b93-9eba-8e286826a488"
    output_dir = Path("/app/frontend/public/generated-applications")
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 80)
    print("🎨 FIXING PRODUCT PAGE ISSUES")
    print("=" * 80)
    
    # 1. Generate SHORT description
    print("\n📝 Step 1: Generating SHORT description (1/3 original length)...")
    short_desc = await generate_short_description()
    
    # 2. Generate REALISTIC application images
    print("\n📸 Step 2: Generating REALISTIC application images...")
    print("   CRITICAL: Images must show VISIBLE LED strips creating the lighting\n")
    
    scenarios = [
        {
            "prompt": """Ultra-realistic architectural photography: Luxury Dubai 5-star hotel entrance pathway at night. CLOSE-UP view showing LINEAR RGB LED INGROUND LIGHT FIXTURES clearly visible in the polished marble floor. The LED strips are sleek metal fixtures (1000mm long, 36mm wide) with GLOWING MULTICOLOR LIGHT emanating from them - vibrant rainbow gradient (pink→purple→blue→cyan→green→yellow→orange) creating dramatic uplighting on the white marble surface. You can SEE the actual LED strip fixtures recessed flush in the floor, with colored light streaming upward from the linear slots. Modern glass architecture, subtle ambient lighting, professional night photography. The LED fixtures themselves are the PRIMARY light source visible, showing how THIS product creates the stunning effect. 8K quality, commercial lighting catalog photography.""",
            "filename": f"{product_id}_hospitality.jpg",
            "context": "Hotel Pathway - RGB LED Uplighting"
        },
        {
            "prompt": """Ultra-realistic architectural photography: Exclusive Dubai villa infinity pool deck at twilight. CLOSE-UP showing LINEAR RGB LED INGROUND FIXTURES installed in travertine stone around pool edge. The LED strips are clearly VISIBLE as sleek recessed fixtures with GLOWING MULTICOLOR LIGHT (cyan→purple→magenta gradient) streaming from the linear slots, illuminating the stone deck and pool water. You can see the actual 1000mm linear LED fixtures with colored light emanating from them, creating ambient pool lighting. Contemporary glass villa architecture, designer furniture in background. The LED strips are the VISIBLE PRIMARY light source - this shows exactly how THIS product creates the lighting effect. Professional architectural lighting photography, 8K quality, product demonstration photo.""",
            "filename": f"{product_id}_residential.jpg",
            "context": "Villa Pool - RGB Deck Lighting"
        }
    ]
    
    success_count = 0
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n  Image {i}/2: {scenario['context']}")
        output_path = output_dir / scenario['filename']
        
        success = await generate_realistic_image(scenario['prompt'], output_path)
        if success:
            success_count += 1
        
        if i < len(scenarios):
            await asyncio.sleep(3)
    
    # 3. Update database
    print(f"\n💾 Step 3: Updating database...")
    mongo_url = os.getenv('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client.lumibright_cms
    
    update_data = {}
    
    # Add SHORT description
    if short_desc:
        update_data["long_description"] = short_desc
        print(f"   ✓ Short description: {len(short_desc)} chars")
    
    # Add realistic images
    if success_count > 0:
        app_images = []
        for scenario in scenarios:
            img_path = output_dir / scenario['filename']
            if img_path.exists():
                app_images.append({
                    "url": f"/generated-applications/{scenario['filename']}",
                    "context": scenario['context'],
                    "alt": f"DUSTIN LA1163 RGB LED creating {scenario['context']}"
                })
        update_data["application_images"] = app_images
        print(f"   ✓ {len(app_images)} realistic application images")
    
    if update_data:
        result = await db.products.update_one(
            {"product_id": product_id},
            {"$set": update_data}
        )
        print(f"   ✅ Updated (matched: {result.matched_count}, modified: {result.modified_count})")
    
    client.close()
    
    print("\n" + "=" * 80)
    print(f"✅ COMPLETE: {success_count}/2 realistic images + short description")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
