#!/usr/bin/env python3
"""
Generate AURA's AI avatar - a realistic, professional British woman
"""

import asyncio
import base64
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

async def generate_aura_avatar():
    # Use the existing OpenAI API key
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("❌ No OpenAI API key found")
        return
    
    print("🎨 Generating AURA's avatar...")
    print("   Using GPT-Image-1 for photorealistic generation...")
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    # Detailed prompt for a sophisticated, professional British woman
    prompt = """
    Professional portrait photograph of a beautiful British woman in her early 30s, 
    perfect for an AI assistant avatar. She has an elegant, sophisticated appearance 
    with a warm, welcoming smile. Professional makeup, styled hair. 
    She's wearing smart business attire. The expression is friendly, intelligent, 
    and approachable - perfect for a luxury lighting consultant. 
    Studio lighting, high-end professional photography, magazine quality, 
    photorealistic, 8k resolution, centered composition, neutral background,
    soft bokeh effect. British features, elegant and refined appearance.
    """
    
    try:
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            # Save to frontend public folder
            avatar_path = "/app/frontend/public/aura-avatar.png"
            with open(avatar_path, "wb") as f:
                f.write(images[0])
            
            print(f"✅ AURA's avatar generated successfully!")
            print(f"   Saved to: {avatar_path}")
            print(f"   File size: {len(images[0]) / 1024:.2f} KB")
            
            # Also save a copy to backend for reference
            backend_path = "/app/backend/aura-avatar.png"
            with open(backend_path, "wb") as f:
                f.write(images[0])
            
            return True
        else:
            print("❌ No image was generated")
            return False
            
    except Exception as e:
        print(f"❌ Error generating avatar: {str(e)}")
        return False

if __name__ == "__main__":
    asyncio.run(generate_aura_avatar())
