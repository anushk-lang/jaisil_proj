"""
Generate installation hero images with product-specific prompts.
Uses emergentintegrations with EMERGENT_LLM_KEY and gpt-image-1.
Builds prompts from actual product descriptions for each family.
"""
import asyncio
import os
import httpx
from pathlib import Path
from dotenv import load_dotenv

load_dotenv('/app/backend/.env')

from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

OUTPUT_DIR = Path('/app/frontend/public/system-images')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
API_KEY = os.environ.get('EMERGENT_LLM_KEY')
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')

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


async def get_product_descriptions(family_name: str) -> dict:
    """Get product names/descriptions from the API to build accurate prompts."""
    async with httpx.AsyncClient(timeout=30) as http:
        try:
            resp = await http.get(f"{BACKEND_URL}/api/systems/families/{family_name.lower()}")
            if resp.status_code != 200:
                return {'fixtures': [], 'descriptions': []}
            data = resp.json()
            result = {'fixtures': [], 'descriptions': []}
            for comp in data.get('components', []):
                for opt in comp.get('options', []):
                    name = opt.get('name', '')
                    if name:
                        result['descriptions'].append(name)
                    if comp['component_type'] == 'fixtures':
                        result['fixtures'].append(name)
            return result
        except Exception:
            return {'fixtures': [], 'descriptions': []}


def build_product_prompt(family_name: str, product_info: dict) -> str:
    """Build a highly specific prompt based on real product data."""
    sys_type = SYSTEM_TYPE_MAP.get(family_name, 'magnetic')
    
    # Extract product type hints from descriptions
    descs = ' '.join(product_info.get('fixtures', product_info.get('descriptions', [])))[:500].upper()
    
    # Detect product form factor
    form_hints = []
    if 'SPOT' in descs or 'SPOTL' in descs:
        form_hints.append('adjustable spotlights')
    if 'LINEAR' in descs or 'LINE' in descs:
        form_hints.append('linear LED light bars')
    if 'PENDANT' in descs or 'PEND' in descs:
        form_hints.append('pendant fixtures hanging from track')
    if 'DOWN' in descs or 'DOWNL' in descs:
        form_hints.append('recessed downlights')
    if 'COMBO' in descs:
        form_hints.append('combination spot and linear fixtures')
    if 'SHELF' in descs:
        form_hints.append('shelf-mounted LED accent lights')
    if 'BRAID' in descs or 'BRAIDED' in descs:
        form_hints.append('braided wire decorative pendants')
    if 'CANOPY' in descs:
        form_hints.append('ceiling canopy with integrated driver')
    if 'PROFILE' in descs or 'EXTRUSION' in descs:
        form_hints.append('aluminum LED profile channels')
    if 'TRUNKING' in descs:
        form_hints.append('linear trunking rails')
    if 'CURVED' in descs or 'CURVE' in descs:
        form_hints.append('curved track following architectural curves')
    if 'GRILLE' in descs or 'GRID' in descs:
        form_hints.append('modular grid-mounted fixtures')
    if 'FLOOD' in descs:
        form_hints.append('flood light panels')
    
    if not form_hints:
        if sys_type == 'magnetic':
            form_hints.append('magnetic track spotlights and linear modules')
        elif sys_type == 'modular':
            form_hints.append('modular decorative lighting elements')
        else:
            form_hints.append('aluminum LED profile linear lights')
    
    fixture_desc = ' and '.join(form_hints[:3])
    
    # Scene context
    scenes = {
        'magnetic': 'in a high-end retail boutique with warm lighting illuminating premium merchandise displays',
        'modular': 'as a dramatic decorative ceiling installation in a luxury hotel lobby with warm ambient glow',
        'profile': 'creating continuous lines of architectural light in a modern corporate office corridor',
    }
    scene = scenes.get(sys_type, scenes['magnetic'])
    
    return (
        f"Professional architectural interior photograph of {family_name} lighting system: "
        f"{fixture_desc} installed {scene}. "
        f"The lighting fixtures are the hero of the image, clearly visible and properly mounted. "
        f"Shot with a wide angle lens, natural perspective, realistic shadows and warm light spill. "
        f"High-end interior design magazine quality photography. Photorealistic, no illustrations."
    )


async def generate_image(family_name: str, prompt: str):
    """Generate and save one image."""
    slug = family_name.lower().replace(' ', '-').replace('/', '-')
    output_path = OUTPUT_DIR / f"{slug}.png"
    
    if output_path.exists():
        print(f"  SKIP {family_name} — exists")
        return True
    
    try:
        gen = OpenAIImageGeneration(api_key=API_KEY)
        images = await gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1,
        )
        if images and len(images) > 0:
            with open(output_path, 'wb') as f:
                f.write(images[0])
            print(f"  OK   {family_name} → {slug}.png ({len(images[0])//1024}KB)")
            return True
        else:
            print(f"  FAIL {family_name}")
    except Exception as e:
        print(f"  ERR  {family_name} — {e}")
    return False


async def main():
    print(f"Generating product-based hero images to {OUTPUT_DIR}")
    families = list(SYSTEM_TYPE_MAP.keys())
    print(f"Total families: {len(families)}\n")
    
    success = 0
    for family in families:
        slug = family.lower().replace(' ', '-').replace('/', '-')
        if (OUTPUT_DIR / f"{slug}.png").exists():
            print(f"  SKIP {family} — already exists")
            success += 1
            continue
        
        info = await get_product_descriptions(family)
        prompt = build_product_prompt(family, info)
        print(f"  Generating {family}...")
        print(f"    Prompt: {prompt[:120]}...")
        
        if await generate_image(family, prompt):
            success += 1
    
    print(f"\nDone: {success}/{len(families)} total")


if __name__ == '__main__':
    asyncio.run(main())
