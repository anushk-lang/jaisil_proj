"""
Generate AI Images for LUMI FLEX Categories
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

FLEX_CATEGORIES = {
    'single-color-flex-strip': {
        'name': 'SINGLE COLOR FLEX STRIP',
        'prompt': 'Technical illustration: SMD LED flex strip roll showing flexible PCB circuit board with evenly spaced LED chips in linear array, warm white light glowing from LEDs, minimalist line drawing on white background, angled view showing flexible strip curving naturally, visible copper traces and LED chips, warm golden glow from LED array, clean architectural diagram quality, professional technical illustration'
    },
    'cob-strip-light': {
        'name': 'COB STRIP LIGHT',
        'prompt': 'Technical illustration: COB LED strip with continuous chip-on-board technology, flexible strip showing dense LED coverage creating uniform light line, warm white glow along entire length, minimalist line drawing on white background, close-up angled view showing COB technology detail, seamless continuous light output, warm golden luminous strip, clean architectural diagram quality, professional technical illustration'
    },
    'rgb-flex-strip': {
        'name': 'RGB FLEX STRIP',
        'prompt': 'Technical illustration: RGB LED flexible strip with multicolor LED chips, flexible PCB showing RGB LED array with red green blue chips visible, colorful mixed light glow, minimalist line drawing on white background, angled view showing strip flexibility and RGB chip arrangement, visible RGB LED clusters, multicolor glow with warm accent, clean architectural diagram quality, professional technical illustration'
    },
    'single-color-flex-neon': {
        'name': 'SINGLE COLOR FLEX NEON',
        'prompt': 'Technical illustration: LED neon flex rope light with silicone diffuser tube, flexible tubular neon-style light creating smooth continuous glow, warm white light emanating through diffuser, minimalist line drawing on white background, curved view showing flexibility of neon tube, seamless silicone exterior with internal LED strip, warm golden neon glow, clean architectural diagram quality, professional technical illustration'
    },
    'rgb-neon-flex': {
        'name': 'RGB NEON FLEX',
        'prompt': 'Technical illustration: RGB LED neon flex tube with color-changing capability, flexible tubular neon with silicone diffuser showing multicolor glow, RGB mixed light emanating through tube, minimalist line drawing on white background, curved view showing tube flexibility, internal RGB LED strip visible through diffuser, colorful neon glow with warm accent, clean architectural diagram quality, professional technical illustration'
    },
    'dmx-neon-flex': {
        'name': 'DMX NEON FLEX',
        'prompt': 'Technical illustration: DMX-controlled LED neon flex with digital control capability, flexible neon tube with DMX controller connection shown, dynamic color-changing glow with control signal indication, minimalist line drawing on white background, curved view showing tube and DMX interface, visible DMX data connection cable, multicolor programmable glow, clean architectural diagram quality, professional technical illustration'
    },
    'flexible-led-light': {
        'name': 'FLEXIBLE LED LIGHT',
        'prompt': 'Technical illustration: Flexible LED light strip in various form factors, bendable LED lighting solution showing versatile installation, warm white light glowing from flexible strip, minimalist line drawing on white background, curved view demonstrating flexibility and adaptability, visible LED modules and flexible substrate, warm golden glow creating ambient light, clean architectural diagram quality, professional technical illustration'
    }
}

async def generate_flex_images():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    output_dir = '/app/frontend/public/images/flex-categories'
    os.makedirs(output_dir, exist_ok=True)
    
    success = 0
    
    for slug, spec in FLEX_CATEGORIES.items():
        print(f"\n[{success+1}/7] Generating: {spec['name']}...")
        
        try:
            images = await image_gen.generate_images(
                prompt=spec['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images:
                output_path = f'{output_dir}/flex-{slug}.png'
                with open(output_path, 'wb') as f:
                    f.write(images[0])
                print(f"✓ Saved: {output_path}")
                success += 1
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print(f"\n✓ Generated {success}/7 FLEX category images!")

asyncio.run(generate_flex_images())
