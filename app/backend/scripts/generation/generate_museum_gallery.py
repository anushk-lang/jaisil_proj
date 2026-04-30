#!/usr/bin/env python3
"""
Generate Museum & Gallery AI images following Dubai premium aesthetic
Based on ApplicationDetailEnhanced.js config
"""

import os
import requests
import time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# Dubai premium aesthetic style
DUBAI_STYLE = "photorealistic architectural interior photography, Dubai premium aesthetic, contemporary luxury design, warm ambient lighting, premium materials (marble, travertine, polished surfaces), professional architectural photography, high-end finish quality, cinematic composition"

MUSEUM_GALLERY_PROMPTS = {
    "hero": f"Contemporary art gallery interior in Dubai, high ceilings with track lighting illuminating artwork on white walls, polished concrete floors, minimalist premium aesthetic, museum-quality lighting design, warm neutral tones, visitors viewing art, {DUBAI_STYLE}",
    
    "exhibition-primary": f"Art gallery exhibition space with track-mounted spotlights precisely illuminating paintings and sculptures on white walls, museum-grade lighting with narrow beam angles, premium gallery aesthetic, minimal heat distortion, conservation lighting, visitors admiring artwork, {DUBAI_STYLE}",
    
    "circulation-primary": f"Art gallery circulation hallway with indirect cove lighting providing soft ambient illumination, artwork visible along corridor, warm neutral 3500K lighting, travertine or marble floors, hidden light sources, wayfinding without competing with exhibits, premium gallery aesthetic, {DUBAI_STYLE}",
}

def generate_image(slug, prompt, output_path):
    """Generate museum image with retry"""
    for attempt in range(2):
        try:
            print(f"\n🎨 {slug}")
            print(f"   Prompt: {prompt[:120]}...")
            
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
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(img_response.content)
            
            print(f"   ✅ Saved: {output_path}")
            time.sleep(2)
            return True
            
        except Exception as e:
            print(f"   ⚠️ Attempt {attempt + 1} failed: {str(e)}")
            if attempt < 1:
                time.sleep(5)
    
    return False

print("=" * 70)
print("GENERATING MUSEUM & GALLERY AI IMAGES")
print("Dubai Premium Aesthetic - Museum-Grade Lighting")
print("=" * 70)

success = 0

# Hero image
if generate_image("Hero", MUSEUM_GALLERY_PROMPTS["hero"], 
                  "/app/frontend/public/ai/applications/museum-gallery/hero/hero.png"):
    success += 1

# Exhibition zone
if generate_image("Exhibition Primary", MUSEUM_GALLERY_PROMPTS["exhibition-primary"],
                  "/app/frontend/public/ai/applications/museum-gallery/exhibition/primary.png"):
    success += 1

# Circulation zone
if generate_image("Circulation Primary", MUSEUM_GALLERY_PROMPTS["circulation-primary"],
                  "/app/frontend/public/ai/applications/museum-gallery/circulation/primary.png"):
    success += 1

print("\n" + "=" * 70)
print(f"✅ COMPLETE: {success}/3 museum images generated")
print("=" * 70)
