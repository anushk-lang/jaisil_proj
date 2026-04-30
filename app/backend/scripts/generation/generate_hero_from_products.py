"""
Generate installation/application hero images from actual product photos.
Uses OpenAI gpt-image-1 edit endpoint to place real product images in context.
"""
import asyncio
import os
import base64
import httpx
from pathlib import Path
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv('/app/backend/.env')

OUTPUT_DIR = Path('/app/frontend/public/system-images')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', "https://flipbook-gallery-1.preview.emergentagent.com")

client = AsyncOpenAI(api_key=os.environ['OPENAI_API_KEY'])

# System type descriptions for context-aware prompts
SYSTEM_CONTEXT = {
    'magnetic': 'magnetic track lighting system with fixtures magnetically attached to a ceiling-mounted track rail',
    'modular': 'modular decorative lighting system with interchangeable design elements',
    'profile': 'LED aluminum profile extrusion system for linear architectural lighting',
}

SYSTEM_TYPE_MAP = {
    'OMNIA': 'magnetic', 'ILUME-DIM': 'magnetic', 'CURVED MAGNETO': 'magnetic',
    'SLIMPSY': 'magnetic', 'TAZYIN': 'magnetic', 'ECOMAX': 'magnetic',
    'MAGNETIC': 'magnetic', 'MAGNETO': 'magnetic', 'MAGNETO COMBO': 'magnetic',
    'BLEED': 'magnetic', 'NARROW': 'magnetic', 'BASEUS': 'magnetic',
    'MARHET-48V': 'magnetic', 'ARRAY': 'magnetic', 'ARRAY-DIM': 'magnetic',
    'WISMAR': 'magnetic', 'LITHGOW': 'magnetic', 'LARKHALL': 'magnetic',
    'SILGO': 'magnetic', 'SLOTT': 'magnetic', 'IPSWICH': 'magnetic',
    'HYBEC': 'magnetic', 'LOOP': 'magnetic',
    'MODULAR-EVO': 'modular', 'BRAID': 'modular',
    'LUMISYS': 'profile', 'LINEAR LIGHT': 'profile', 'LINEAR TRUNKING': 'profile',
    'HILINK': 'profile', 'TRACK ACCESSORIES': 'profile',
}

APPLICATION_SCENES = {
    'magnetic': [
        'installed on a white ceiling in a high-end retail boutique illuminating merchandise',
        'in a modern art gallery illuminating paintings on white walls',
        'in a luxury hotel lobby creating warm ambient atmosphere',
        'in a premium restaurant illuminating dining tables',
        'in a contemporary office providing task and accent lighting',
    ],
    'modular': [
        'as a stunning decorative ceiling installation in a luxury hotel atrium',
        'creating artistic lighting patterns in a modern residential living space',
    ],
    'profile': [
        'recessed into a modern ceiling creating continuous lines of light',
        'as suspended linear lighting in a contemporary office corridor',
    ],
}


async def get_product_image_url(family_name: str) -> str:
    """Get the first product image URL for a family from the API."""
    async with httpx.AsyncClient() as http:
        resp = await http.get(
            f"{BACKEND_URL}/api/systems/families/{family_name.lower()}",
            timeout=30
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        # Find first component with an image
        for comp in data.get('components', []):
            for opt in comp.get('options', []):
                if opt.get('image'):
                    return opt['image']
    return None


async def download_image(image_path: str) -> bytes:
    """Download product image from the server."""
    url = f"{BACKEND_URL}{image_path}" if image_path.startswith('/') else image_path
    async with httpx.AsyncClient() as http:
        resp = await http.get(url, timeout=30)
        if resp.status_code == 200:
            return resp.content
    return None


async def generate_hero_image(family_name: str, product_image_bytes: bytes, scene_idx: int = 0):
    """Generate an installation scene using the product image as reference."""
    slug = family_name.lower().replace(' ', '-').replace('/', '-')
    output_path = OUTPUT_DIR / f"{slug}.png"

    sys_type = SYSTEM_TYPE_MAP.get(family_name, 'magnetic')
    sys_context = SYSTEM_CONTEXT[sys_type]
    scenes = APPLICATION_SCENES[sys_type]
    scene = scenes[scene_idx % len(scenes)]

    prompt = (
        f"Create a professional architectural photograph showing this exact lighting product "
        f"as a {sys_context}, {scene}. "
        f"The image should look like a real high-end interior design magazine photograph. "
        f"Warm ambient lighting, realistic shadows and reflections, premium interior finishes. "
        f"The lighting fixture should be the hero of the image, clearly visible and properly installed."
    )

    try:
        result = await client.images.edit(
            model="dall-e-2",
            image=product_image_bytes,
            prompt=prompt,
            size="1024x1024",
        )

        if result.data and len(result.data) > 0:
            image_b64 = result.data[0].b64_json
            image_bytes = base64.b64decode(image_b64)
            with open(output_path, 'wb') as f:
                f.write(image_bytes)
            print(f"  OK   {family_name} → {slug}.png ({len(image_bytes)//1024}KB)")
            return str(output_path)
        else:
            print(f"  FAIL {family_name} — no image returned")
    except Exception as e:
        print(f"  ERR  {family_name} — {e}")
    return None


async def main():
    print("=== Generating product-based hero images ===\n")

    families = list(SYSTEM_TYPE_MAP.keys())
    success = 0
    failed = 0

    for i, family in enumerate(families):
        slug = family.lower().replace(' ', '-').replace('/', '-')
        output = OUTPUT_DIR / f"{slug}.png"

        # Get product image
        img_path = await get_product_image_url(family)
        if not img_path:
            print(f"  SKIP {family} — no product image found in API")
            continue

        img_bytes = await download_image(img_path)
        if not img_bytes:
            print(f"  SKIP {family} — failed to download {img_path}")
            continue

        result = await generate_hero_image(family, img_bytes, i)
        if result:
            success += 1
        else:
            failed += 1

    print(f"\nDone: {success} generated, {failed} failed")


if __name__ == '__main__':
    asyncio.run(main())
