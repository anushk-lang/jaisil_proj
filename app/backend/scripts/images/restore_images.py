"""Restore missing system images using emergentintegrations text-to-image."""
import asyncio, os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

OUTPUT_DIR = Path('/app/frontend/public/system-images')
API_KEY = os.environ.get('EMERGENT_LLM_KEY')

PROMPTS = {
    'CURVED MAGNETO': 'Professional architectural photograph of a curved magnetic track lighting system following the organic curve of a modern museum ceiling, pendant and spot LED fixtures magnetically attached along the curved track, dramatic lighting on art installations below, contemporary gallery space',
    'MAGNETO COMBO': 'Professional architectural photograph of a combination magnetic track system with both pendant and spot fixtures in a luxury boutique hotel lobby, mixed fixture types on sleek magnetic track, warm inviting atmosphere',
    'ARRAY': 'Professional architectural photograph of magnetic track array lighting in a photography studio, powerful adjustable magnetic fixtures on overhead tracks providing controlled illumination, creative workspace',
    'ARRAY-DIM': 'Professional architectural photograph of an array of dimmable magnetic track lights in a modern conference room, linear arrays of LED fixtures providing layered illumination, glass and wood corporate interior',
    'WISMAR': 'Professional architectural photograph of magnetic track lighting in a modern library reading room, multiple tracks with adjustable warm spots illuminating reading desks and bookshelves, scholarly atmosphere',
    'LITHGOW': 'Professional architectural photograph of magnetic track pendant lights in a modern cafe, decorative magnetic pendants hanging from ceiling tracks over counter and seating area, cozy warm lighting',
    'LARKHALL': 'Professional architectural photograph of magnetic track lighting in a luxury wine cellar, warm magnetic spotlights highlighting wine racks and stone walls, atmospheric amber lighting in an arched basement space',
    'SILGO': 'Professional architectural photograph of magnetic shelf accent lights in a luxury cosmetics store, delicate magnetic LED accents on glass shelving illuminating beauty products, clean bright retail environment',
    'SLOTT': 'Professional architectural photograph of a slot-mounted magnetic track system in a designer showroom, recessed slot tracks with interchangeable magnetic fixtures, high ceiling contemporary space',
    'IPSWICH': 'Professional architectural photograph of magnetic track lighting in an architectural firm office, adjustable fixtures illuminating drafting tables and model displays, creative professional workspace',
    'HYBEC': 'Professional architectural photograph of compact magnetic track lights in a modern bathroom vanity area, small magnetic fixtures providing crisp even illumination, sleek contemporary bathroom interior',
    'LOOP': 'Professional architectural photograph of a circular magnetic track lighting system, ring-shaped magnetic track with adjustable spots creating dynamic lighting in a modern reception area',
    'MODULAR-EVO': 'Professional architectural photograph of a modular evolution lighting grid system on a white ceiling, geometric interlocking light panels forming customizable patterns in a modern corporate atrium',
    'BRAID': 'Professional architectural photograph of a decorative modular braided lighting system, interconnected geometric braided light modules creating a stunning ceiling installation in a grand hotel ballroom',
    'LUMISYS': 'Professional architectural photograph of LED aluminum profile lighting, multiple sleek silver aluminum channels with integrated LED strips creating continuous lines of light recessed into a modern ceiling',
    'LINEAR LIGHT': 'Professional architectural photograph of suspended linear LED light fixtures in a modern office corridor, long continuous light lines creating rhythm and direction, clean contemporary commercial interior',
    'LINEAR TRUNKING': 'Professional architectural photograph of a linear trunking lighting system in a supermarket aisle, continuous overhead trunking with integrated LED modules providing uniform bright illumination',
    'HILINK': 'Professional architectural photograph of a high-link linear trunking system in a warehouse, industrial overhead linear light fixtures connected in series, functional commercial lighting',
    'TRACK ACCESSORIES': 'Professional architectural photograph of track lighting accessories and connectors displayed on a workbench, precision-engineered L-joints T-connectors and end caps for lighting tracks',
}

async def main():
    gen = OpenAIImageGeneration(api_key=API_KEY)
    for name, prompt in PROMPTS.items():
        slug = name.lower().replace(' ', '-').replace('/', '-')
        path = OUTPUT_DIR / f"{slug}.png"
        if path.exists():
            print(f"SKIP {name}")
            continue
        try:
            images = await gen.generate_images(prompt=prompt, model="gpt-image-1", number_of_images=1)
            if images:
                with open(path, 'wb') as f:
                    f.write(images[0])
                print(f"OK   {name}")
            else:
                print(f"FAIL {name}")
        except Exception as e:
            print(f"ERR  {name}: {e}")

asyncio.run(main())
