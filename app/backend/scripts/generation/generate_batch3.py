#!/usr/bin/env python3
"""BATCH 3: Outdoor Specialty, Decorative, Technical (Remaining ~30)"""
import os, requests, time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))
BASE = "isolated product shot on clean white background, realistic 3D render, NO equipment, professional catalog, centered, photorealistic"

existing = {f.replace('category-', '').replace('.png', '') for f in os.listdir("/app/frontend/public/images/categories/") if f.endswith('.png')}

BATCH3 = {
    "light-fixture": f"Contemporary architectural LED fixture minimal housing, {BASE}",
    "light": f"Modern LED light sleek geometric form, {BASE}",
    "tree-light": f"Tree uplighting spike-mount fixture for landscape, {BASE}",
    "deck-light": f"Recessed deck light for outdoor flooring, {BASE}",
    "hardscape-light": f"Hardscape pathway retaining wall lighting, {BASE}",
    "special-light": f"Specialty landscape lighting unique design, {BASE}",
    "boundary-light": f"Boundary marker perimeter pathway light, {BASE}",
    "pixel-light": f"Pixel LED point light media facade, small discrete, {BASE}",
    "brick-light": f"Brick recessed wall integration light with trim, {BASE}",
    "led-drivers": f"LED power driver unit terminals and bracket, {BASE}",
    "led-modules": f"LED engine module circuit board array, {BASE}",
    "timers-and-controllers": f"Lighting timer controller digital display buttons, {BASE}",
    "controler": f"Smart lighting controller interface panel ports, {BASE}",
    "led-component": f"LED component module electrical connections, {BASE}",
    "sensors": f"Motion occupancy daylight sensor wall ceiling mount, {BASE}",
    "digital-timer": f"Digital programmable timer LCD display, {BASE}",
    "mechanical-timer": f"Mechanical plugin timer with dial segments, {BASE}",
    "smart-wifi-socket": f"Smart WiFi socket app control modern, {BASE}",
    "photocell": f"Photocell daylight sensor automatic control, {BASE}",
    "power-supply": f"LED power supply transformer terminals, {BASE}",
    "aluminum-profile-kit": f"Aluminum LED profile kit mounting clips, {BASE}",
    "aluminum-profiles": f"LED aluminum channel profiles various shapes, {BASE}",
    "neon-flex": f"Flexible LED neon strip silicone bendable tube, {BASE}",
    "diffuser": f"Light diffuser cover translucent panel, {BASE}",
    "end-cap": f"Aluminum LED profile end cap finishing, {BASE}",
    "connectors-and-fasteners": f"Lighting connectors clips fasteners kit, {BASE}",
    "components": f"Lighting electrical components connectors parts, {BASE}",
    "lightbox-accessories": f"Lightbox frames mounting hardware accessories, {BASE}",
    "sample-box": f"Product sample box organized compartments, {BASE}",
    "bulbs-and-lamps": f"Various LED bulbs decorative lamps different shapes, {BASE}",
    "table-lamp": f"Modern table lamp base shade desktop lighting, {BASE}",
    "task-light": f"Task lighting adjustable arm directed beam, {BASE}",
    "hand-rail": f"Illuminated handrail integrated LED stairways, {BASE}",
}

def gen(s, p):
    if s in existing:
        print(f"⏭️ {s}")
        return True
    try:
        print(f"🎨 {s}")
        r = client.images.generate(model="dall-e-3", prompt=p, size="1024x1024", quality="hd", n=1)
        img = requests.get(r.data[0].url, timeout=60).content
        with open(f"/app/frontend/public/images/categories/category-{s}.png", 'wb') as f:
            f.write(img)
        print(f"   ✅")
        time.sleep(1)
        return True
    except Exception as e:
        print(f"   ❌ {str(e)[:50]}")
        return False

success = sum(1 for s, p in BATCH3.items() if gen(s, p))
print(f"\n✅ Batch 3: {success}/{len(BATCH3)}")
