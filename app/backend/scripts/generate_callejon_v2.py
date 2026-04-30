"""
Generate CALLEJON application images in the style of iGuzzini / Delta Light / XAL.

Key visual principles from premium brands:
- Wide architectural shots showing the FULL spatial context
- Light as the invisible hero: visible beam cones, wall washing, grazing effects
- Bright, balanced exposure (not overly dark/moody)
- Natural material palettes: concrete, timber, stone, plaster, glass
- Human-scale references: furniture, art, objects
- The fixture aperture is clean and minimal in the ceiling
- Focus on how light SHAPES the architecture, not on the fixture itself
"""
import asyncio
import os
import base64
import uuid
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')

from emergentintegrations.llm.chat import LlmChat, UserMessage

GEMINI_KEY = os.environ.get('GEMINI_API_KEY')
# Use EMERGENT_LLM_KEY as the API key for emergentintegrations
EMERGENT_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"
os.makedirs(IMAGE_DIR, exist_ok=True)

# ─── iGuzzini / Delta Light / XAL style prompts ───
# Each prompt is tailored to the EXACT specs of each CALLEJON variant
PROMPTS = [
    {
        "slug": "callejon_7w_jewelry_boutique",
        "power": "7W",
        "desc": "Ø45mm cut-out, 547lm, 20° beam, 2700K, CRI90+",
        "codes": ["L01130","L01131","L01132","L01133","L01176","L01177","L01178","L01179"],
        "prompt": (
            "Wide-angle professional architectural interior photograph, iGuzzini/Delta Light editorial style. "
            "A high-end jewelry boutique with very small 45mm recessed ceiling downlights. "
            "The tiny apertures are barely visible in the smooth white plaster ceiling. "
            "Each 7W downlight casts a precise 20-degree warm 2700K beam cone that is visible as a soft circle of light "
            "on the polished dark stone display counter below. Glass jewelry vitrines with diamond pieces catch the warm light. "
            "The beam pattern on the counter surface clearly shows the narrow cone angle. "
            "Bright balanced exposure, not overly dark. White oak cabinetry, brushed brass fixtures, terrazzo floor. "
            "Shot from eye level showing ceiling, walls, and floor in one composed frame. "
            "Professional architectural photography, 24mm wide-angle lens, natural color grading."
        )
    },
    {
        "slug": "callejon_9w_museum_gallery",
        "power": "9W",
        "desc": "Ø70mm cut-out, 856lm, 10° beam, 4000K, CRI90+",
        "codes": ["L01172","L01173","L01174","L01175","L01180","L01181","L01182","L01183"],
        "prompt": (
            "Wide-angle professional architectural photograph, XAL/iGuzzini editorial quality. "
            "A contemporary art museum gallery with 70mm recessed ceiling downlights. "
            "The 9W fixtures produce ultra-narrow 10-degree beams of neutral 4000K light that create distinct "
            "focused circles of illumination on individual artworks hung on white plaster walls. "
            "You can clearly see the narrow beam cone projecting from ceiling to artwork, with the areas between paintings "
            "in relative shadow creating dramatic contrast. CRI 90+ renders the painting colors perfectly. "
            "Polished concrete floor reflects the beam pools subtly. Very high 5-meter ceiling. "
            "A bronze sculpture on a white pedestal receives its own dedicated spotlight. "
            "Bright, clean, contemporary museum aesthetic. Wide-angle shot capturing the full gallery perspective. "
            "Architectural photography, natural tones, no color filter."
        )
    },
    {
        "slug": "callejon_10w_hospitality_corridor",
        "power": "10W",
        "desc": "Ø45mm deep-recessed, 697lm, 25° beam, 3000K",
        "codes": ["L01134","L01135","L01136","L01137","L01138","L01139","L01140","L01141","L01142","L01143","L01164","L01165","L01166","L01167"],
        "prompt": (
            "Wide-angle professional architectural photograph, Delta Light residential/hospitality style. "
            "A luxury boutique hotel corridor with deep-recessed 45mm ceiling downlights creating an elegant rhythm. "
            "The 10W fixtures are deeply set into the ceiling, showing clean minimal apertures. "
            "Warm 3000K light at 697 lumens creates overlapping pools of warm white light along the corridor floor "
            "and subtly washes the textured linen-covered walls. "
            "Natural oak timber floor, dark bronze door handles, soft neutral palette. "
            "The 25-degree beam creates medium-width pools that overlap to provide comfortable, even walking-level illumination. "
            "Bright enough to see the full architectural detail — not a dark moody shot. "
            "Eye-level perspective shot showing the full corridor depth. "
            "Professional architectural photography, warm but balanced exposure."
        )
    },
    {
        "slug": "callejon_14w_fine_dining",
        "power": "14W",
        "desc": "Ø82mm cut-out, 1019lm, 24° beam, 2700K, CRI90+",
        "codes": ["L01184","L01185","L01186"],
        "prompt": (
            "Wide-angle professional architectural interior photograph, iGuzzini project reference style. "
            "An elegant fine-dining restaurant with 82mm ceiling recessed downlights. "
            "Each 14W fixture with 24-degree beam creates a distinct warm 2700K pool of light centered on each dining table. "
            "1019 lumens provides comfortable reading light on menus and shows food colors beautifully with CRI 90+. "
            "You can see the beam cone pattern where light meets the white tablecloth surface. "
            "Natural stone accent wall receives gentle light spill creating a wall-grazing texture effect. "
            "Oak timber flooring, leather upholstered chairs, white linen tables. "
            "The ceiling is light-colored with clean minimal round apertures visible. "
            "Bright balanced exposure showing the full restaurant interior from a guest's perspective. "
            "Professional architectural photography, wide-angle, warm natural tones."
        )
    },
]

async def generate_batch(prompts_batch):
    results = {}
    for item in prompts_batch:
        slug = item["slug"]
        power = item["power"]
        print(f"\n  Generating: {slug} ({power} — {item['desc']})...")
        try:
            chat = LlmChat(
                api_key=EMERGENT_KEY,
                session_id=f"callejon-{uuid.uuid4().hex[:8]}",
                system_message="You are a professional architectural photographer specializing in interior lighting design photography."
            )
            chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])

            msg = UserMessage(text=item["prompt"])
            text, images = await chat.send_message_multimodal_response(msg)

            if images and len(images) > 0:
                img_data = base64.b64decode(images[0]['data'])
                filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
                with open(filepath, "wb") as f:
                    f.write(img_data)
                results[slug] = {
                    "path": f"/product-images/application/{slug}.png",
                    "codes": item["codes"],
                    "size": len(img_data)
                }
                print(f"    Saved: {filepath} ({len(img_data)} bytes)")
            else:
                print(f"    WARNING: No image returned")
                if text:
                    print(f"    Text: {text[:200]}")
        except Exception as e:
            print(f"    ERROR: {e}")
    return results


async def main():
    print("=" * 60)
    print("CALLEJON Application Images — iGuzzini/DeltaLight/XAL Style")
    print("=" * 60)

    # Generate first batch (4 images)
    results = await generate_batch(PROMPTS)

    print(f"\n{'='*60}")
    print(f"Generated {len(results)} images")
    for slug, info in results.items():
        print(f"  {slug}: {info['path']} ({info['size']} bytes) -> {len(info['codes'])} products")
    return results

asyncio.run(main())
