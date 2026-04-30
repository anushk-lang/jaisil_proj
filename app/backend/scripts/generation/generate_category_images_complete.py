"""
Generate AI images for all product categories
Uses OpenAI GPT-Image-1 for realistic symbolic product illustrations
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

# Product category image specifications with realistic symbolic products
# Ordered: Indoor → Outdoor → Architectural → Technical/Accessories
PRODUCT_CATEGORIES = {
    # === INDOOR LIGHTING (Priority 1-15) ===
    'down-light': {
        'name': 'Down Light',
        'priority': 1,
        'prompt': 'Professional product photography CENTERED IN FRAME: Single LED recessed downlight fixture in grayscale, 3/4 view showing cylindrical housing with visible trim ring and reflector, warm light beam glowing dramatically downward creating cone of illumination, clean minimalist style on pure white background, visible LED chip and heat sink detail, architectural lighting quality, ensure complete fixture fits within frame with generous padding'
    },
    'ceiling-recessed-light': {
        'name': 'Ceiling Recessed Light',
        'priority': 2,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED recessed ceiling downlight in grayscale, front view showing circular trim and diffuser lens, warm glow emanating from center, clean minimalist style on pure white background, visible mounting springs and junction box, architectural quality, complete fixture centered with padding'
    },
    'spot-light': {
        'name': 'Spot Light',
        'priority': 3,
        'prompt': 'Professional product photography CENTERED IN FRAME: Adjustable LED spotlight fixture in grayscale, 3/4 view showing cylindrical body with adjustable gimbal mechanism, warm focused beam glowing dramatically, clean minimalist style on pure white background, visible adjustment points and lens detail, architectural lighting quality, complete fixture fits within frame'
    },
    'track-light': {
        'name': 'Track Light',
        'priority': 4,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED track spotlight with track adapter in grayscale, 3/4 view showing adjustable head on track connector, warm focused beam glowing downward, clean minimalist style on pure white background, visible track coupling mechanism and adjustment joints, architectural quality, complete fixture centered with padding'
    },
    'panel-light': {
        'name': 'Panel Light',
        'priority': 5,
        'prompt': 'Professional product photography CENTERED IN FRAME: Square LED panel light fixture in grayscale, front view showing flat diffuser panel with frame, uniform warm glow across surface, clean minimalist style on pure white background, visible mounting clips on edges, architectural quality, complete square panel centered with padding'
    },
    'linear-system': {
        'name': 'Linear System',
        'priority': 6,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED linear lighting system in grayscale, perspective view showing long rectangular profile with continuous light output, warm linear glow along length, clean minimalist style on pure white background, visible end caps and mounting clips, architectural quality, complete linear fixture fits within frame'
    },
    'ceiling-light': {
        'name': 'Ceiling Light',
        'priority': 7,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED ceiling surface mount fixture in grayscale, 3/4 view showing circular housing with diffuser, warm ambient glow emanating downward, clean minimalist style on pure white background, visible mounting canopy and fixture body, architectural quality, complete fixture centered'
    },
    'pendant-light': {
        'name': 'Pendant Light',
        'priority': 8,
        'prompt': 'Professional product photography CENTERED IN FRAME: Modern LED pendant light in grayscale, side view showing suspension cable and contemporary shade, warm glow from light source, clean minimalist style on pure white background, visible canopy and adjustable cable, architectural quality, complete pendant from ceiling mount to bottom'
    },
    'suspended-lamp': {
        'name': 'Suspended Lamp',
        'priority': 9,
        'prompt': 'Professional product photography CENTERED IN FRAME: Suspended LED lamp fixture in grayscale, side view showing wire suspension and modern housing, warm diffused light glowing, clean minimalist style on pure white background, visible suspension points and fixture detail, architectural quality, complete suspended system centered'
    },
    'magnetic-light': {
        'name': 'Magnetic Light',
        'priority': 10,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED magnetic track spotlight in grayscale, 3/4 view showing compact fixture with magnetic base attachment, warm focused beam, clean minimalist style on pure white background, visible magnetic connector and adjustment mechanism, architectural quality, complete fixture fits within frame'
    },
    'office-light': {
        'name': 'Office Light',
        'priority': 11,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED office troffer panel in grayscale, front view showing rectangular diffuser with grid pattern, uniform warm glow, clean minimalist style on pure white background, visible frame and mounting points, architectural quality, complete fixture centered with padding'
    },
    'ceiling-surface-light': {
        'name': 'Ceiling Surface Light',
        'priority': 12,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED ceiling surface mounted fixture in grayscale, 3/4 view showing low-profile circular or square housing, warm downward glow, clean minimalist style on pure white background, visible mounting base and diffuser, architectural quality, complete fixture centered'
    },
    'wall-light': {
        'name': 'Wall Light',
        'priority': 13,
        'prompt': 'Professional product photography CENTERED IN FRAME: Modern LED wall sconce in grayscale, side view showing wall-mounted fixture with up/down light distribution, warm glowing beams, clean minimalist style on pure white background, visible backplate and light emission pattern, architectural quality, complete fixture fits within frame'
    },
    'task-light': {
        'name': 'Task Light',
        'priority': 14,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED task light desk lamp in grayscale, side view showing adjustable arm and focused head, warm directed beam, clean minimalist style on pure white background, visible adjustment joints and base, architectural quality, complete lamp centered with padding'
    },
    'table-lamp': {
        'name': 'Table Lamp',
        'priority': 15,
        'prompt': 'Professional product photography CENTERED IN FRAME: Contemporary LED table lamp in grayscale, side view showing base and shade, warm ambient glow, clean minimalist style on pure white background, visible power cord and base detail, architectural quality, complete lamp fits within frame'
    },
    
    # === OUTDOOR LIGHTING (Priority 20-30) ===
    'flood-light': {
        'name': 'Flood Light',
        'priority': 20,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED flood light fixture in grayscale, 3/4 view showing rectangular housing with bracket mount, intense warm beam glowing dramatically forward, clean minimalist style on pure white background, visible adjustment bracket and weatherproof housing, architectural quality, complete fixture with beam effect centered'
    },
    'wall-washer': {
        'name': 'Wall Washer',
        'priority': 21,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED wall washer fixture in grayscale, side view showing linear housing creating wide wash beam pattern, warm light creating wall gradient effect, clean minimalist style on pure white background, visible asymmetric optics and mounting bracket, architectural quality, complete fixture fits within frame'
    },
    'garden-light': {
        'name': 'Garden Light',
        'priority': 22,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED garden path light in grayscale, side view showing post-mounted fixture with diffused downward light, warm glow illuminating ground area, clean minimalist style on pure white background, visible stake or post mount and weatherproof housing, architectural quality, complete fixture centered'
    },
    'inground-light': {
        'name': 'Inground Light',
        'priority': 23,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED inground uplight in grayscale, cross-section view showing flush-mounted fixture with upward beam, dramatic warm light column shooting upward, clean minimalist style on pure white background, visible tempered glass lens and housing, architectural quality, complete fixture with beam effect centered'
    },
    'bollard-light': {
        'name': 'Bollard Light',
        'priority': 24,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED bollard light in grayscale, side view showing cylindrical post fixture with diffused light emission, warm glow around bollard creating ambient lighting, clean minimalist style on pure white background, visible mounting base and light distribution openings, architectural quality, complete bollard centered'
    },
    'street-light': {
        'name': 'Street Light',
        'priority': 25,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED street light fixture head in grayscale, side view showing roadway luminaire with wide distribution, warm downward light pattern, clean minimalist style on pure white background, visible housing and mounting arm attachment point, architectural quality, complete fixture centered with padding'
    },
    'underwater-light': {
        'name': 'Underwater Light',
        'priority': 26,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED underwater pool light in grayscale, front view showing circular fixture with thick glass lens, blue-white glow emanating creating water illumination effect, clean minimalist style on pure white background, visible IP68 housing and trim ring, architectural quality, complete fixture centered'
    },
    'tree-light': {
        'name': 'Tree Light',
        'priority': 27,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED tree uplight in grayscale, side view showing ground-mounted fixture with narrow upward beam for tree highlighting, warm focused light column, clean minimalist style on pure white background, visible spike mount or base and adjustable head, architectural quality, complete fixture centered'
    },
    'brick-light': {
        'name': 'Brick Light',
        'priority': 28,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED brick light recessed fixture in grayscale, front view showing small rectangular wall-mounted light with grille or louvered face, warm directional glow, clean minimalist style on pure white background, visible trim plate and mounting, architectural quality, complete fixture centered with padding'
    },
    'boundary-light': {
        'name': 'Boundary Light',
        'priority': 29,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED boundary marker light in grayscale, side view showing low-level ground fixture with directional light output, warm subtle glow marking pathway, clean minimalist style on pure white background, visible housing and lens, architectural quality, complete fixture centered'
    },
    'hardscape-light': {
        'name': 'Hardscape Light',
        'priority': 30,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED hardscape lighting fixture in grayscale, view showing compact fixture for wall/step/deck applications, warm accent glow, clean minimalist style on pure white background, visible mounting hardware and weatherproof housing, architectural quality, complete fixture centered'
    },
    
    # === ARCHITECTURAL/SPECIALTY (Priority 40-50) ===
    'projector-light': {
        'name': 'Projector Light',
        'priority': 40,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED architectural projector in grayscale, side view showing large fixture with narrow beam optics, intense focused warm beam glowing forward, clean minimalist style on pure white background, visible mounting yoke and precise optics assembly, architectural quality, complete projector centered'
    },
    'modular-systems': {
        'name': 'Modular Systems',
        'priority': 41,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED modular lighting system components in grayscale, isometric view showing interlocking track and fixture modules, warm light from multiple points, clean minimalist style on pure white background, visible connection points and modular design, architectural quality, system assembly centered'
    },
    'modular': {
        'name': 'Modular',
        'priority': 42,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED modular fixture unit in grayscale, 3/4 view showing single module with connection interface, warm light output, clean minimalist style on pure white background, visible connector pins and housing, architectural quality, complete module centered with padding'
    },
    'acoustic-lighting': {
        'name': 'Acoustic Lighting',
        'priority': 43,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED acoustic panel light in grayscale, front view showing suspended acoustic panel with integrated lighting, warm edge-lit or backlit glow, clean minimalist style on pure white background, visible acoustic material texture and light integration, architectural quality, complete panel centered'
    },
    'special-light': {
        'name': 'Special Light',
        'priority': 44,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED specialty decorative fixture in grayscale, 3/4 view showing unique contemporary design with artistic form, warm accent lighting, clean minimalist style on pure white background, visible distinctive design elements, architectural quality, complete fixture centered with padding'
    },
    'picture-light': {
        'name': 'Picture Light',
        'priority': 45,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED picture light in grayscale, front view showing slim linear fixture for artwork illumination, warm focused downward beam, clean minimalist style on pure white background, visible adjustable arm and mounting bracket, architectural quality, complete fixture centered'
    },
    'neon-flex': {
        'name': 'Neon Flex',
        'priority': 46,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED neon flex tube in grayscale, curved arrangement showing flexible silicone tube with uniform linear glow, warm continuous light emission, clean minimalist style on pure white background, visible end cap and flexible profile, architectural quality, complete curved section centered'
    },
    'pixel-light': {
        'name': 'Pixel Light',
        'priority': 47,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED pixel light module in grayscale, front view showing individual addressable LED pixel nodes in linear arrangement, warm point-source glows, clean minimalist style on pure white background, visible pixel spacing and control wiring, architectural quality, complete module section centered'
    },
    'hand-rail': {
        'name': 'Hand Rail',
        'priority': 48,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED handrail lighting profile in grayscale, cross-section view showing rail with integrated LED channel, warm linear glow along rail, clean minimalist style on pure white background, visible mounting bracket and LED strip integration, architectural quality, complete rail section centered'
    },
    'floor-lamp': {
        'name': 'Floor Lamp',
        'priority': 49,
        'prompt': 'Professional product photography CENTERED IN FRAME: Contemporary LED floor lamp in grayscale, side view showing tall stand with shade or diffuser, warm ambient glow, clean minimalist style on pure white background, visible base and power cord, architectural quality, complete lamp fits within frame with padding'
    },
    'deck-light': {
        'name': 'Deck Light',
        'priority': 50,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED deck light fixture in grayscale, view showing compact recessed fixture for deck/stair applications, warm low-level glow, clean minimalist style on pure white background, visible trim ring and weatherproof housing, architectural quality, complete fixture centered'
    },
    'ceiling-suspended-light': {
        'name': 'Ceiling Suspended Light',
        'priority': 51,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED suspended ceiling fixture in grayscale, side view showing cable or rod suspension with modern housing, warm diffused light downward, clean minimalist style on pure white background, visible suspension hardware and canopy, architectural quality, complete suspended system centered'
    },
    'combo-light': {
        'name': 'Combo Light',
        'priority': 52,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED combination fixture in grayscale, view showing multi-functional light with ambient and accent outputs, warm dual lighting effect, clean minimalist style on pure white background, visible combined optics and housing, architectural quality, complete fixture centered with padding'
    },
    'industrial-light': {
        'name': 'Industrial Light',
        'priority': 53,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED industrial high-bay fixture in grayscale, side view showing robust housing with heat sink fins and wide beam distribution, intense warm downward light, clean minimalist style on pure white background, visible heavy-duty mounting hook and reflector, architectural quality, complete fixture centered'
    },
    'light-fixture': {
        'name': 'Light Fixture',
        'priority': 54,
        'prompt': 'Professional product photography CENTERED IN FRAME: Generic LED light fixture in grayscale, 3/4 view showing contemporary housing with clean lines, warm light output, clean minimalist style on pure white background, visible mounting and lens assembly, architectural quality, complete fixture centered with padding'
    },
    
    # === TECHNICAL/COMPONENTS (Priority 60-70) ===
    'led-drivers': {
        'name': 'LED Drivers',
        'priority': 60,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED driver power supply unit in grayscale, front view showing rectangular electronic module with terminals, subtle indicator LED glow, clean minimalist style on pure white background, visible input/output terminals and mounting tabs, technical product quality, complete driver centered with padding'
    },
    'led-modules': {
        'name': 'LED Modules',
        'priority': 61,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED module array in grayscale, top view showing PCB board with LED chips in arranged pattern, warm point glows from LEDs, clean minimalist style on pure white background, visible circuit traces and connection pads, technical product quality, complete module centered'
    },
    'led-component': {
        'name': 'LED Component',
        'priority': 62,
        'prompt': 'Professional product photography CENTERED IN FRAME: Individual LED component in grayscale, close-up view showing single LED chip on carrier, tiny warm glow from diode, clean minimalist style on pure white background, visible contacts and lens, technical product quality, component centered with generous padding'
    },
    'timers-and-controllers': {
        'name': 'Timers & Controllers',
        'priority': 63,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED lighting controller in grayscale, front view showing control unit with display and buttons, subtle indicator lights glowing, clean minimalist style on pure white background, visible controls and connection ports, technical product quality, complete controller centered'
    },
    'controler': {
        'name': 'Controller',
        'priority': 64,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED controller device in grayscale, front view showing electronic control box with interface, subtle status LED glow, clean minimalist style on pure white background, visible terminal connections and mounting, technical product quality, complete controller centered'
    },
    'sensors': {
        'name': 'Sensors',
        'priority': 65,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED lighting sensor in grayscale, view showing compact sensor unit with detection lens, subtle indicator glow, clean minimalist style on pure white background, visible mounting bracket and wiring, technical product quality, complete sensor centered with padding'
    },
    'bulbs-and-lamps': {
        'name': 'Bulbs & Lamps',
        'priority': 66,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED bulb with standard base in grayscale, side view showing bulb shape with visible LED filament or diffuser, warm internal glow, clean minimalist style on pure white background, visible base threads and bulb envelope, technical product quality, complete bulb centered'
    },
    
    # === ACCESSORIES/HARDWARE (Priority 80-90) ===
    'lighting-accessories': {
        'name': 'Lighting Accessories',
        'priority': 80,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED lighting accessories kit in grayscale, flat-lay arrangement showing power connectors, extension cables, mounting clips and brackets, subtle warm accent on connection points, clean minimalist style on pure white background, visible terminals and hardware details, technical product quality, complete accessory set centered'
    },
    'track-accessories': {
        'name': 'Track Accessories',
        'priority': 81,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED track system accessories in grayscale, flat-lay showing track connectors, end caps, power feeds and joiners, subtle detail highlighting, clean minimalist style on pure white background, visible connection mechanisms, technical product quality, complete accessory kit centered'
    },
    'aluminum-profile-kit': {
        'name': 'Aluminum Profile Kit',
        'priority': 82,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED aluminum profile extrusion kit in grayscale, view showing profile channel with diffuser cover and end caps, subtle LED strip glow inside channel, clean minimalist style on pure white background, visible mounting clips and profile cross-section, technical product quality, complete kit centered'
    },
    'aluminum-profiles': {
        'name': 'Aluminum Profiles',
        'priority': 83,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED aluminum extrusion profiles in grayscale, view showing various profile shapes and diffusers, subtle linear LED glow, clean minimalist style on pure white background, visible channel detail and mounting options, technical product quality, profile samples centered with padding'
    },
    'connectors-and-fasteners': {
        'name': 'Connectors & Fasteners',
        'priority': 84,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED lighting connectors and fasteners in grayscale, flat-lay showing various connector types, wire terminals and mounting hardware, subtle detail highlighting, clean minimalist style on pure white background, visible connection points and hardware threads, technical product quality, complete hardware set centered'
    },
    'end-cap': {
        'name': 'End Cap',
        'priority': 85,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED profile end caps in grayscale, view showing various end cap designs for aluminum profiles, subtle detail, clean minimalist style on pure white background, visible mounting clips and material finish, technical product quality, end caps arranged and centered'
    },
    'linear-module': {
        'name': 'Linear Module',
        'priority': 86,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED linear light module in grayscale, view showing rigid linear PCB with LED array, warm linear glow along length, clean minimalist style on pure white background, visible LED chips and driver connection, technical product quality, complete module centered'
    },
    'components': {
        'name': 'Components',
        'priority': 87,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED lighting components assortment in grayscale, organized arrangement showing various electronic parts, lenses, and hardware, subtle detail highlighting, clean minimalist style on pure white background, visible technical parts and connections, technical product quality, component array centered'
    },
    'lightbox-accessories': {
        'name': 'Lightbox Accessories',
        'priority': 88,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED lightbox accessories in grayscale, flat-lay showing mounting frames, LED strips and power supplies for signage, subtle LED glow, clean minimalist style on pure white background, visible frame extrusions and connections, technical product quality, accessory kit centered'
    },
    'sample-box': {
        'name': 'Sample Box',
        'priority': 89,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED sample box kit in grayscale, view showing organized presentation box with product samples, subtle warm accent, clean minimalist style on pure white background, visible sample products and packaging, technical product quality, complete box centered with padding'
    },
    'power-supply': {
        'name': 'Power Supply',
        'priority': 90,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED power supply unit in grayscale, view showing compact power adapter with terminals, subtle indicator LED glow, clean minimalist style on pure white background, visible input/output connections and housing, technical product quality, complete power supply centered'
    },
    'photocell': {
        'name': 'Photocell',
        'priority': 91,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED photocell sensor in grayscale, view showing compact light sensor unit with threaded base, subtle sensor lens detail, clean minimalist style on pure white background, visible sensor eye and mounting thread, technical product quality, complete photocell centered with padding'
    },
    'digital-timer': {
        'name': 'Digital Timer',
        'priority': 92,
        'prompt': 'Professional product photography CENTERED IN FRAME: Digital timer switch in grayscale, front view showing timer unit with LCD display, subtle display glow, clean minimalist style on pure white background, visible control buttons and terminals, technical product quality, complete timer centered'
    },
    'mechanical-timer': {
        'name': 'Mechanical Timer',
        'priority': 93,
        'prompt': 'Professional product photography CENTERED IN FRAME: Mechanical timer switch in grayscale, front view showing dial timer with time markings, subtle detail, clean minimalist style on pure white background, visible dial and terminals, technical product quality, complete timer centered with padding'
    },
    'smart-wifi-socket': {
        'name': 'Smart WiFi Socket',
        'priority': 94,
        'prompt': 'Professional product photography CENTERED IN FRAME: Smart WiFi socket in grayscale, front view showing modern socket with indicator LED, subtle status light glow, clean minimalist style on pure white background, visible socket outlets and WiFi symbol, technical product quality, complete socket centered'
    },
    'linear-trunking': {
        'name': 'Linear Trunking',
        'priority': 95,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED linear trunking system in grayscale, view showing continuous lighting track with integrated power, warm linear glow along length, clean minimalist style on pure white background, visible track profile and mounting system, architectural quality, complete trunking section centered'
    },
    'light': {
        'name': 'Light',
        'priority': 96,
        'prompt': 'Professional product photography CENTERED IN FRAME: Generic LED light fixture in grayscale, simple view showing basic lighting unit, warm light glow, clean minimalist style on pure white background, visible housing and lens, architectural quality, complete fixture centered with generous padding'
    },
    'wall-lamp': {
        'name': 'Wall Lamp',
        'priority': 97,
        'prompt': 'Professional product photography CENTERED IN FRAME: LED wall lamp in grayscale, side view showing wall-mounted decorative fixture with shade, warm ambient glow, clean minimalist style on pure white background, visible mounting plate and power cord, architectural quality, complete lamp fits within frame'
    },
    'wall/ceiling-lamps': {
        'name': 'Wall/Ceiling Lamps',
        'priority': 98,
        'prompt': 'Professional product photography CENTERED IN FRAME: Dual-mount LED lamp in grayscale, view showing versatile fixture for wall or ceiling mounting, warm diffused light, clean minimalist style on pure white background, visible dual mounting options and housing, architectural quality, complete fixture centered'
    }
}

async def generate_category_image(slug, spec):
    """Generate a single product category image"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise ValueError("EMERGENT_LLM_KEY not found")
    
    print(f"\n[{spec['priority']:02d}] {spec['name']} ({slug})")
    
    try:
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        images = await image_gen.generate_images(
            prompt=spec['prompt'],
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            print(f"     ✓ Generated")
            
            output_dir = '/app/frontend/public/images/product-categories'
            os.makedirs(output_dir, exist_ok=True)
            
            output_path = f'{output_dir}/category-{slug}.png'
            with open(output_path, 'wb') as f:
                f.write(images[0])
            
            file_size = os.path.getsize(output_path) / 1024 / 1024
            print(f"     ✓ Saved ({file_size:.2f} MB)")
            return True
        else:
            print(f"     ✗ No image returned")
            return False
            
    except Exception as e:
        print(f"     ✗ Error: {e}")
        return False

async def generate_all():
    """Generate all product category images in priority order"""
    print("=" * 70)
    print("GENERATING PRODUCT CATEGORY IMAGES")
    print("=" * 70)
    print(f"\nTotal categories to generate: {len(PRODUCT_CATEGORIES)}")
    print("\nGeneration order: Indoor → Outdoor → Architectural → Technical\n")
    
    # Sort by priority
    sorted_categories = sorted(PRODUCT_CATEGORIES.items(), key=lambda x: x[1]['priority'])
    
    results = {}
    for i, (slug, spec) in enumerate(sorted_categories, 1):
        success = await generate_category_image(slug, spec)
        results[slug] = success
        
        # Progress indicator
        if i % 5 == 0:
            print(f"\n--- Progress: {i}/{len(sorted_categories)} ---\n")
        
        # Small delay between generations
        await asyncio.sleep(0.5)
    
    print("\n" + "=" * 70)
    print("GENERATION COMPLETE")
    print("=" * 70)
    
    successful = sum(1 for v in results.values() if v)
    print(f"\n✓ Successfully generated: {successful}/{len(results)} images")
    
    if successful < len(results):
        print("\n✗ Failed:")
        for slug, success in results.items():
            if not success:
                name = PRODUCT_CATEGORIES[slug]['name']
                print(f"  - {slug} ({name})")
    
    return results

if __name__ == "__main__":
    asyncio.run(generate_all())
