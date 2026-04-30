#!/usr/bin/env python3
"""
BATCH 2: Track, Spot, Linear & Specialty Lights (16 images)
"""

import os, requests, json, time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))
BASE_STYLE = "isolated product shot on clean white background, realistic 3D product render, NO photography equipment, professional catalog photography, centered, photorealistic"

existing = set()
cat_dir = "/app/frontend/public/images/categories/"
if os.path.exists(cat_dir):
    existing = {f.replace('category-', '').replace('.png', '') for f in os.listdir(cat_dir) if f.endswith('.png')}

BATCH2_PROMPTS = {
    "track-light": f"Track-mounted spotlight fixture with adjustable head and track adapter, {BASE_STYLE}",
    "spot-light": f"Adjustable spotlight fixture with gimbal head and focused beam, {BASE_STYLE}",
    "projector-light": f"Architectural projector light with gobo holder and lens system, {BASE_STYLE}",
    "track-accessories": f"Track lighting connectors and mounting accessories, {BASE_STYLE}",
    "magnetic-light": f"Magnetic track spotlight with magnetic base attachment, sleek minimal design, {BASE_STYLE}",
    "modular": f"Modular magnetic lighting system with interchangeable heads, {BASE_STYLE}",
    "modular-systems": f"Modular lighting system kit with connectable components, {BASE_STYLE}",
    "linear-system": f"Continuous linear LED system with aluminum profile and diffuser, {BASE_STYLE}",
    "linear-trunking": f"Linear trunking system for continuous lighting rows, {BASE_STYLE}",
    "linear-module": f"Modular linear LED module with connector system, {BASE_STYLE}",
    "picture-light": f"Picture light fixture for artwork, slim adjustable arm with focused beam, {BASE_STYLE}",
    "panel-light": f"LED panel light, flat square design with edge-lit or backlit technology, {BASE_STYLE}",
    "industrial-light": f"Industrial high-bay lighting fixture with robust aluminum housing, {BASE_STYLE}",
    "office-light": f"Office lighting fixture with anti-glare optics and clean design, {BASE_STYLE}",
    "light-fixture": f"Contemporary architectural LED fixture with minimal geometric housing, {BASE_STYLE}",
    "light": f"Modern LED light fixture with sleek geometric form, {BASE_STYLE}",
}

def gen(slug, prompt):
    if slug in existing:
        print(f"⏭️ {slug}")
        return True
    try:
        print(f"🎨 {slug}")
        r = client.images.generate(model="dall-e-3", prompt=prompt, size="1024x1024", quality="hd", n=1)
        img = requests.get(r.data[0].url, timeout=60).content
        os.makedirs(cat_dir, exist_ok=True)
        with open(f"{cat_dir}/category-{slug}.png", 'wb') as f:
            f.write(img)
        print(f"   ✅")
        time.sleep(1)
        return True
    except Exception as e:
        print(f"   ❌ {e}")
        return False

print("BATCH 2: Track, Linear, Specialty (16)")
success = sum(1 for s, p in BATCH2_PROMPTS.items() if gen(s, p))
print(f"\n✅ Batch 2: {success}/{len(BATCH2_PROMPTS)}")
