"""
Generate remaining product category images
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

REMAINING_CATEGORIES = {
    'led-drivers': 'Professional product photography CENTERED IN FRAME: LED driver power supply unit in grayscale, front view showing compact rectangular electronic module with screw terminals and wire leads, subtle indicator LED glow, clean minimalist style on pure white background, visible input/output terminal blocks and mounting tabs with text labels, technical product quality, complete driver centered with padding',
    
    'led-modules': 'Professional product photography CENTERED IN FRAME: LED module PCB array in grayscale, top view showing circuit board with multiple LED chips arranged in grid pattern, warm point glows from individual LEDs, clean minimalist style on pure white background, visible circuit traces and solder connections, technical product quality, complete module centered',
    
    'led-component': 'Professional product photography CENTERED IN FRAME: Individual high-power LED component in grayscale, close-up view showing single LED chip on metal carrier base, tiny warm glow from diode center, clean minimalist style on pure white background, visible gold bond wires and contact pads, technical product quality, component centered with generous padding',
    
    'timers-and-controllers': 'Professional product photography CENTERED IN FRAME: Digital LED lighting controller in grayscale, front view showing control unit with LCD screen displaying time and programming buttons, subtle backlight glow on display, clean minimalist style on pure white background, visible control interface and screw terminals, technical product quality, complete controller centered',
    
    'controler': 'Professional product photography CENTERED IN FRAME: LED lighting controller box in grayscale, front view showing compact electronic control module with indicator LEDs and connection terminals, subtle status light glow, clean minimalist style on pure white background, visible terminal blocks and mounting points, technical product quality, complete controller centered',
    
    'sensors': 'Professional product photography CENTERED IN FRAME: LED lighting motion sensor in grayscale, view showing compact sensor unit with PIR detection lens and adjustment dials, subtle indicator LED, clean minimalist style on pure white background, visible mounting bracket and wiring terminals, technical product quality, complete sensor centered with padding',
    
    'bulbs-and-lamps': 'Professional product photography CENTERED IN FRAME: LED bulb with E27 base in grayscale, side view showing classic bulb shape with visible LED filament strands inside clear glass envelope, warm internal glow, clean minimalist style on pure white background, visible threaded metal base and glass bulb, technical product quality, complete bulb centered',
    
    'lighting-accessories': 'Professional product photography CENTERED IN FRAME: LED lighting accessories kit in grayscale, organized flat-lay arrangement showing IP-rated connectors, extension cables with waterproof joints, mounting clips and brackets, subtle warm accent on connection points, clean minimalist style on pure white background, visible terminals and fastener details, technical product quality, complete accessory set centered',
    
    'track-accessories': 'Professional product photography CENTERED IN FRAME: LED track system accessories in grayscale, flat-lay showing T-connectors, L-connectors, power feed unit and end caps, subtle detail highlighting, clean minimalist style on pure white background, visible electrical contacts and connection mechanisms, technical product quality, complete accessory kit centered',
    
    'aluminum-profile-kit': 'Professional product photography CENTERED IN FRAME: LED aluminum profile extrusion kit in grayscale, exploded view showing profile channel, frosted diffuser cover, end caps and mounting clips, subtle LED strip glow inside channel, clean minimalist style on pure white background, visible profile cross-section and components, technical product quality, complete kit centered',
    
    'aluminum-profiles': 'Professional product photography CENTERED IN FRAME: LED aluminum extrusion profiles collection in grayscale, view showing various profile shapes - surface, recessed, corner - with diffusers, subtle linear LED glow, clean minimalist style on pure white background, visible channel detail and diffuser types, technical product quality, profile samples centered with padding',
    
    'connectors-and-fasteners': 'Professional product photography CENTERED IN FRAME: LED lighting electrical connectors and fasteners in grayscale, organized flat-lay showing wire connectors, terminal blocks, push-fit connectors and mounting screws, subtle detail highlighting, clean minimalist style on pure white background, visible connection points and hardware threads, technical product quality, complete hardware set centered',
    
    'end-cap': 'Professional product photography CENTERED IN FRAME: LED aluminum profile end caps in grayscale, view showing various end cap designs - solid, cable exit, mounting bracket styles, subtle material finish detail, clean minimalist style on pure white background, visible mounting clips and profile attachment points, technical product quality, end caps arranged and centered',
    
    'linear-module': 'Professional product photography CENTERED IN FRAME: LED linear light module in grayscale, view showing rigid linear PCB strip with LED array in line formation, warm continuous linear glow along entire length, clean minimalist style on pure white background, visible LED chips, driver connection and heat dissipation backing, technical product quality, complete module centered',
    
    'components': 'Professional product photography CENTERED IN FRAME: LED lighting components assortment in grayscale, organized technical arrangement showing LED chips, lenses, reflectors, PCB sections and electronic parts, subtle detail highlighting, clean minimalist style on pure white background, visible technical parts specifications and connections, technical product quality, component array centered',
    
    'lightbox-accessories': 'Professional product photography CENTERED IN FRAME: LED lightbox accessories for signage in grayscale, flat-lay showing aluminum frame extrusions, LED edge-lit strips and power supplies, subtle LED glow from strips, clean minimalist style on pure white background, visible frame profiles and electrical connections, technical product quality, accessory kit centered',
    
    'sample-box': 'Professional product photography CENTERED IN FRAME: LED product sample presentation box in grayscale, view showing opened display case with organized product samples and specification cards, subtle warm accent lighting, clean minimalist style on pure white background, visible sample products and professional packaging, technical product quality, complete box centered with padding',
    
    'power-supply': 'Professional product photography CENTERED IN FRAME: LED lighting power supply unit in grayscale, view showing compact switch-mode power adapter with input/output terminals, subtle indicator LED glow, clean minimalist style on pure white background, visible terminal connections, ventilation and mounting tabs, technical product quality, complete power supply centered',
    
    'photocell': 'Professional product photography CENTERED IN FRAME: LED photocell light sensor in grayscale, view showing compact cylindrical sensor with threaded mounting base and light detection window, subtle sensor lens detail, clean minimalist style on pure white background, visible sensor eye port and electrical thread base, technical product quality, complete photocell centered with padding',
    
    'digital-timer': 'Professional product photography CENTERED IN FRAME: Digital programmable timer for LED lighting in grayscale, front view showing timer unit with LCD digital display and programming buttons, subtle display backlight glow, clean minimalist style on pure white background, visible control buttons, display screen and screw terminals, technical product quality, complete timer centered',
    
    'mechanical-timer': 'Professional product photography CENTERED IN FRAME: Mechanical analog timer switch in grayscale, front view showing circular dial timer with 24-hour time markings and on/off segments, subtle detail, clean minimalist style on pure white background, visible time dial, setting pins and electrical terminals, technical product quality, complete timer centered with padding',
    
    'smart-wifi-socket': 'Professional product photography CENTERED IN FRAME: Smart WiFi-enabled socket outlet in grayscale, front view showing modern outlet with LED status indicator and WiFi symbol marking, subtle status light glow, clean minimalist style on pure white background, visible socket outlets, indicator LED and compact housing, technical product quality, complete socket centered',
    
    'linear-trunking': 'Professional product photography CENTERED IN FRAME: LED linear trunking lighting system in grayscale, view showing continuous track rail with integrated power and mounting clips, warm linear glow along track length, clean minimalist style on pure white background, visible track profile cross-section and joiner connection, architectural quality, complete trunking section centered',
    
    'industrial-light': 'Professional product photography CENTERED IN FRAME: LED industrial high-bay warehouse light in grayscale, side view showing robust UFO-style fixture with heat sink cooling fins and wide beam optics, intense warm downward light distribution, clean minimalist style on pure white background, visible heavy-duty mounting hook and reflector assembly, architectural quality, complete fixture centered',
    
    'light-fixture': 'Professional product photography CENTERED IN FRAME: Generic LED light fixture in grayscale, 3/4 view showing contemporary cylindrical housing with clean modern lines and diffuser lens, warm light output glowing, clean minimalist style on pure white background, visible mounting canopy and fixture assembly, architectural quality, complete fixture centered with padding',
    
    'light': 'Professional product photography CENTERED IN FRAME: Simple LED light unit in grayscale, basic view showing minimal lighting fixture with housing and light source, warm glow output, clean minimalist style on pure white background, visible basic housing and lens assembly, architectural quality, complete fixture centered with generous padding',
    
    'wall-lamp': 'Professional product photography CENTERED IN FRAME: LED wall-mounted decorative lamp in grayscale, side view showing wall plate fixture with contemporary shade or diffuser, warm ambient glow emanating, clean minimalist style on pure white background, visible mounting backplate and power wire, architectural quality, complete lamp fits within frame',
    
    'wall/ceiling-lamps': 'Professional product photography CENTERED IN FRAME: Versatile dual-mount LED lamp in grayscale, view showing fixture suitable for both wall and ceiling mounting with round or square housing, warm diffused light output, clean minimalist style on pure white background, visible dual-purpose mounting bracket and housing, architectural quality, complete fixture centered'
}

async def generate_image(slug, prompt):
    """Generate a single category image"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    print(f"[{slug}]", end=' ')
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            output_dir = '/app/frontend/public/images/product-categories'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/category-{slug}.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            print(f"✓")
            return True
        else:
            print(f"✗")
            return False
            
    except Exception as e:
        print(f"✗ {e}")
        return False

async def generate_all():
    print("=" * 70)
    print(f"GENERATING {len(REMAINING_CATEGORIES)} REMAINING CATEGORY IMAGES")
    print("=" * 70)
    
    results = {}
    for i, (slug, prompt) in enumerate(REMAINING_CATEGORIES.items(), 1):
        results[slug] = await generate_image(slug, prompt)
        if i % 10 == 0:
            print(f"\n--- {i}/{len(REMAINING_CATEGORIES)} ---\n")
        await asyncio.sleep(0.3)
    
    print("\n" + "=" * 70)
    successful = sum(1 for v in results.values() if v)
    print(f"✓ Generated: {successful}/{len(results)}")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(generate_all())
