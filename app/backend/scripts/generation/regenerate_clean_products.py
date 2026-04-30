#!/usr/bin/env python3
"""
Regenerate category images with clean, isolated product shots (NO equipment)
"""

import os
import requests
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# FIXED: Clean product shots with NO photography equipment
CATEGORY_PROMPTS_CLEAN = {
    "garden-light": "Modern cylindrical garden pathway light fixture on stake mount, isolated on white background, realistic 3D product render, clean minimal composition, no equipment, photorealistic LED garden light, centered, catalog quality",
    
    "bollard-light": "Modern cylindrical bollard pathway light fixture, sleek metal body with frosted glass top diffuser, isolated on white background, realistic 3D product render, NO photography equipment, NO studio gear, clean product shot, LED bollard light, centered composition, catalog quality",
    
    "inground-light": "Recessed inground uplight fixture, circular metal housing flush-mounted, isolated on white background, realistic 3D product render, clean minimal composition, LED inground light, centered, catalog quality",
    
    "underwater-light": "Underwater pool light fixture with waterproof sealed housing, isolated on white background, realistic 3D product render, clean composition, submersible LED light, centered, catalog quality",
    
    "wall-washer": "Wall-mounted LED washer light fixture, angled rectangular housing, isolated on white background, realistic 3D product render, clean minimal composition, architectural wall grazing light, centered, catalog quality",
    
    "flood-light": "LED floodlight fixture on adjustable bracket mount, square housing with visible LED array, isolated on white background, realistic 3D product render, clean composition, outdoor flood light, centered, catalog quality",
    
    "street-light": "Modern LED street light luminaire head, cobra-style housing, isolated on white background, realistic 3D product render, clean minimal composition, roadway lighting fixture, centered, catalog quality",
    
    "linear-light": "Continuous linear LED lighting profile, sleek aluminum extrusion with diffuser, isolated on white background, realistic 3D product render, clean composition, architectural linear system, centered, catalog quality"
}

def generate_image(prompt, output_path):
    try:
        print(f"\n🎨 Generating: {os.path.basename(output_path)}")
        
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
        print(f"   ❌ Error: {str(e)}")
        return False

print("=" * 60)
print("REGENERATING CLEAN PRODUCT IMAGES (No Equipment)")
print("=" * 60)

success = 0
for slug, prompt in CATEGORY_PROMPTS_CLEAN.items():
    output_path = f"/app/frontend/public/images/categories/category-{slug}.png"
    if generate_image(prompt, output_path):
        success += 1

print(f"\n✅ Regenerated: {success}/{len(CATEGORY_PROMPTS_CLEAN)} images")
