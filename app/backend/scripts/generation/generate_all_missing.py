"""
Generate ALL 7 missing mounting type images with correct logic
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

MISSING_MOUNTING_IMAGES = {
    'recessed': {
        'prompt': 'Technical illustration: LED recessed downlight fixture flush with ceiling surface, warm white light beam shooting dramatically downward creating cone, minimalist line drawing on white background, cross-section side view showing fixture recessed into ceiling, visible trim ring and housing, warm golden glow from lens creating focused downward beam, architectural diagram quality'
    },
    'desk-mounted': {
        'prompt': 'Technical illustration: LED desk lamp or task light mounted on desk surface with adjustable arm, compact fixture head with focused warm white beam illuminating work area, minimalist line drawing on white background, side view showing complete desk lamp on desk surface, visible base clamp or stand and articulating arm, warm golden light creating task lighting, architectural diagram quality'
    },
    'shelf-mounted': {
        'prompt': 'Technical illustration: LED under-shelf light fixture mounted beneath shelf, linear or compact fixture creating downward warm white light illuminating surface below, minimalist line drawing on white background, side view showing shelf with fixture mounted underneath, visible mounting clips, warm golden glow lighting area below shelf, architectural diagram quality'
    },
    'spike-mounted': {
        'prompt': 'Technical illustration: LED landscape spike light with ground spike, compact fixture head on short spike driven into ground, warm white upward or directional beam for landscape lighting, minimalist line drawing on white background, side view showing spike inserted into ground with fixture above, visible ground spike and fixture head, warm golden glow creating landscape accent light, architectural diagram quality'
    },
    'suspended': {
        'prompt': 'Technical illustration: LED pendant light suspended from ceiling on cable or rod, decorative or functional fixture hanging down with warm white light glowing, minimalist line drawing on white background, side view showing suspension from ceiling to fixture, visible suspension cable and canopy, warm golden light emanating from pendant creating ambient illumination, architectural diagram quality'
    },
    'table-mounted': {
        'prompt': 'Technical illustration: LED table lamp fixture sitting on table surface with base, compact portable fixture with warm white light glowing, minimalist line drawing on white background, side view showing complete lamp on table with visible base and shade, warm golden glow creating ambient table lighting, architectural diagram quality'
    },
    'ground-mounted': {
        'prompt': 'Technical illustration: LED ground-mounted landscape light with base plate on ground, compact fixture mounted on ground surface shooting light upward or directionally, minimalist line drawing on white background, side view showing fixture on ground with mounting base, warm golden glow creating landscape lighting effect, architectural diagram quality'
    }
}

async def generate_all_missing():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    output_dir = '/app/frontend/public/images/mounting-types'
    os.makedirs(output_dir, exist_ok=True)
    
    success_count = 0
    
    for slug, spec in MISSING_MOUNTING_IMAGES.items():
        print(f"\n[{success_count+1}/7] Generating: {slug}...")
        
        try:
            images = await image_gen.generate_images(
                prompt=spec['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images:
                output_path = f'{output_dir}/mounting-{slug}.png'
                with open(output_path, 'wb') as f:
                    f.write(images[0])
                print(f"✓ Saved: {output_path}")
                success_count += 1
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print(f"\n✓ Generated {success_count}/7 images successfully!")

asyncio.run(generate_all_missing())
