#!/usr/bin/env python3
"""
Regenerate corrected illustrations:
- Bollard: Realistic product model
- Applications: Interior spaces with lighting effects
"""

import os
import requests
import time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# FIXED: Realistic bollard model
BOLLARD_PROMPT = "Professional product photography of a modern cylindrical bollard outdoor pathway light fixture, realistic 3D render, metal body with glass top diffuser, LED light source visible, studio lighting on white background, centered composition, photorealistic, high detail, catalog quality"

# FIXED: Interior application spaces with lighting effects (not exteriors!)
APPLICATION_PROMPTS = {
    "office": "Modern office interior workspace showing multiple lighting types: recessed downlights in ceiling, linear LED strips, task lighting on desks, minimal furniture, clean professional space, architectural lighting design, grayscale technical illustration style, side view perspective, Dubai contemporary office aesthetic",
    
    "landscape": "Outdoor landscape garden scene at dusk with pathway lighting: bollard lights along walkway, uplights on trees, inground lights, subtle illumination effects, Dubai park aesthetic, minimal illustration style, grayscale rendering, professional landscape lighting design",
    
    "retail": "Modern retail store interior with product displays illuminated by track lighting, accent spotlights, and linear systems, luxury boutique aesthetic, minimal grayscale illustration, Dubai high-end retail design, showing lighting effects highlighting merchandise",
    
    "museum-gallery": "Art gallery interior with paintings on walls, precise track lighting and picture lights illuminating artworks, museum-quality lighting design, minimal grayscale illustration style, professional gallery lighting aesthetic"
}

def generate_image(prompt, output_path, retries=2):
    for attempt in range(retries):
        try:
            print(f"\n🎨 Generating: {os.path.basename(output_path)} (attempt {attempt + 1}/{retries})")
            
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="hd",
                n=1
            )
            
            image_url = response.data[0].url
            img_response = requests.get(image_url, timeout=60)
            img_response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                f.write(img_response.content)
            
            print(f"   ✅ Saved")
            return True
            
        except Exception as e:
            print(f"   ⚠️ Failed: {str(e)}")
            if attempt < retries - 1:
                time.sleep(3)
    
    return False

# Regenerate bollard
print("=" * 60)
print("REGENERATING CORRECTED IMAGES")
print("=" * 60)

print("\n📦 BOLLARD LIGHT (Realistic Product Model)...")
generate_image(BOLLARD_PROMPT, "/app/frontend/public/images/categories/category-bollard-light.png")

print("\n🏢 APPLICATION INTERIORS (With Lighting Effects)...")
for slug, prompt in APPLICATION_PROMPTS.items():
    output_path = f"/app/frontend/public/images/applications/app-{slug}.png"
    generate_image(prompt, output_path)

print("\n" + "=" * 60)
print("REGENERATION COMPLETE")
print("=" * 60)
