"""
Generate Dramatic AI Product Images with Glowing Light Elements
Uses OpenAI GPT-Image-1 for highest quality lighting product photography
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

# Enhanced prompts with dramatic lighting and visible glow
COLLECTIONS = {
    'lumi-indoor': {
        'name': 'LUMI INDOOR',
        'prompt': 'Ultra high-end professional product photography of a modern LED recessed downlight spotlight on pure white seamless background, warm white light beam visibly glowing from the center lens creating dramatic illumination, matte white circular housing with precision optics, 45-degree angled view, studio lighting with soft shadows, award-winning architectural magazine quality, 8K resolution, commercial product shoot, sharp focus, light rays visible emanating from LED'
    },
    'lumi-outdoor': {
        'name': 'LUMI OUTDOOR',
        'prompt': 'Ultra high-end professional product photography of an outdoor architectural LED wall light on pure white seamless background, bright warm light beam glowing dramatically upward and downward, dark anthracite gray powder-coated aluminum housing, visible mounting plate, 45-degree angled view, studio lighting with soft shadows, award-winning quality, 8K resolution, IP65 rated fixture with light rays creating dramatic effect'
    },
    'lumi-pro': {
        'name': 'LUMI PRO',
        'prompt': 'Ultra high-end professional product photography of a professional track spotlight on pure white seamless background, intense focused light beam creating dramatic cone of warm white light, matte black housing with adjustable gimbal, visible beam control rings and precision optics, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, theatrical lighting effect with visible light rays'
    },
    'lumi-retro': {
        'name': 'LUMI RETRO',
        'prompt': 'Ultra high-end professional product photography of a vintage-style LED retrofit lamp module on pure white seamless background, warm amber LED filaments visibly glowing in Edison bulb style, brass or copper metallic finish with visible LED board, 45-degree angled view, studio lighting with soft shadows, award-winning quality, 8K resolution, nostalgic warm glow with dramatic lighting effect'
    },
    'lumi-flex': {
        'name': 'LUMI FLEX',
        'prompt': 'Ultra high-end professional product photography of a premium LED flexible strip in elegant coiled arrangement on pure white seamless background, warm white LEDs visibly glowing along the flexible silicone tube creating dramatic linear light effect, perfectly arranged in neat circular coil, visible LED dots creating continuous glow, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, neon-like glow effect'
    },
    'lumi-tronix': {
        'name': 'LUMI TRONIX',
        'prompt': 'Ultra high-end professional product photography of a professional LED driver power supply on pure white seamless background, small LED indicator light glowing green or blue on the black housing, visible input/output wiring harness, technical rating labels visible, 45-degree angled view, studio lighting with soft shadows, award-winning quality, 8K resolution, precision electronic component with status LED glowing'
    },
    'lumi-deco': {
        'name': 'LUMI DECO',
        'prompt': 'Ultra high-end professional product photography of an artistic decorative pendant light fixture on pure white seamless background, warm white LED light source visibly glowing from within elegant geometric shade creating dramatic ambient glow, contemporary copper or gold metallic finish, sculptural design, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, luxury residential lighting with visible warm glow'
    },
    'lumi-arc': {
        'name': 'LUMI ARC',
        'prompt': 'Ultra high-end professional product photography of a linear LED light profile on pure white seamless background, continuous warm white LED strip visibly glowing along the aluminum channel creating dramatic linear light effect, anodized aluminum housing with clean architectural lines, visible end caps, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, architectural accent light with visible LED glow'
    },
    'lumi-sys': {
        'name': 'LUMI SYS',
        'prompt': 'Ultra high-end professional product photography of a smart LED dimmer control panel on pure white seamless background, small LED indicators glowing blue or white on touchscreen interface, modern white housing with minimalist button layout, visible display screen with backlighting, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, tech-forward design with glowing interface elements'
    },
    'lumi-ville': {
        'name': 'LUMI VILLE',
        'prompt': 'Ultra high-end professional product photography of a street light LED module on pure white seamless background, warm white LED array visibly glowing from the rectangular fixture head creating dramatic downward light beam, industrial dark gray powder-coated housing, visible heat sink fins, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, municipal grade outdoor lighting with visible LED glow'
    },
    'lumi-brick': {
        'name': 'LUMI BRICK',
        'prompt': 'Ultra high-end professional product photography of a ground recessed LED uplight on pure white seamless background, bright white light beam dramatically shooting upward from the flush-mounted fixture, stainless steel bezel with thick tempered glass lens, visible LED creating upward light cone, 45-degree angled view, studio lighting, award-winning quality, 8K resolution, architectural ground light with dramatic upward glow'
    },
    'lumi-solar': {
        'name': 'LUMI SOLAR',
        'prompt': 'Ultra high-end professional product photography of a compact solar LED light module on pure white seamless background, small warm white LED visibly glowing beneath the black solar panel, integrated design showing both solar cells and compact LED housing, 45-degree angled view, studio lighting with soft shadows, award-winning quality, 8K resolution, eco-tech sustainable design with visible LED glow'
    }
}

async def generate_dramatic_image(slug, spec):
    """Generate a single dramatic product image with visible light source"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    print(f"\n{'='*70}")
    print(f"Generating: {spec['name']} ({slug})")
    print(f"{'='*70}")
    
    try:
        # Initialize OpenAI image generator
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        # Generate image
        images = await image_gen.generate_images(
            prompt=spec['prompt'],
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            print(f"✓ Image generated successfully")
            
            # Save image
            output_dir = '/app/frontend/public/images/collections/dramatic'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/collection-{slug}.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            print(f"✓ Saved: {output_path}")
            return True
        else:
            print(f"✗ No image generated")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def generate_all_dramatic_images():
    """Generate all collection images with dramatic lighting"""
    print("\n" + "="*70)
    print("DRAMATIC LIGHTING PRODUCT PHOTOGRAPHY GENERATION")
    print("Using OpenAI GPT-Image-1")
    print("="*70)
    
    results = {}
    
    for slug, spec in COLLECTIONS.items():
        success = await generate_dramatic_image(slug, spec)
        results[slug] = success
        
        # Delay between generations to avoid rate limits
        await asyncio.sleep(3)
    
    # Summary
    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)
    
    successful = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\n✓ Successfully generated: {successful}/{total} images")
    print(f"Images saved to: /app/frontend/public/images/collections/dramatic/")

if __name__ == "__main__":
    asyncio.run(generate_all_dramatic_images())
