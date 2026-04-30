"""
Batch generate installation hero images from actual product photos.
Uses OpenAI Responses API with gpt-4.1 + image_generation tool.
Downloads the LUMINAIRE image from each family and generates a realistic installation scene.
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
BACKEND_URL = "https://flipbook-gallery-1.preview.emergentagent.com"
client = AsyncOpenAI(api_key=os.environ['OPENAI_API_KEY'])

FAMILIES = {
    # Magnetic
    'OMNIA': 'magnetic', 'ILUME-DIM': 'magnetic', 'CURVED MAGNETO': 'magnetic',
    'SLIMPSY': 'magnetic', 'TAZYIN': 'magnetic', 'ECOMAX': 'magnetic',
    'MAGNETIC': 'magnetic', 'MAGNETO': 'magnetic', 'MAGNETO COMBO': 'magnetic',
    'BLEED': 'magnetic', 'NARROW': 'magnetic', 'BASEUS': 'magnetic',
    'MARHET-48V': 'magnetic', 'ARRAY': 'magnetic', 'ARRAY-DIM': 'magnetic',
    'WISMAR': 'magnetic', 'LITHGOW': 'magnetic', 'LARKHALL': 'magnetic',
    'SILGO': 'magnetic', 'SLOTT': 'magnetic', 'IPSWICH': 'magnetic',
    'HYBEC': 'magnetic', 'LOOP': 'magnetic',
    # Modular
    'MODULAR-EVO': 'modular', 'BRAID': 'modular',
    # Profile
    'LUMISYS': 'profile', 'LINEAR LIGHT': 'profile', 'LINEAR TRUNKING': 'profile',
    'HILINK': 'profile', 'TRACK ACCESSORIES': 'profile',
}

SCENE_PROMPTS = {
    'magnetic': "Take this magnetic track lighting fixture and create a professional architectural photograph showing it installed on a ceiling in a high-end retail environment. Show the exact same lighting fixture properly mounted on a sleek black magnetic track rail attached to a white ceiling. Warm focused lighting beams illuminating premium merchandise displays below. The fixture should be the hero, clearly visible and properly mounted. Photorealistic, high-end interior design magazine quality photography.",
    'modular': "Take this modular lighting component and create a professional architectural photograph showing it as part of a stunning decorative ceiling installation in a luxury hotel lobby. Show the exact same product properly assembled as part of a beautiful modular lighting arrangement. Warm ambient glow, premium interior finishes. Photorealistic architectural photography.",
    'profile': "Take this LED aluminum profile lighting and create a professional architectural photograph showing it installed in a modern office or commercial corridor. Show the exact same profile fixture properly recessed into a ceiling, creating clean continuous lines of light. Contemporary minimal interior. Photorealistic architectural photography.",
}


async def get_luminaire_image(family_name):
    """Get the FIRST luminaire (not accessory) image URL from the API."""
    slug = family_name.lower().replace(' ', '-')
    async with httpx.AsyncClient(timeout=30) as http:
        try:
            resp = await http.get(f"{BACKEND_URL}/api/systems/families/{slug}")
            if resp.status_code != 200:
                return None
            data = resp.json()
            # Priority: fixtures first, then drivers, then accessories
            for comp_type in ['fixtures', 'tracks', 'drivers', 'accessories', 'connectors']:
                comp = next((c for c in data.get('components', []) if c['component_type'] == comp_type), None)
                if comp:
                    for opt in comp.get('options', []):
                        if opt.get('image'):
                            return opt['image']
        except Exception:
            pass
    return None


async def download_image(image_path):
    """Download product image and return bytes + detected mime type."""
    url = f"{BACKEND_URL}{image_path}" if image_path.startswith('/') else image_path
    async with httpx.AsyncClient(timeout=30) as http:
        resp = await http.get(url)
        if resp.status_code == 200:
            # Detect mime type from extension
            ext = image_path.rsplit('.', 1)[-1].lower()
            mime = {'gif': 'image/gif', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png', 'webp': 'image/webp'}.get(ext, 'image/png')
            return resp.content, mime
    return None, None


async def generate_hero(family_name, img_bytes, mime_type, sys_type):
    """Generate installation scene from product image."""
    slug = family_name.lower().replace(' ', '-').replace('/', '-')
    output_path = OUTPUT_DIR / f"{slug}.png"
    
    b64 = base64.b64encode(img_bytes).decode()
    prompt = SCENE_PROMPTS.get(sys_type, SCENE_PROMPTS['magnetic'])
    
    try:
        response = await client.responses.create(
            model="gpt-4.1",
            input=[{
                "role": "user",
                "content": [
                    {"type": "input_text", "text": prompt},
                    {"type": "input_image", "image_url": f"data:{mime_type};base64,{b64}"},
                ],
            }],
            tools=[{"type": "image_generation", "quality": "high"}],
        )
        
        for output in response.output:
            if output.type == "image_generation_call":
                img_data = base64.b64decode(output.result)
                with open(output_path, 'wb') as f:
                    f.write(img_data)
                print(f"  OK   {family_name:25s} → {slug}.png ({len(img_data)//1024}KB)")
                return True
        
        print(f"  FAIL {family_name:25s} — no image in response")
    except Exception as e:
        print(f"  ERR  {family_name:25s} — {e}")
    return False


async def main():
    print(f"Generating product-based hero images\n")
    success = 0
    skipped = 0
    failed = 0
    
    for family_name, sys_type in FAMILIES.items():
        slug = family_name.lower().replace(' ', '-').replace('/', '-')
        if (OUTPUT_DIR / f"{slug}.png").exists():
            print(f"  SKIP {family_name:25s} — already exists")
            skipped += 1
            continue
        
        img_path = await get_luminaire_image(family_name)
        if not img_path:
            print(f"  SKIP {family_name:25s} — no product image")
            skipped += 1
            continue
        
        img_bytes, mime = await download_image(img_path)
        if not img_bytes:
            print(f"  SKIP {family_name:25s} — download failed")
            skipped += 1
            continue
        
        print(f"  GEN  {family_name:25s} (from {img_path})")
        if await generate_hero(family_name, img_bytes, mime, sys_type):
            success += 1
        else:
            failed += 1
    
    print(f"\nDone: {success} generated, {skipped} skipped, {failed} failed")
    print(f"Total images: {len(list(OUTPUT_DIR.glob('*.png')))}")


if __name__ == '__main__':
    asyncio.run(main())
