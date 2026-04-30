#!/usr/bin/env python3
"""
Regenerate AI application images for DUSTIN LA1163 - showing the ACTUAL product in Dubai luxury settings
The product is a LINEAR INGROUND LED LIGHT with COLORFUL RGB/multicolor capability
"""
import asyncio
import os
import base64
import time
from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def generate_image(prompt, output_path, max_retries=3):
    """Generate image using Gemini Nano Banana 2"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    # Use the unlimited Google API key
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
    
    for attempt in range(max_retries):
        try:
            print(f"  Attempt {attempt + 1}/{max_retries}...")
            
            chat = LlmChat(
                api_key=api_key,
                session_id=f"dustin-img-{int(time.time())}-{attempt}",
                system_message="Expert architectural photographer specializing in luxury lighting installations."
            )
            
            # Use Nano Banana 2 model
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
                modalities=["image", "text"]
            )
            
            msg = UserMessage(text=prompt)
            text_response, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                img_data = images[0]
                image_bytes = base64.b64decode(img_data['data'])
                
                with open(output_path, "wb") as f:
                    f.write(image_bytes)
                
                print(f"  ✅ Success: {output_path.name} ({len(image_bytes):,} bytes)")
                return True
            else:
                print(f"  ⚠️ No image in response")
                
        except Exception as e:
            print(f"  ❌ Error: {str(e)[:150]}")
            if attempt < max_retries - 1:
                wait = 5 * (attempt + 1)
                print(f"  Waiting {wait}s before retry...")
                await asyncio.sleep(wait)
    
    return False


async def generate_description():
    """Generate product description using OpenAI"""
    from openai import AsyncOpenAI
    
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    try:
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a technical writer for a premium LED lighting manufacturer. Write clear, compelling product descriptions that highlight both technical excellence and real-world applications."},
                {"role": "user", "content": """Write a compelling product description for the DUSTIN LA1163 inground light with these specifications:

Product: DUSTIN LA1163 - Linear Inground LED Light
Category: Architectural Outdoor Lighting
Specifications:
- Dimensions: L1000 x W36 x H60mm (linear profile)
- Input: 24VDC
- IP Rating: IP67 (fully weatherproof)
- Color: RGB/Multicolor capability (shows vibrant rainbow spectrum)
- Mounting: Flush inground installation

Applications: High-end hospitality (hotels, resorts), luxury residential villas, architectural landscape projects

Write 2-3 paragraphs that:
1. Lead with the unique visual impact and design versatility
2. Highlight the technical robustness (IP67, quality construction)
3. Describe ideal applications in Dubai-style luxury projects

Keep it professional but inspiring. Focus on value to architects and lighting designers."""}
            ],
            max_tokens=300,
            temperature=0.7
        )
        
        description = response.choices[0].message.content
        print(f"✅ Generated description ({len(description)} chars)")
        return description
        
    except Exception as e:
        print(f"❌ OpenAI error: {str(e)}")
        return None


async def main():
    """Regenerate images showing ACTUAL DUSTIN LA1163 product"""
    
    output_dir = Path("/app/frontend/public/generated-applications")
    output_dir.mkdir(exist_ok=True)
    
    # Correct product_id from database
    product_id = "68813923-06c4-4b93-9eba-8e286826a488"
    
    # CRITICAL: These prompts MUST show the ACTUAL DUSTIN LA1163 product
    # The product is a LINEAR INGROUND LED STRIP with VIBRANT MULTICOLOR RGB capability
    scenarios = [
        {
            "prompt": """Ultra-luxury 5-star Dubai hotel grand entrance at night. Polished Italian marble pathway with DUSTIN LA1163 LINEAR RGB LED INGROUND LIGHTS installed flush in the marble. The lights are LONG COLORFUL STRIPS showing VIBRANT RAINBOW colors (pink, purple, blue, cyan, green, yellow, orange) creating stunning uplighting along both sides of the walkway. Each inground fixture is a sleek linear strip 1000mm long, 36mm wide, creating continuous lines of color. Modern glass facade architecture, palm trees, dramatic night sky. The RGB LED strips create spectacular color-changing effects on the polished marble. Professional architectural photography, 8K ultra-realistic, magazine-quality luxury hospitality lighting design.""",
            "filename": f"{product_id}_hospitality.jpg",
            "context": "Hotel Entrance - Colorful LED Pathway Lighting"
        },
        {
            "prompt": """Exclusive Dubai luxury villa infinity pool terrace at twilight. DUSTIN LA1163 LINEAR RGB LED INGROUND LIGHTS embedded flush in travertine stone decking around the pool perimeter. The lights are COLORFUL LINEAR LED STRIPS showing VIBRANT MULTICOLOR illumination (purple, blue, cyan, orange, pink gradient) creating ambient pathway and pool surround lighting. Each fixture is a slim 1000mm linear strip creating continuous colored light lines in the stone. Contemporary Arabian architecture, floor-to-ceiling glass walls, designer furniture, lush landscaping. The multicolor LED strips provide spectacular color-changing ambiance and safety lighting. Ultra-realistic architectural photography, professional outdoor lighting showcase, 8K quality.""",
            "filename": f"{product_id}_residential.jpg",
            "context": "Villa Pool - RGB Ambient Lighting"
        }
    ]
    
    print("=" * 80)
    print("🎨 REGENERATING AI IMAGES - SHOWING ACTUAL DUSTIN LA1163 PRODUCT")
    print("=" * 80)
    print()
    
    success_count = 0
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📸 Image {i}/2: {scenario['context']}")
        print(f"   Output: {scenario['filename']}")
        output_path = output_dir / scenario['filename']
        
        success = await generate_image(scenario['prompt'], output_path)
        if success:
            success_count += 1
        
        # Small delay between requests
        if i < len(scenarios):
            await asyncio.sleep(2)
    
    print()
    print("=" * 80)
    
    # Generate product description
    print("\n📝 Generating product description with OpenAI...")
    description = await generate_description()
    
    # Update database
    if success_count > 0 or description:
        print("\n💾 Updating database...")
        mongo_url = os.getenv('MONGO_URL')
        client = AsyncIOMotorClient(mongo_url)
        db = client.lumibright_cms
        
        update_data = {}
        
        # Add application images
        if success_count > 0:
            app_images = []
            for scenario in scenarios:
                img_path = output_dir / scenario['filename']
                if img_path.exists():
                    app_images.append({
                        "url": f"/generated-applications/{scenario['filename']}",
                        "context": scenario['context'],
                        "alt": f"DUSTIN LA1163 Linear RGB LED installed in {scenario['context']}"
                    })
            update_data["application_images"] = app_images
            print(f"   ✓ {len(app_images)} application images")
        
        # Add description
        if description:
            update_data["long_description"] = description
            print(f"   ✓ Product description added")
        
        if update_data:
            result = await db.products.update_one(
                {"product_id": product_id},
                {"$set": update_data}
            )
            print(f"   ✅ Database updated (matched: {result.matched_count}, modified: {result.modified_count})")
        
        client.close()
    
    print()
    print("=" * 80)
    print(f"✅ COMPLETE: {success_count}/2 images + description generated")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
