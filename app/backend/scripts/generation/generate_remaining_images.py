"""Generate remaining system family images."""
import asyncio, os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

OUTPUT_DIR = Path('/app/frontend/public/system-images')
API_KEY = os.environ.get('EMERGENT_LLM_KEY')

REMAINING = {
    'BLEED-TR': 'Professional architectural photograph of a recessed linear magnetic track light system in a modern art gallery, continuous thin line of LED light recessed into ceiling track creating clean linear illumination, white gallery walls with artwork',
    'LITHGOW-DIM': 'Professional architectural photograph of dimmable magnetic pendant lights in an upscale wine bar, warm dimmed pendants hanging from magnetic ceiling tracks over counter seating, intimate evening atmosphere with warm tones',
    'MAGNETO COMBO': 'Professional architectural photograph of a combination magnetic track system with both pendant and spot fixtures in a luxury boutique hotel lobby, mixed fixture types on sleek magnetic track, warm inviting atmosphere',
    'TRESCO': 'Professional architectural photograph of IP20 magnetic spot light fixtures in a contemporary jewelry display, focused accent lighting from small magnetic spots highlighting precious items under glass, dark upscale retail environment',
    'TUBE': 'Professional architectural photograph of cylindrical magnetic track fixtures in a modern workspace, tube-shaped LED fixtures magnetically mounted on ceiling track providing focused task lighting, clean office design',
    'REFLECTOR': 'Professional architectural photograph showing precision reflector components for track lighting, close-up of aluminum reflectors creating controlled beam patterns in an architectural showroom, technical product beauty shot',
    'HANGING': 'Professional architectural photograph of suspended magnetic track hanging accessories in a double-height atrium, cables and rods suspending magnetic tracks from high ceiling, grand architectural space',
    'SAND': 'Professional architectural photograph of modular magnetic lighting accessories in a minimalist display, matte black modular components assembled on a magnetic track in a contemporary space',
    'LIGHT FIXTURE': 'Professional architectural photograph of magnetic track light fixtures in a modern residential living room, sleek fixtures on ceiling track providing ambient and accent lighting, warm domestic setting',
    'ACESSORIES': 'Professional product photograph of magnetic track system accessories laid out on a clean surface, connectors, power feeds, end caps and mounting brackets for magnetic track lighting, organized product catalog style',
    'MAGNETIC SHELF LIGHT ACCESSORIES': 'Professional architectural photograph of magnetic shelf lighting in a luxury retail display cabinet, thin magnetic LED strips illuminating glass shelving from above, premium merchandise display',
}

async def main():
    gen = OpenAIImageGeneration(api_key=API_KEY)
    for name, prompt in REMAINING.items():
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
                print(f"OK   {name} → {slug}.png")
            else:
                print(f"FAIL {name}")
        except Exception as e:
            print(f"ERR  {name}: {e}")

asyncio.run(main())
