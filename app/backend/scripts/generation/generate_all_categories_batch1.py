#!/usr/bin/env python3
"""
Generate ALL product category illustrations
Batch approach for reliability
"""

import os
import requests
import json
import time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# Base style matching mounting type illustrations
BASE_STYLE = "isolated product shot on clean white background, realistic 3D product render, NO photography equipment, NO studio lights visible, NO tripods, professional catalog photography, centered composition, photorealistic"

# Load existing images to skip
existing_categories = set()
cat_dir = "/app/frontend/public/images/categories/"
if os.path.exists(cat_dir):
    existing_categories = {f.replace('category-', '').replace('.png', '') 
                          for f in os.listdir(cat_dir) if f.endswith('.png')}

print(f"Already have {len(existing_categories)} category images")

# ALL CATEGORY PROMPTS (67 total, organized by type)
CATEGORY_PROMPTS = {
    # INDOOR CEILING LIGHTS (8)
    "ceiling-recessed-light": f"Recessed ceiling downlight fixture with circular trim ring and LED module, {BASE_STYLE}",
    "ceiling-surface-light": f"Surface-mounted ceiling light fixture with round or square housing and LED, {BASE_STYLE}",
    "ceiling-suspended-light": f"Ceiling-suspended pendant light fixture hanging from cable or rod, {BASE_STYLE}",
    "down-light": f"Modern LED downlight fixture with adjustable gimbal, recessed trim ring, {BASE_STYLE}",
    "pendant-light": f"Contemporary pendant light fixture with cable suspension and decorative shade, {BASE_STYLE}",
    "suspended-lamp": f"Suspended decorative lamp fixture hanging from ceiling with elegant shade, {BASE_STYLE}",
    "ceiling-light": f"General ceiling-mounted light fixture with glass or acrylic diffuser, {BASE_STYLE}",
    "combo-light": f"Combination light fixture with multiple LED modules and adjustable heads, {BASE_STYLE}",
    
    # WALL LIGHTS (4)
    "wall-light": f"Modern wall-mounted light fixture with up/down light distribution, {BASE_STYLE}",
    "wall-lamp": f"Decorative wall lamp with elegant shade and wall bracket, {BASE_STYLE}",
    "wall-washer": f"Architectural wall washer light fixture for grazing illumination, adjustable bracket, {BASE_STYLE}",
    "wall/ceiling-lamps": f"Dual-purpose wall or ceiling mount lamp fixture with versatile mounting, {BASE_STYLE}",
    
    # FLOOR & TABLE LIGHTS (3)
    "floor-lamp": f"Contemporary floor standing lamp with base and adjustable head, {BASE_STYLE}",
    "table-lamp": f"Modern table lamp with base and shade, elegant desktop lighting, {BASE_STYLE}",
    "task-light": f"Focused task lighting fixture with adjustable arm and directed beam, {BASE_STYLE}",
    
    # TRACK & SPOT LIGHTS (4)
    "track-light": f"Track-mounted spotlight fixture with adjustable head and track adapter, {BASE_STYLE}",
    "spot-light": f"Adjustable spotlight fixture with gimbal head and focused beam, {BASE_STYLE}",
    "projector-light": f"Architectural projector light fixture with gobo holder and focusing lens, {BASE_STYLE}",
    "track-accessories": f"Track lighting system accessories including connectors and adapters, {BASE_STYLE}",
    
    # LINEAR SYSTEMS (4)
    "linear-system": f"Continuous linear LED lighting system with aluminum extrusion and diffuser, {BASE_STYLE}",
    "linear-light": f"Seamless linear LED light profile with minimal design and continuous illumination, {BASE_STYLE}",
    "linear-trunking": f"Linear trunking system for continuous row lighting with track integration, {BASE_STYLE}",
    "linear-module": f"Modular linear LED lighting module with connector system, {BASE_STYLE}",
    
    # SPECIALTY INDOOR (7)
    "magnetic-light": f"Magnetic track spotlight with magnetic attachment base, modern minimal design, {BASE_STYLE}",
    "modular": f"Modular lighting system with interchangeable components and magnetic mounting, {BASE_STYLE}",
    "modular-systems": f"Modular lighting system kit with multiple connectable fixture components, {BASE_STYLE}",
    "picture-light": f"Picture light fixture for artwork illumination, slim profile with adjustable arm, {BASE_STYLE}",
    "panel-light": f"LED panel light fixture, flat square or rectangular design with edge-lit technology, {BASE_STYLE}",
    "light-fixture": f"General architectural LED light fixture with modern minimal housing, {BASE_STYLE}",
    "light": f"Contemporary LED light fixture with clean geometric design, {BASE_STYLE}",
    
    # OUTDOOR LIGHTS (Already have 8 from lumi-outdoor)
    "garden-light": "skip - already generated",
    "bollard-light": "skip - already generated",
    "inground-light": "skip - already generated",
    "underwater-light": "skip - already generated",
    "wall-washer": "skip - already generated",
    "flood-light": "skip - already generated",
    "street-light": "skip - already generated",
    "linear-light": "skip - already generated",
    
    # OUTDOOR SPECIALTY (5)
    "tree-light": f"Tree uplighting fixture with spike mount for landscape illumination, {BASE_STYLE}",
    "deck-light": f"Recessed deck light fixture for outdoor flooring installation, {BASE_STYLE}",
    "hardscape-light": f"Hardscape lighting fixture for pathways and retaining walls, {BASE_STYLE}",
    "special-light": f"Specialty outdoor lighting fixture with unique design for landscape features, {BASE_STYLE}",
    "boundary-light": f"Boundary marker light fixture for perimeter and pathway definition, {BASE_STYLE}",
    
    # ARCHITECTURAL (2)
    "pixel-light": f"Pixel LED point light fixture for media facade installations, small discrete housing, {BASE_STYLE}",
    "brick-light": f"Brick light fixture for wall integration, recessed into masonry with trim, {BASE_STYLE}",
    
    # TECHNICAL/CONTROL (11 - TRONIX collection)
    "led-drivers": f"LED power supply driver unit with connection terminals and mounting bracket, technical product, {BASE_STYLE}",
    "led-modules": f"LED light engine module with circuit board and LED array visible, technical component, {BASE_STYLE}",
    "timers-and-controllers": f"Lighting control timer and controller device with digital display and buttons, {BASE_STYLE}",
    "controler": f"Smart lighting controller device with interface panel and connection ports, {BASE_STYLE}",
    "led-component": f"LED lighting component or module with electrical connections, technical part, {BASE_STYLE}",
    "sensors": f"Lighting control sensor device (motion/occupancy/daylight), wall or ceiling mount, {BASE_STYLE}",
    "digital-timer": f"Digital programmable timer switch with LCD display and programming buttons, {BASE_STYLE}",
    "mechanical-timer": f"Mechanical plug-in timer with dial and time segments, {BASE_STYLE}",
    "smart-wifi-socket": f"Smart WiFi-enabled electrical socket with app control, modern design, {BASE_STYLE}",
    "photocell": f"Photocell daylight sensor for automatic lighting control, electrical component, {BASE_STYLE}",
    "power-supply": f"LED power supply unit with transformer and connection terminals, technical component, {BASE_STYLE}",
    
    # ACCESSORIES & COMPONENTS (9 - FLEX/PRO collections)
    "aluminum-profile-kit": f"Aluminum extrusion profile kit for LED strip installation with mounting clips, {BASE_STYLE}",
    "aluminum-profiles": f"LED aluminum channel profiles in various shapes (corner, recessed, surface), {BASE_STYLE}",
    "neon-flex": f"Flexible LED neon lighting strip with silicone housing, bendable illuminated tube, {BASE_STYLE}",
    "diffuser": f"Light diffuser cover panel or lens for even light distribution, translucent material, {BASE_STYLE}",
    "end-cap": f"Aluminum profile end cap accessory for LED channel finishing, {BASE_STYLE}",
    "connectors-and-fasteners": f"Lighting system connectors, clips and mounting fasteners kit, technical accessories, {BASE_STYLE}",
    "components": f"Lighting system electrical components including connectors and parts, technical accessories, {BASE_STYLE}",
    "lightbox-accessories": f"Lightbox system accessories including frames and mounting hardware, {BASE_STYLE}",
    "sample-box": f"Product sample presentation box with organized compartments for lighting samples, {BASE_STYLE}",
    
    # SPECIALIZED (3)
    "industrial-light": f"Industrial high-bay or warehouse lighting fixture with robust housing, {BASE_STYLE}",
    "office-light": f"Office-grade recessed or suspended light fixture with anti-glare optics, {BASE_STYLE}",
    "hand-rail": f"Illuminated handrail system with integrated LED lighting for stairways, {BASE_STYLE}",
    
    # DECORATIVE (1 - already generated)
    "bulbs-and-lamps": f"Collection of various LED bulbs and decorative lamps in different shapes, {BASE_STYLE}",
}

def generate_image(slug, prompt, output_dir):
    """Generate single image with retry logic"""
    if slug in existing_categories:
        print(f"   ⏭️ Skip: {slug} (already exists)")
        return True
    
    if prompt.startswith("skip"):
        print(f"   ⏭️ Skip: {slug} (already generated)")
        return True
    
    output_path = f"{output_dir}/category-{slug}.png"
    
    for attempt in range(2):
        try:
            print(f"\n🎨 {slug}")
            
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
            
            os.makedirs(output_dir, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(img_response.content)
            
            print(f"   ✅ Saved")
            time.sleep(1)  # Rate limiting
            return True
            
        except Exception as e:
            print(f"   ⚠️ Attempt {attempt + 1} failed: {str(e)}")
            if attempt < 1:
                time.sleep(3)
    
    return False

# BATCH 1: Indoor & Ceiling Lights (12 images)
print("\n" + "=" * 60)
print("BATCH 1: INDOOR & CEILING LIGHTS (12 images)")
print("=" * 60)

batch1 = [
    "ceiling-recessed-light", "ceiling-surface-light", "ceiling-suspended-light", 
    "down-light", "pendant-light", "suspended-lamp", "ceiling-light", "combo-light",
    "wall-light", "wall-lamp", "wall/ceiling-lamps", "floor-lamp"
]

success = 0
for slug in batch1:
    if generate_image(slug, CATEGORY_PROMPTS[slug], "/app/frontend/public/images/categories"):
        success += 1

print(f"\n✅ Batch 1 Complete: {success}/{len(batch1)} generated")
