"""
Generate AI Images for LUMI TRONIX Categories
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

TRONIX_CATEGORIES = {
    'cv-drivers': {
        'name': 'CV DRIVERS',
        'prompt': 'Technical illustration: Constant Voltage LED driver power supply unit, rectangular electronic device with input/output terminals, warm golden glow from status LED, minimalist line drawing on white background, 3/4 view showing front panel and connection ports, clean architectural diagram quality, label showing DC 12V/24V output, professional technical illustration'
    },
    'cv-dimmable': {
        'name': 'CV DIMMABLE',
        'prompt': 'Technical illustration: Dimmable Constant Voltage LED driver with dimming control interface, electronic device with dimming knob or slider control, warm golden glow from display panel, minimalist line drawing on white background, 3/4 view showing control interface and terminals, TRIAC or 0-10V dimming indicators, clean architectural diagram quality, professional technical illustration'
    },
    'cc-drivers': {
        'name': 'CC DRIVERS',
        'prompt': 'Technical illustration: Constant Current LED driver power supply, compact electronic device with current regulation circuit, warm golden glow from status LED, minimalist line drawing on white background, 3/4 view showing driver body and wire connections, label showing mA output rating, clean architectural diagram quality, professional technical illustration'
    },
    'cc-dimmable': {
        'name': 'CC DIMMABLE',
        'prompt': 'Technical illustration: Dimmable Constant Current LED driver with control interface, electronic device with current adjustment capability, warm golden glow from control panel, minimalist line drawing on white background, 3/4 view showing dimming control and output terminals, DALI or PWM dimming indicators, clean architectural diagram quality, professional technical illustration'
    },
    'controller': {
        'name': 'CONTROLLER',
        'prompt': 'Technical illustration: RGB/RGBW LED controller unit, compact electronic control box with multiple channel outputs, warm golden glow from indicator LEDs showing active channels, minimalist line drawing on white background, 3/4 view showing controller face with buttons or remote receiver, RGB color indicators, clean architectural diagram quality, professional technical illustration'
    },
    'led-module': {
        'name': 'LED MODULE',
        'prompt': 'Technical illustration: LED module circuit board with multiple LED chips arranged in array, rectangular PCB with visible LED chips glowing warm white, minimalist line drawing on white background, top view showing LED array layout and connection pads, warm golden glow from LED chips, clean architectural diagram quality, professional technical illustration'
    },
    'landscaping-transformer': {
        'name': 'LANDSCAPING TRANSFORMER',
        'prompt': 'Technical illustration: Outdoor landscape lighting transformer, weatherproof enclosure box with multiple low-voltage outputs, warm golden glow from status indicators, minimalist line drawing on white background, 3/4 view showing weatherproof housing and output terminals, IP rating label visible, clean architectural diagram quality, professional technical illustration'
    }
}

async def generate_tronix_images():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    output_dir = '/app/frontend/public/images/tronix-categories'
    os.makedirs(output_dir, exist_ok=True)
    
    success = 0
    
    for slug, spec in TRONIX_CATEGORIES.items():
        print(f"\n[{success+1}/7] Generating: {spec['name']}...")
        
        try:
            images = await image_gen.generate_images(
                prompt=spec['prompt'],
                model="gpt-image-1",
                number_of_images=1
            )
            
            if images:
                output_path = f'{output_dir}/tronix-{slug}.png'
                with open(output_path, 'wb') as f:
                    f.write(images[0])
                print(f"✓ Saved: {output_path}")
                success += 1
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print(f"\n✓ Generated {success}/7 TRONIX category images!")

asyncio.run(generate_tronix_images())
