"""
Generate AI Mounting Type Images with Dramatic Lighting
Uses OpenAI GPT-Image-1 for consistent symbolic installation diagrams
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

# Mounting type image specifications with dramatic lighting
MOUNTING_TYPES = {
    'bracket-mounted': {
        'name': 'Bracket Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED spotlight mounted on adjustable bracket arm attached to ceiling, fixture angled downward with warm white light beam glowing dramatically, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE fixture fully visible from bracket to light beam tip, visible mounting hardware and bracket mechanism, warm golden glow emanating from LED source, ensure entire luminaire and light effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'track-mounted': {
        'name': 'Track Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED spotlight on ceiling track rail system, adjustable head with warm white focused beam glowing dramatically downward, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE track section and fixture fully visible including light beam, visible track adapter and rail, warm golden glow from LED source creating cone of light, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'facade-mounted': {
        'name': 'Facade Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED wall washer light mounted on building facade, fixture creating dramatic upward and downward light beams glowing on wall surface, clean minimalist line drawing style on pure white background, side elevation view, COMPLETE fixture and light beams fully visible, visible mounting plate and facade attachment, warm golden light rays creating wall wash effect, ensure entire luminaire and light effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'pole-mounted': {
        'name': 'Pole Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space: Modern LED street/area light fixture mounted on top of cylindrical pole, prominent fixture head with dramatic downward warm white light beam glowing and creating wide light distribution, clean minimalist line drawing style on pure white background, side view showing COMPLETE pole from ground base plate to fixture top, fixture is large and clearly detailed with housing and lens visible, visible mounting arm connecting fixture to pole, warm golden dramatic glow emanating downward creating cone of illumination, ensure full pole height and complete luminaire fixture fits within frame with 25% breathing space on all sides, architectural diagram quality, focus on making the light fixture prominent and detailed'
    },
    'wall-mounted': {
        'name': 'Wall Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED wall sconce creating dramatic upward and downward light beams, warm white light glowing on wall creating beautiful wash effect, clean minimalist line drawing style on pure white background, side elevation view, COMPLETE fixture and light beams fully visible, visible mounting backplate and wall attachment, warm golden light rays creating dual beam pattern, ensure entire luminaire and light effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'floor-recessed': {
        'name': 'Floor Recessed',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED inground uplight recessed flush with floor, dramatic upward light beam glowing creating column of light, clean minimalist line drawing style on pure white background, cross-section view, COMPLETE fixture housing and light beam fully visible, visible protective glass lens and trim, warm golden light rays shooting upward creating dramatic uplighting effect, ensure entire luminaire and light beam fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'surface-mounted': {
        'name': 'Surface Mounted',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED surface-mounted downlight on ceiling, warm white light beam glowing dramatically downward, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE fixture and light beam fully visible, visible surface mounting plate and fixture base, warm golden glow emanating from lens creating focused beam, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'ceiling-recessed': {
        'name': 'Ceiling Recessed',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED recessed downlight flush with ceiling, dramatic warm white light beam glowing downward creating cone of light, clean minimalist line drawing style on pure white background, cross-section view, COMPLETE fixture housing and light beam fully visible, visible trim ring and reflector, warm golden light rays creating focused beam pattern, ensure entire luminaire and light effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'suspended-pendant': {
        'name': 'Suspended/Pendant',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED pendant light suspended from ceiling on cable, warm white light glowing downward and creating ambient glow around shade, clean minimalist line drawing style on pure white background, side view, COMPLETE suspension system from ceiling to light beam fully visible, visible cable/rod and canopy, warm golden light emanating from fixture creating dramatic downward illumination, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'ceiling-surface': {
        'name': 'Ceiling Surface',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED ceiling surface light fixture mounted flush to ceiling, warm white light diffusing through lens creating ambient glow, clean minimalist line drawing style on pure white background, 45-degree view, COMPLETE fixture and light diffusion fully visible, visible mounting hardware and diffuser, warm golden glow emanating creating soft ambient light, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'magnetic': {
        'name': 'Magnetic',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED magnetic track spotlight with magnetic attachment to metal track, focused warm white beam glowing dramatically, clean minimalist line drawing style on pure white background, 45-degree isometric view, COMPLETE track section and fixture fully visible, visible magnetic connector mechanism, warm golden light rays from adjustable head creating focused beam, ensure entire luminaire fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    },
    'underwater-recessed': {
        'name': 'Underwater Recessed',
        'prompt': 'Professional technical illustration CENTERED IN FRAME with generous white space padding around edges: LED underwater pool light recessed in pool wall, dramatic blue-white light beam glowing through water creating rays, clean minimalist line drawing style on pure white background, cross-section view, COMPLETE waterproof housing and light beam fully visible, visible thick glass lens and IP68 seal, warm underwater glow creating dramatic water illumination, ensure entire luminaire and water effect fits comfortably within frame with 20% margin on all sides, architectural diagram quality'
    }
}

async def generate_mounting_type_image(slug, spec):
    """Generate symbolic mounting type illustration"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    print(f"\nGenerating: {spec['name']} ({slug})")
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        images = await image_gen.generate_images(
            prompt=spec['prompt'],
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            print(f"  ✓ Generated")
            
            output_dir = '/app/frontend/public/images/mounting-types'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/mounting-{slug}.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            print(f"  ✓ Saved: {output_path}")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

async def generate_all_mounting_images():
    """Generate all mounting type images"""
    print("="*70)
    print("MOUNTING TYPE SYMBOLIC IMAGES - AI GENERATION")
    print("="*70)
    
    results = {}
    
    for slug, spec in MOUNTING_TYPES.items():
        success = await generate_mounting_type_image(slug, spec)
        results[slug] = success
        await asyncio.sleep(3)
    
    successful = sum(1 for v in results.values() if v)
    print(f"\n✓ Generated: {successful}/{len(results)} images")
    print(f"Saved to: /app/frontend/public/images/mounting-types/")

if __name__ == "__main__":
    asyncio.run(generate_all_mounting_images())
