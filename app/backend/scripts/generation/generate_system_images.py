"""
Generate AI application images for system families using OpenAI GPT Image 1.
Run: python3 generate_system_images.py
Images are saved to /app/frontend/public/system-images/
"""
import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv('/app/backend/.env')

from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

OUTPUT_DIR = Path('/app/frontend/public/system-images')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.environ.get('EMERGENT_LLM_KEY') or os.environ.get('OPENAI_API_KEY')

# Family → prompt mapping: architectural lighting application images
FAMILY_PROMPTS = {
    # === MAGNETIC SYSTEMS ===
    'OMNIA': 'Professional architectural photograph of a modern magnetic track lighting system installed on a white ceiling in a high-end retail boutique, multiple adjustable LED spotlights attached to a sleek black recessed magnetic track, warm lighting illuminating merchandise displays, minimalist interior, soft shadows, editorial lighting photography style',
    'CURVED MAGNETO': 'Professional architectural photograph of a curved magnetic track lighting system following the organic curve of a modern museum ceiling, pendant and spot LED fixtures magnetically attached along the curved track, dramatic lighting on art installations below, contemporary gallery space, warm ambient light',
    'ILUME-DIM': 'Professional architectural photograph of a dimmable magnetic track lighting system in a luxury hotel lobby, sleek recessed track with multiple dimmed warm LED fixtures creating an intimate atmosphere, polished marble surfaces reflecting soft light, premium hospitality interior',
    'SLIMPSY': 'Professional architectural photograph of an ultra-slim magnetic track lighting system in a minimalist white art gallery, thin profile recessed track barely visible in ceiling with delicate spot lights highlighting paintings on white walls, clean geometric space',
    'MAGNETIC': 'Professional architectural photograph of a magnetic track lighting system in a modern open-plan office, multiple track segments with adjustable spot and linear fixtures, functional yet elegant workspace illumination, contemporary commercial interior',
    'TAZYIN': 'Professional architectural photograph of a magnetic track lighting system in a premium fashion retail store, accent lighting from magnetic track spots highlighting clothing displays and mannequins, dark elegant interior with warm focused beams',
    'MAGNETO': 'Professional architectural photograph of a magnetic pendant and downlight system in a high-end restaurant, multiple pendant fixtures hanging from recessed magnetic track creating pools of warm light over dining tables, intimate evening atmosphere',
    'ARRAY-DIM': 'Professional architectural photograph of an array of dimmable magnetic track lights in a modern conference room, linear arrays of LED fixtures providing layered illumination, glass and wood corporate interior, controlled warm lighting',
    'ECOMAX': 'Professional architectural photograph of magnetic shelf lighting in a premium bookstore, ultra-thin magnetic LED strips illuminating book shelves from above, warm reading atmosphere, wooden shelving with soft accent lighting',
    'BLEED': 'Professional architectural photograph of linear magnetic track lighting in a contemporary living space, seamless linear LED modules creating continuous lines of light along ceiling tracks, residential luxury interior with clean lines',
    'NARROW': 'Professional architectural photograph of narrow-beam magnetic track spotlights in a jewelry store, tight focused beams from magnetic fixtures creating dramatic sparkle on display cases, dark luxurious retail environment',
    'BASEUS': 'Professional architectural photograph of a combination magnetic track lighting system in a modern loft apartment, mix of spot and linear magnetic fixtures on exposed ceiling track, industrial-chic residential interior with warm light',
    'SLOTT': 'Professional architectural photograph of a slot-mounted magnetic track system in a designer showroom, recessed slot tracks with interchangeable magnetic fixtures, high ceiling contemporary space with artistic lighting',
    'MARHET-48V': 'Professional architectural photograph of a 48V magnetic track system in a modern kitchen, low-voltage magnetic track with pendant and spot fixtures over a kitchen island, warm domestic atmosphere with premium finishes',
    'LOOP': 'Professional architectural photograph of a circular magnetic track lighting system, ring-shaped magnetic track with adjustable spots creating dynamic lighting in a modern reception area, architectural curved forms',
    'LARKHALL': 'Professional architectural photograph of magnetic track lighting in a luxury wine cellar, warm magnetic spotlights highlighting wine racks and stone walls, atmospheric amber lighting in an arched basement space',
    'WISMAR': 'Professional architectural photograph of magnetic track lighting in a modern library reading room, multiple tracks with adjustable warm spots illuminating reading desks and bookshelves, scholarly atmosphere',
    'LITHGOW': 'Professional architectural photograph of magnetic track pendant lights in a modern cafe, decorative magnetic pendants hanging from ceiling tracks over counter and seating area, cozy warm lighting',
    'ARRAY': 'Professional architectural photograph of magnetic track array lighting in a photography studio, powerful adjustable magnetic fixtures on overhead tracks providing controlled illumination, creative workspace',
    'SILGO': 'Professional architectural photograph of magnetic shelf accent lights in a luxury cosmetics store, delicate magnetic LED accents on glass shelving illuminating beauty products, clean bright retail environment',
    'HYBEC': 'Professional architectural photograph of compact magnetic track lights in a modern bathroom vanity area, small magnetic fixtures providing crisp even illumination, sleek contemporary bathroom interior',
    'IPSWICH': 'Professional architectural photograph of magnetic track lighting in an architectural firm office, adjustable fixtures illuminating drafting tables and model displays, creative professional workspace',
    # === MODULAR SYSTEMS ===
    'BRAID': 'Professional architectural photograph of a decorative modular braided lighting system, interconnected geometric braided light modules creating a stunning ceiling installation in a grand hotel ballroom, artistic modular design',
    'MODULAR-EVO': 'Professional architectural photograph of a modular evolution lighting grid system on a white ceiling, geometric interlocking light panels forming customizable patterns in a modern corporate atrium, clean and futuristic',
    'TASK LIGHT FIXTURE': 'Professional architectural photograph of modular task lighting fixtures in a design studio workspace, adjustable desk-mounted and stem task lights providing focused illumination for creative work',
    # === PROFILE SYSTEMS ===
    'LUMISYS': 'Professional architectural photograph of LED aluminum profile lighting, multiple sleek silver aluminum channels with integrated LED strips creating continuous lines of light recessed into a modern ceiling, architectural linear lighting detail',
    'LINEAR LIGHT': 'Professional architectural photograph of suspended linear LED light fixtures in a modern office corridor, long continuous light lines creating rhythm and direction, clean contemporary commercial interior',
    'LINEAR TRUNKING': 'Professional architectural photograph of a linear trunking lighting system in a supermarket aisle, continuous overhead trunking with integrated LED modules providing uniform bright illumination, commercial retail environment',
    'HILINK': 'Professional architectural photograph of a high-link linear trunking system in a warehouse, industrial overhead linear light fixtures connected in series, functional commercial lighting in a large open space',
    'TRACK ACCESSORIES': 'Professional architectural photograph of track lighting accessories and connectors displayed on a workbench, precision-engineered L-joints, T-connectors, and end caps for lighting tracks, product detail shot',
    'LUMITRONIX': 'Professional architectural photograph of LED driver and control modules for linear lighting systems, electronic components neatly installed in a ceiling void, technical infrastructure detail',
}


async def generate_image(family_name: str, prompt: str):
    """Generate and save one image for a family."""
    slug = family_name.lower().replace(' ', '-').replace('/', '-')
    output_path = OUTPUT_DIR / f"{slug}.png"
    
    if output_path.exists():
        print(f"  SKIP {family_name} — already exists")
        return str(output_path)
    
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
            print(f"  OK   {family_name} → {output_path.name}")
            return str(output_path)
        else:
            print(f"  FAIL {family_name} — no image returned")
            return None
    except Exception as e:
        print(f"  ERR  {family_name} — {e}")
        return None


async def main():
    print(f"Generating system family images to {OUTPUT_DIR}")
    print(f"Total families: {len(FAMILY_PROMPTS)}")
    print()
    
    success = 0
    failed = 0
    
    for family_name, prompt in FAMILY_PROMPTS.items():
        result = await generate_image(family_name, prompt)
        if result:
            success += 1
        else:
            failed += 1
    
    print(f"\nDone: {success} generated, {failed} failed")


if __name__ == '__main__':
    asyncio.run(main())
