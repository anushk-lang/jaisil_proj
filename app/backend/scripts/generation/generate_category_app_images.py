#!/usr/bin/env python3
"""
Generate AI illustrations for product categories and applications
Following the same technical, minimal style as mounting type illustrations
"""

import os
import requests
import time
from openai import OpenAI

# Initialize OpenAI client with user's API key
client = OpenAI(
    api_key=os.environ.get('OPENAI_API_KEY')
)

# Base style for all illustrations
BASE_STYLE = "Technical line drawing illustration, minimal grayscale style, clean white background, architectural drawing aesthetic, side or 3/4 view, professional lighting catalog style, no text or labels, high detail, centered composition"

# Category illustrations for LUMI OUTDOOR
CATEGORY_PROMPTS = {
    "garden-light": f"Garden pathway lighting fixture with stake mount, illuminating plants and ground, {BASE_STYLE}",
    "bollard-light": f"Cylindrical bollard pathway light fixture on post, illuminating walkway, {BASE_STYLE}",
    "inground-light": f"Recessed ground-mounted uplight fixture flush with surface, upward beam of light, {BASE_STYLE}",
    "underwater-light": f"Underwater pool lighting fixture with waterproof housing, submerged with light rays in water, {BASE_STYLE}",
    "wall-washer": f"Wall-mounted grazing light fixture washing down building facade, {BASE_STYLE}",
    "flood-light": f"Outdoor floodlight fixture on adjustable bracket, wide beam illuminating area, {BASE_STYLE}",
    "street-light": f"Street lamp post with luminaire head, illuminating road surface, {BASE_STYLE}",
    "linear-light": f"Continuous linear LED lighting system, seamless light strip with architectural integration, {BASE_STYLE}"
}

# Application space illustrations for LUMI OUTDOOR
APPLICATION_PROMPTS = {
    "office": f"Modern office building exterior with architectural lighting at night, Dubai/UAE style, minimal grayscale illustration, {BASE_STYLE}",
    "landscape": f"Landscape garden with trees and pathways illuminated by outdoor lighting, Dubai park aesthetic, {BASE_STYLE}",
    "retail": f"Retail storefront exterior with architectural lighting highlighting facade, luxury shopping district Dubai style, {BASE_STYLE}",
    "museum-gallery": f"Museum or gallery building exterior with dramatic architectural lighting, cultural landmark aesthetic, {BASE_STYLE}"
}

def generate_image(prompt, output_path, retries=3):
    """Generate single image using OpenAI DALL-E with retries"""
    for attempt in range(retries):
        try:
            print(f"\n🎨 Generating: {output_path} (attempt {attempt + 1}/{retries})")
            print(f"   Prompt: {prompt[:100]}...")
            
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="hd",
                n=1
            )
            
            image_url = response.data[0].url
            
            # Download image
            img_response = requests.get(image_url, timeout=60)
            img_response.raise_for_status()
            
            # Save image
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(img_response.content)
            
            print(f"   ✅ Saved: {output_path}")
            return True
            
        except Exception as e:
            print(f"   ⚠️ Attempt {attempt + 1} failed: {str(e)}")
            if attempt < retries - 1:
                wait_time = (attempt + 1) * 3
                print(f"   ⏳ Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                print(f"   ❌ All attempts failed for {output_path}")
                return False

def main():
    print("=" * 60)
    print("GENERATING CATEGORY & APPLICATION ILLUSTRATIONS")
    print("Collection: LUMI OUTDOOR (Prototype)")
    print("=" * 60)
    
    # Generate category illustrations
    print("\n📦 GENERATING CATEGORY ILLUSTRATIONS (8 images)...")
    category_success = 0
    for slug, prompt in CATEGORY_PROMPTS.items():
        output_path = f"/app/frontend/public/images/categories/category-{slug}.png"
        if generate_image(prompt, output_path):
            category_success += 1
    
    print(f"\n✅ Categories: {category_success}/{len(CATEGORY_PROMPTS)} generated")
    
    # Generate application illustrations
    print("\n🏢 GENERATING APPLICATION ILLUSTRATIONS (4 images)...")
    app_success = 0
    for slug, prompt in APPLICATION_PROMPTS.items():
        output_path = f"/app/frontend/public/images/applications/app-{slug}.png"
        if generate_image(prompt, output_path):
            app_success += 1
    
    print(f"\n✅ Applications: {app_success}/{len(APPLICATION_PROMPTS)} generated")
    
    print("\n" + "=" * 60)
    print(f"TOTAL: {category_success + app_success}/{len(CATEGORY_PROMPTS) + len(APPLICATION_PROMPTS)} images generated successfully")
    print("=" * 60)

if __name__ == "__main__":
    main()
