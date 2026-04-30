#!/usr/bin/env python3
"""
Generate ULTRA-REALISTIC AI images using Gemini 3.1 Pro
Matching the reference quality: VISIBLE LED strips creating realistic gradient glow on surfaces
"""
import asyncio
import os
import base64
import time
from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def generate_image_gemini_pro(prompt, output_path, max_retries=3):
    """Generate image using Gemini 3.1 Pro (via Emergent LLM)"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    # Use EMERGENT_LLM_KEY or Google API key
    api_key = os.getenv("EMERGENT_LLM_KEY") or os.getenv("GOOGLE_API_KEY")
    
    for attempt in range(max_retries):
        try:
            print(f"    Attempt {attempt + 1}/{max_retries}...")
            
            chat = LlmChat(
                api_key=api_key,
                session_id=f"dustin-ultra-realistic-{int(time.time())}-{attempt}",
                system_message="You are an expert architectural photographer and lighting designer specializing in ultra-realistic product photography for luxury LED lighting installations."
            )
            
            # Use Gemini 3.1 Pro Image model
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
                
                print(f"    ✅ {output_path.name} ({len(image_bytes):,} bytes)")
                return True
            else:
                print(f"    ⚠️ No image returned")
                
        except Exception as e:
            error_msg = str(e)
            print(f"    ❌ {error_msg[:200]}")
            
            # If 503/quota error, try with different session
            if "503" in error_msg or "quota" in error_msg.lower():
                wait = 8 * (attempt + 1)
                print(f"    Waiting {wait}s before retry...")
                await asyncio.sleep(wait)
            elif attempt < max_retries - 1:
                await asyncio.sleep(3)
    
    return False


async def main():
    """Generate ULTRA-REALISTIC images at reference quality level"""
    
    product_id = "68813923-06c4-4b93-9eba-8e286826a488"
    output_dir = Path("/app/frontend/public/generated-applications")
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 90)
    print("🎨 GENERATING ULTRA-REALISTIC AI IMAGES - GEMINI 3.1 PRO")
    print("   Quality Level: VISIBLE LED FIXTURES + REALISTIC GRADIENT GLOW")
    print("   Reference Standard: Dubai villa twilight quality")
    print("=" * 90)
    print()
    
    # CRITICAL: Match the reference image quality
    # The reference shows LINEAR LED STRIPS visible at the BASE of a stone wall
    # Creating a SMOOTH GRADIENT (orange→pink→purple→blue) washing up the wall surface
    scenarios = [
        {
            "prompt": """Ultra-realistic architectural photography, professional lighting catalog quality. Luxury 5-star Dubai hotel grand entrance driveway at night, wide-angle view. FOCUS: Linear RGB LED inground fixtures installed flush in polished Italian marble walkway. The LED strips are CLEARLY VISIBLE as sleek recessed linear slots (1000mm long, 36mm wide) in the marble surface, positioned along both sides of the pathway. Each fixture emits a CONTINUOUS SMOOTH GRADIENT of vibrant colors (warm orange→pink→magenta→purple→blue→cyan→cool blue) casting upward wash light onto the vertical marble walls and surrounding architecture. The gradient is SEAMLESS and REALISTIC, showing proper light diffusion and color blending. Modern glass and steel hotel facade, palm trees, ambient architectural lighting. The linear LED fixtures are the PRIMARY light source creating this spectacular rainbow gradient effect. Professional commercial photography, 8K ultra-realistic, sharp focus on the LED fixtures and their light output. Twilight blue hour lighting. Make the LED strips and their colored light output the HERO of the image.""",
            "filename": f"{product_id}_hospitality.jpg",
            "context": "Hotel Entrance - RGB Gradient Wash"
        },
        {
            "prompt": """Ultra-realistic architectural photography, professional product catalog quality. Exclusive Dubai luxury villa exterior at twilight, close-up view of infinity pool deck area. FOCUS: Linear RGB LED inground fixtures embedded flush in travertine stone deck running along the pool perimeter wall. The LED strips are CLEARLY VISIBLE as elegant recessed linear slots in the stone, each fixture (1000mm long) emitting a BEAUTIFUL SMOOTH GRADIENT of colors (warm golden-amber→pink→purple→cyan→blue) washing up the textured stone wall surface. The gradient creates a REALISTIC glow with proper light diffusion, color mixing, and ambient reflection. Contemporary Arabian architecture with floor-to-ceiling glass walls, Dubai Marina skyline in background. The linear LED fixtures are positioned at the BASE of the wall, their colored light output creating the spectacular ambient lighting effect. Professional twilight photography, 8K quality, sharp detail on LED fixtures and gradient lighting. Make the visible LED strips and their smooth color gradient the HERO of the composition.""",
            "filename": f"{product_id}_residential.jpg",
            "context": "Villa Pool - RGB Wall Wash"
        }
    ]
    
    success_count = 0
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📸 Generating Image {i}/2: {scenario['context']}")
        output_path = output_dir / scenario['filename']
        
        success = await generate_image_gemini_pro(scenario['prompt'], output_path)
        if success:
            success_count += 1
        else:
            print(f"    ⚠️ Skipping to next image...")
        
        # Delay between requests
        if i < len(scenarios):
            print(f"    Waiting 5s before next generation...")
            await asyncio.sleep(5)
    
    # Update database
    if success_count > 0:
        print(f"\n💾 Updating database with {success_count} ultra-realistic images...")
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
                    "alt": f"DUSTIN LA1163 creating {scenario['context']}"
                })
        
        result = await db.products.update_one(
            {"product_id": product_id},
            {"$set": {"application_images": app_images}}
        )
        
        print(f"   ✅ Database updated")
        client.close()
    
    print("\n" + "=" * 90)
    print(f"✅ COMPLETE: {success_count}/2 ultra-realistic images generated")
    print("=" * 90)


if __name__ == "__main__":
    asyncio.run(main())
