"""Generate remaining CALLEJON application images (25W, 32W)."""
import asyncio
import os
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

API_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"

PROMPTS = [
    {
        "slug": "callejon_25w_retail_showroom",
        "power_group": "25W",
        "prompt": (
            "Professional architectural interior photograph of a high-end fashion retail store interior. "
            "Medium-large 100mm recessed ceiling downlights with 25W neutral 4000K light and 40-degree wide beams "
            "provide even, bright general illumination across clothing displays and mannequins. 2255 lumens per fixture "
            "provides strong illumination for product visibility. Clean white ceiling grid with evenly spaced recessed "
            "apertures. Polished terrazzo floor reflecting the light. Modern minimalist retail design with wooden display "
            "tables, hanging garments on brass rails. Bright, inviting commercial atmosphere with excellent color rendering."
        )
    },
    {
        "slug": "callejon_32w_commercial_lobby",
        "power_group": "32W",
        "prompt": (
            "Professional architectural interior photograph of a grand modern corporate office lobby with double-height "
            "ceiling approximately 6 meters high. Large 128mm recessed ceiling downlights with 32W neutral 3000K light "
            "and 30-degree beams deliver powerful 3187 lumens each, illuminating a spacious marble-floored reception area. "
            "Large format porcelain tiles, a curved wooden reception desk, green living wall in background. "
            "The high-powered fixtures overcome the tall ceiling height to provide comfortable illumination at floor level. "
            "Morning light supplementing the artificial lighting. Contemporary commercial architecture photography."
        )
    },
]

async def generate():
    gen = OpenAIImageGeneration(api_key=API_KEY)
    for item in PROMPTS:
        slug = item["slug"]
        print(f"\nGenerating: {slug} ({item['power_group']})...")
        try:
            images = await gen.generate_images(prompt=item["prompt"], model="gpt-image-1", number_of_images=1)
            if images:
                path = os.path.join(IMAGE_DIR, f"{slug}.png")
                with open(path, "wb") as f:
                    f.write(images[0])
                print(f"  Saved: {path} ({len(images[0])} bytes)")
        except Exception as e:
            print(f"  ERROR: {e}")

asyncio.run(generate())
print("\nDone!")
