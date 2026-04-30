"""
Generate AI Product Images for Collection Cards
Uses Gemini Nano Banana to create consistent product photography
"""
import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

# Load environment variables
load_dotenv()

# Collection specifications
COLLECTIONS = {
    'lumi-indoor': {
        'name': 'LUMI INDOOR',
        'prompt': 'Award-winning professional product photography of a modern LED recessed downlight, matte white circular design with visible lens and reflector, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, commercial product shoot style, 8K quality'
    },
    'lumi-outdoor': {
        'name': 'LUMI OUTDOOR',
        'prompt': 'Award-winning professional product photography of an outdoor wall-mounted LED fixture, dark gray weather-resistant finish with visible mounting plate, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, IP65 rated design, 8K quality'
    },
    'lumi-pro': {
        'name': 'LUMI PRO',
        'prompt': 'Award-winning professional product photography of a professional track spotlight with adjustable head, matte black finish with precise optics visible, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, high-end commercial fixture, 8K quality'
    },
    'lumi-retro': {
        'name': 'LUMI RETRO',
        'prompt': 'Award-winning professional product photography of a vintage-style LED retrofit module, compact light engine with metallic finish and modern LED board visible, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, blend of retro housing with modern LED technology, 8K quality'
    },
    'lumi-flex': {
        'name': 'LUMI FLEX',
        'prompt': 'Award-winning professional product photography of a coiled LED flexible strip neon, warm white glow emanating from flexible tube arranged in neat circular coil, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, technical yet elegant showing flexibility, 8K quality'
    },
    'lumi-tronix': {
        'name': 'LUMI TRONIX',
        'prompt': 'Award-winning professional product photography of an LED driver power supply module, black electronic housing with input/output wiring and rating label visible, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, professional electronic component design, 8K quality'
    },
    'lumi-deco': {
        'name': 'LUMI DECO',
        'prompt': 'Award-winning professional product photography of a decorative pendant light fixture, contemporary copper finish with sculptural artistic form, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, design-focused residential lighting, 8K quality'
    },
    'lumi-arc': {
        'name': 'LUMI ARC',
        'prompt': 'Award-winning professional product photography of a linear LED profile architectural accent light, anodized aluminum with clean lines and visible end caps, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, architectural integration fixture, 8K quality'
    },
    'lumi-sys': {
        'name': 'LUMI SYS',
        'prompt': 'Award-winning professional product photography of a smart LED control panel with DALI dimming, white housing with minimal interface display and control buttons visible, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, tech-forward clean interface design, 8K quality'
    },
    'lumi-ville': {
        'name': 'LUMI VILLE',
        'prompt': 'Award-winning professional product photography of a street light pole head urban lighting fixture, industrial gray with mounting arm and protective housing, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, municipal grade robust outdoor design, 8K quality'
    },
    'lumi-brick': {
        'name': 'LUMI BRICK',
        'prompt': 'Award-winning professional product photography of a ground recessed inground uplight, stainless steel bezel with tempered glass and protective grate, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, heavy-duty flush-mount design, 8K quality'
    },
    'lumi-solar': {
        'name': 'LUMI SOLAR',
        'prompt': 'Award-winning professional product photography of a solar LED fixture with integrated panel, black solar cells visible with white compact LED module housing, studio lighting setup with soft shadows on pure white gradient background (white to light gray), 45-degree angle from front-right, ultra high resolution, architectural magazine quality, dramatic yet clean, sharp focus on product details, minimalist composition, eco-tech modern sustainable design, 8K quality'
    }
}

async def generate_collection_image(slug, spec):
    """Generate a single collection image"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found in environment")
    
    print(f"\n{'='*70}")
    print(f"Generating: {spec['name']} ({slug})")
    print(f"{'='*70}")
    
    # Create new chat instance for this image
    chat = LlmChat(
        api_key=api_key,
        session_id=f"collection-{slug}",
        system_message="You are an expert product photographer specialized in creating award-winning lighting product photography."
    )
    
    # Configure for image generation
    chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(modalities=["image", "text"])
    
    # Create message
    msg = UserMessage(text=spec['prompt'])
    
    try:
        # Generate image
        text, images = await chat.send_message_multimodal_response(msg)
        
        if images and len(images) > 0:
            print(f"✓ Image generated successfully")
            
            # Save image
            image_data = images[0]
            image_bytes = base64.b64decode(image_data['data'])
            
            # Save to public directory
            output_dir = '/app/frontend/public/images/collections/ai-generated'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/collection-{slug}.png'
            with open(output_path, 'wb') as f:
                f.write(image_bytes)
            
            print(f"✓ Saved: {output_path}")
            return True
        else:
            print(f"✗ No image generated")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

async def generate_all_images():
    """Generate all collection images"""
    print("\n" + "="*70)
    print("AI COLLECTION IMAGE GENERATION")
    print("Using Gemini Nano Banana Model")
    print("="*70)
    
    results = {}
    
    for slug, spec in COLLECTIONS.items():
        success = await generate_collection_image(slug, spec)
        results[slug] = success
        
        # Small delay between generations
        await asyncio.sleep(2)
    
    # Summary
    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)
    
    successful = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\n✓ Successfully generated: {successful}/{total} images")
    
    if successful < total:
        print("\nFailed images:")
        for slug, success in results.items():
            if not success:
                print(f"  ✗ {slug}")
    
    print(f"\nImages saved to: /app/frontend/public/images/collections/ai-generated/")

if __name__ == "__main__":
    asyncio.run(generate_all_images())
