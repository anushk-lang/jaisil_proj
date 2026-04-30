#!/usr/bin/env python3
"""
Regenerate bollard with CLEAN isolated product shot (NO equipment)
"""

import os
import requests
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# Ultra-clean bollard product shot
BOLLARD_PROMPT = "Single modern cylindrical bollard outdoor light fixture, isolated product shot, clean white background, NO photography equipment, NO studio lights visible, NO tripods, NO cameras, realistic 3D render of metal cylindrical body with frosted glass top diffuser, warm LED glow visible through glass, professional catalog photography, centered, photorealistic product render"

def generate_image(prompt, output_path):
    try:
        print(f"🎨 Generating clean bollard...")
        
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="hd",
            n=1
        )
        
        image_url = response.data[0].url
        img_response = requests.get(image_url, timeout=60)
        
        with open(output_path, 'wb') as f:
            f.write(img_response.content)
        
        print(f"✅ Saved clean bollard image")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

generate_image(BOLLARD_PROMPT, "/app/frontend/public/images/categories/category-bollard-light.png")
