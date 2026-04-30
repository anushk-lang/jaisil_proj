#!/usr/bin/env python3
"""
Generate AI application images using Gemini Nano Banana - Retry with better error handling
"""
import asyncio
import os
import base64
import time
from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def generate_with_retry(prompt, output_path, max_retries=3):
    """Generate image with retry logic"""
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    api_key = os.getenv("EMERGENT_LLM_KEY") or os.getenv("GOOGLE_API_KEY")
    
    for attempt in range(max_retries):
        try:
            print(f"  Attempt {attempt + 1}/{max_retries}...")
            
            chat = LlmChat(
                api_key=api_key,
                session_id=f"img-gen-{int(time.time())}-{attempt}",
                system_message="Expert architectural photographer for luxury projects."
            )
            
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
                
                print(f"  ✅ Success: {output_path.name} ({len(image_bytes)} bytes)")
                return True
            else:
                print(f"  ⚠️ No image in response")
                
        except Exception as e:
            print(f"  ❌ Error: {str(e)[:100]}")
            if attempt < max_retries - 1:
                wait = 5 * (attempt + 1)
                print(f"  Waiting {wait}s before retry...")
                await asyncio.sleep(wait)
    
    return False


async def main():
    """Generate 2 application images for DUSTIN LA1163"""
    
    # Ensure output directory
    output_dir = Path("/app/frontend/public/generated-applications")
    output_dir.mkdir(exist_ok=True)
    
    product_id = "e98f4d09-2910-405c-87f7-f6c8764bd867"  # Actual _id from DB
    
    scenarios = [
        {
            "prompt": "Ultra-luxury 5-star Dubai hotel grand entrance at golden hour. Polished Italian marble pathway with DUSTIN inground LED lights creating warm amber uplighting effects along the walkway. Modern glass facade architecture, palm trees wrapped in golden lights, dramatic sunset sky. The recessed inground lights are flush with the marble surface, illuminating the path with sophisticated glow. Professional architectural photography, 8K ultra-realistic, magazine-quality luxury hospitality lighting design.",
            "filename": f"{product_id}_hospitality.jpg",
            "context": "High-End Hospitality - Hotel Entrance"
        },
        {
            "prompt": "Exclusive Dubai luxury villa infinity pool terrace at twilight. DUSTIN inground LED lights embedded flush in travertine stone decking, creating ambient pathway lighting with warm white glow around the illuminated pool. Contemporary Arabian architecture, floor-to-ceiling glass walls, designer lounge furniture, lush tropical landscaping. The inground fixtures provide elegant safety lighting and ambiance. Ultra-realistic architectural photography, professional outdoor lighting installation showcase, 8K quality.",
            "filename": f"{product_id}_residential.jpg",
            "context": "Luxury Residence - Villa Pool"
        }
    ]
    
    print("=" * 70)
    print("🎨 GENERATING AI APPLICATION IMAGES - DUSTIN LA1163")
    print("=" * 70)
    print()
    
    success_count = 0
    
    for i, scenario in enumerate(scenarios):
        print(f"Image {i+1}/2: {scenario['context']}")
        output_path = output_dir / scenario['filename']
        
        success = await generate_with_retry(scenario['prompt'], output_path)
        if success:
            success_count += 1
        
        print()
    
    # Update database
    if success_count > 0:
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
                    "alt": f"DUSTIN LA1163 in {scenario['context']}"
                })
        
        if app_images:
            await db.products.update_one(
                {"_id": product_id},
                {"$set": {"application_images": app_images}}
            )
            print(f"✅ Updated product in database with {len(app_images)} images")
        
        client.close()
    
    print()
    print("=" * 70)
    print(f"✅ COMPLETE: {success_count}/2 images generated successfully")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
