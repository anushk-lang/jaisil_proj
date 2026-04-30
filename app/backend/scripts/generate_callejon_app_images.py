"""
Generate realistic application images for CALLEJON recessed downlights.
Each size/power group gets a unique, spec-accurate application scene.
"""
import asyncio
import os
import sys
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')

from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

API_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"
os.makedirs(IMAGE_DIR, exist_ok=True)

# ─── Each size group mapped to its ideal lighting design application ───
PROMPTS = [
    {
        "slug": "callejon_7w_jewelry_accent",
        "power_group": "7W",
        "codes": ["L01130","L01131","L01132","L01133","L01176","L01177","L01178","L01179"],
        "prompt": (
            "Professional architectural interior photograph of a luxury jewelry boutique. "
            "Very small 45mm flush recessed ceiling downlights with warm 2700K light and narrow 20-degree beams "
            "create precise accent spots on glass jewelry display vitrines showing diamond rings and necklaces. "
            "Dark matte ceiling with tiny pinhole downlights barely visible. Polished dark marble countertop, "
            "velvet display pads. The small 7-watt fixtures produce intimate pools of warm golden light on each piece. "
            "Professional interior photography, shallow depth of field, evening ambiance, IP44 rated for high humidity."
        )
    },
    {
        "slug": "callejon_9w_art_gallery",
        "power_group": "9W",
        "codes": ["L01172","L01173","L01174","L01175","L01180","L01181","L01182","L01183"],
        "prompt": (
            "Professional architectural photograph of a contemporary art museum gallery interior. "
            "Compact 70mm ceiling recessed spotlights with ultra-narrow 10-degree beams precisely illuminate "
            "individual framed paintings and sculptures on white gallery walls. Neutral 4000K color temperature, "
            "CRI 90+ showing true artwork colors. 9-watt fixtures producing 856 lumens of focused light. "
            "High 4-meter white ceiling with clean recessed apertures. Polished concrete floor. Dramatic contrast "
            "between brightly lit artworks and subtly shadowed wall sections between them. Professional museum lighting."
        )
    },
    {
        "slug": "callejon_10w_hotel_corridor",
        "power_group": "10W",
        "codes": ["L01134","L01135","L01136","L01137","L01138","L01139","L01140","L01141","L01142","L01143","L01164","L01165","L01166","L01167"],
        "prompt": (
            "Professional architectural photograph of a luxury 5-star boutique hotel corridor at evening. "
            "Deep-recessed 45mm ceiling downlights with 10W warm 3000K light create an elegant rhythm of soft "
            "overlapping light pools along a carpeted hallway. Rich dark walnut wood paneling, textured fabric wallpaper, "
            "brass room number plates. The deep-recessed fixtures are nearly invisible in the ceiling creating a clean "
            "architectural look with just warm circles of light on the floor. Shot at eye level showing corridor perspective depth. "
            "Warm intimate hospitality atmosphere, evening mood."
        )
    },
    {
        "slug": "callejon_14w_restaurant_dining",
        "power_group": "14W",
        "codes": ["L01184","L01185","L01186"],
        "prompt": (
            "Professional architectural interior photograph of an upscale fine-dining restaurant interior. "
            "Medium 82mm ceiling recessed downlights with 14W very warm 2700K light and 24-degree beams illuminate "
            "individual dining tables, each with its own dedicated overhead light creating intimate pools of warm light. "
            "CRI 90+ showing beautiful natural food colors on white ceramic plates. Dark ceiling barely visible, "
            "exposed stone walls, leather banquette seating, crystal wine glasses catching warm light reflections. "
            "1019 lumens per fixture provides comfortable reading light for menus. Evening fine dining atmosphere."
        )
    },
]

async def generate_images():
    gen = OpenAIImageGeneration(api_key=API_KEY)
    results = {}

    for item in PROMPTS:
        slug = item["slug"]
        power = item["power_group"]
        print(f"\n Generating: {slug} ({power})...")
        try:
            images = await gen.generate_images(
                prompt=item["prompt"],
                model="gpt-image-1",
                number_of_images=1
            )
            if images and len(images) > 0:
                filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
                with open(filepath, "wb") as f:
                    f.write(images[0])
                results[slug] = f"/product-images/application/{slug}.png"
                print(f"  Saved: {filepath} ({len(images[0])} bytes)")
            else:
                print(f"  WARNING: No image returned for {slug}")
        except Exception as e:
            print(f"  ERROR: {e}")

    return results

results = asyncio.run(generate_images())
print(f"\n{'='*60}")
print(f"Generated {len(results)} images")
for slug, path in results.items():
    print(f"  {slug} -> {path}")
