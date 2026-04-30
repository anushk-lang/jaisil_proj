"""
Generate AI images for the 7 missing mounting types
Uses OpenAI GPT-Image-1 for consistent symbolic installation diagrams
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

# Missing mounting type image specifications with dramatic lighting
MISSING_MOUNTING_TYPES = {
    'magnetic-track-mounted': {
        'name': 'Magnetic Track Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED spotlight with magnetic base attachment to low-voltage track rail system, adjustable head with warm white focused beam glowing dramatically downward, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE magnetic track section and fixture fully visible including light beam, visible magnetic connector clicking into recessed track channel, warm golden glow from LED source creating cone of light, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'under-water-recessed': {
        'name': 'Under Water Recessed',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED underwater pool light recessed in pool floor or wall, dramatic blue-white light beam glowing through water creating shimmering rays, clean minimalist line drawing style on pure white background, cross-section view showing water line, COMPLETE waterproof housing fully visible with thick tempered glass lens, visible IP68 gasket seal and stainless steel trim, warm underwater glow creating dramatic aquatic illumination with water ripple effect, ensure entire luminaire and water light effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'ground-inground': {
        'name': 'Ground Inground',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED inground uplight recessed flush with ground surface in landscape setting, dramatic upward light beam glowing creating vertical column of light, clean minimalist line drawing style on pure white background, cross-section view showing ground level, COMPLETE fixture housing and light beam fully visible, visible heavy-duty drive-over rated tempered glass lens and stainless steel trim ring, warm golden light rays shooting upward creating dramatic uplighting effect for tree or facade, ensure entire luminaire and light beam fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'wall-recessed': {
        'name': 'Wall Recessed',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED wall recessed light fixture flush-mounted into wall, warm white light creating subtle wash effect or focused beam, clean minimalist line drawing style on pure white background, elevation view, COMPLETE fixture housing recessed into wall fully visible, visible trim plate flush with wall surface, warm golden light rays creating upward or downward wall wash pattern, ensure entire luminaire and light effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'ceiling-mounted': {
        'name': 'Ceiling Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED ceiling mounted surface light fixture attached directly to ceiling, warm white light diffusing downward creating ambient glow, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE fixture and light distribution fully visible, visible mounting canopy and fixture housing, warm golden glow emanating from diffuser creating soft ambient downlight, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'celling-mounted': {
        'name': 'Ceiling Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED ceiling mounted surface light fixture attached directly to ceiling, warm white light diffusing downward creating ambient glow, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE fixture and light distribution fully visible, visible mounting canopy and fixture housing, warm golden glow emanating from diffuser creating soft ambient downlight, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'inground': {
        'name': 'Inground',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED inground uplight recessed flush with paving or landscape surface, dramatic upward light beam glowing creating column of illumination, clean minimalist line drawing style on pure white background, cross-section view showing installation in ground, COMPLETE fixture body and light beam fully visible, visible tempered glass lens with anti-glare honeycomb louver and adjustable beam angle, warm golden light rays shooting upward creating dramatic uplighting for architectural feature or tree, ensure entire luminaire and light beam fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    }
}

async def generate_mounting_image(slug, spec):
    """Generate a single mounting type image"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    print(f"\n[{slug}] Generating: {spec['name']}")
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        images = await image_gen.generate_images(
            prompt=spec['prompt'],
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            print(f"  ✓ Image generated")
            
            output_dir = '/app/frontend/public/images/mounting-types'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/mounting-{slug}.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            file_size = os.path.getsize(output_path) / 1024 / 1024
            print(f"  ✓ Saved: {output_path} ({file_size:.2f} MB)")
            return True
        else:
            print(f"  ✗ No image returned")
            return False
            
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def generate_all():
    """Generate all missing mounting type images"""
    print("=" * 60)
    print("GENERATING 7 MISSING MOUNTING TYPE IMAGES")
    print("=" * 60)
    
    results = {}
    for slug, spec in MISSING_MOUNTING_TYPES.items():
        success = await generate_mounting_image(slug, spec)
        results[slug] = success
        
        # Small delay between generations to avoid rate limits
        await asyncio.sleep(1)
    
    print("\n" + "=" * 60)
    print("GENERATION COMPLETE")
    print("=" * 60)
    
    successful = sum(1 for v in results.values() if v)
    print(f"\n✓ Successfully generated: {successful}/{len(results)} images")
    
    if successful < len(results):
        print("\n✗ Failed:")
        for slug, success in results.items():
            if not success:
                print(f"  - {slug}")
    
    return results

if __name__ == "__main__":
    asyncio.run(generate_all())
