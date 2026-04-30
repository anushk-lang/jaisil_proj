#!/usr/bin/env python3
"""
ADLER Image Generation - CORRECT Product Appearance
Following the paddle court benchmark example EXACTLY
CRITICAL: Show the ACTUAL product fixtures, not generic floodlights
"""
import asyncio
import os
import aiohttp
from pathlib import Path
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/backend/.env')

# Get API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

async def generate_image(prompt, output_path):
    """Generate image using DALL-E 3"""
    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    
    try:
        print(f"  🎨 Generating {output_path.name}...")
        
        response = await client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1792x1024",
            quality="hd",
            n=1
        )
        
        image_url = response.data[0].url
        
        # Download image
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    image_bytes = await resp.read()
                    with open(output_path, "wb") as f:
                        f.write(image_bytes)
                    print(f"  ✅ Success: {len(image_bytes):,} bytes")
                    return True
        
        return False
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False


# CORRECT PRODUCT APPEARANCES (from actual product images)
FIXTURE_DESIGNS = {
    "LA9403": "five rectangular black LED modules stacked vertically in a columnar housing with black U-shaped mounting bracket. Each module has a dense grid of LED emitters behind a clear prismatic lens, prominent vertical fin heat sinks at rear, dark gray/black powder-coated housing",
    
    "LA9410": "three rectangular black LED modules stacked vertically, each module showing dense grid of white LED emitters behind clear lens. Black powder-coated housing with U-shaped yoke mounting bracket, visible circular adjustment dial on side, prominent vertical fin heat sinks at rear of each module",
    
    "LA9417": "compact single-module black floodlight with single rectangular panel containing 10 rows x 18 columns of visible circular LED optics. Black housing with integrated heat sink fins, U-shaped mounting bracket with adjustment slots, significantly smaller and more compact than multi-module fixtures",
    
    "LA9419": "three large rectangular black LED modules stacked vertically with heavy-duty construction. Each module has dense grid of LED emitters, substantial vertical fin heat sinks, central pivot mounting bracket with visible bolts, black industrial housing",
    
    "LA9420": "two rectangular black LED modules stacked vertically in compact housing. Each module shows dense LED array behind clear lens, integrated vertical fin heat sinks at rear, U-shaped mounting bracket with adjustment mechanism, black powder-coated finish"
}

# IMAGE SCENARIOS - Realistic UAE applications with CORRECT product appearance
SCENARIOS = {
    "LA9403": [
        {
            "prompt": f"""Professional architectural photography of luxury padel tennis courts in Dubai at night. Looking at multiple blue padel courts with yellow boundaries, showing the ACTUAL ADLER LA9403 flood light fixtures mounted on 10-meter tall black steel perimeter masts. The visible fixtures are {FIXTURE_DESIGNS['LA9403']}. Each fixture is clearly visible on the masts, showing the five vertically-stacked LED modules glowing bright cool white (6000K), creating uniform 350+ lux illumination across the courts. 4-6 active players on courts, glass fence panels, modern clubhouse with palm trees in background, Dubai skyline with illuminated skyscrapers visible in distance. The five-module fixtures are prominent and recognizable, mounted with their black yoke brackets, creating professional sports lighting. Ultra-realistic, 8K quality, professional sports facility photography.""",
            "filename": "la9403_padel_professional.jpg",
            "context": "Padel Tennis Courts - Professional Facility"
        },
        {
            "prompt": f"""Professional architectural photography of an international cricket stadium in Dubai at twilight. Four tall 20-meter lighting towers at corners of the oval cricket ground, each tower having multiple ACTUAL ADLER LA9403 fixtures: {FIXTURE_DESIGNS['LA9403']}. The five-module stacked fixtures are clearly visible on each tower, their LED arrays glowing bright creating 1000+ lux broadcast-quality illumination on the green cricket pitch. Stadium seating packed with spectators, players in white uniforms on pitch, digital scoreboards visible, Dubai skyline in background. The vertically-stacked five-module fixtures are prominently displayed creating professional stadium lighting. Ultra-realistic, 8K quality, world-class sports venue photography.""",
            "filename": "la9403_cricket_stadium.jpg",
            "context": "Cricket Stadium - Broadcast Quality Lighting"
        }
    ],
    
    "LA9410": [
        {
            "prompt": f"""Professional architectural photography of luxury padel tennis courts in Dubai at night. Elevated perspective showing 4 vibrant blue padel courts with yellow out-of-bounds areas. The ACTUAL ADLER LA9410 flood light fixtures are mounted on 10-meter tall black perimeter masts around the courts: {FIXTURE_DESIGNS['LA9410']}. The three-module stacked fixtures are clearly visible and prominent on each mast, their LED arrays creating bright uniform cool white illumination (6000K, 350+ lux) across all courts. Active players, glass fence panels, modern clubhouse structure, palm trees, Dubai city skyline with illuminated towers in background. Technical overlay annotation showing: FIXTURE: 300W | 45k LUMENS | 6000K | IP66 | PERIMETER MASTS: 10m HEIGHT | DIMMING: DALI | OUTPUT: 55% (25k lumens/fixture) | LUX: 350+ | EFFICACY: 150 lm/W. Ultra-realistic, 8K quality professional sports facility photography.""",
            "filename": "la9410_padel_benchmark.jpg",
            "context": "Padel Tennis Courts - Benchmark Application"
        },
        {
            "prompt": f"""Professional architectural photography of outdoor tennis courts in Dubai at dusk. Multiple hard court tennis courts with green and blue surfaces, showing the ACTUAL ADLER LA9410 fixtures: {FIXTURE_DESIGNS['LA9410']} mounted on 12-meter tall steel poles positioned around courts. The three-module vertically-stacked fixtures are clearly visible, their LED modules glowing creating 400+ lux illumination. Net posts, line markings clearly visible, palm trees, modern residential towers in background, warm evening sky transitioning to night. The three-module black fixtures are prominently displayed providing professional tennis lighting. Ultra-realistic, 8K quality professional sports photography.""",
            "filename": "la9410_tennis_complex.jpg",
            "context": "Tennis Courts - Sports Complex"
        }
    ],
    
    "LA9417": [
        {
            "prompt": f"""Professional architectural photography of luxury hotel entrance at night in Dubai. Modern glass and steel canopy entrance with ACTUAL ADLER LA9417 compact fixtures: {FIXTURE_DESIGNS['LA9417']} discreetly mounted under the canopy edge. The small, single-module compact black fixtures (270×107mm) are subtle but visible, creating focused 15° narrow beam accent lighting on polished marble entrance, hotel signage, and decorative stone columns. Warm white 3000K light, luxury cars at valet area, uniformed doormen, lush landscaping, Dubai architecture background. The compact single-panel fixtures provide precise architectural accent lighting. Ultra-realistic, 8K quality premium hospitality photography.""",
            "filename": "la9417_hotel_canopy.jpg",
            "context": "Hotel Entrance Canopy - Accent Lighting"
        },
        {
            "prompt": f"""Professional architectural photography of modern office building facade detail in Dubai at night. Close-up showing ACTUAL ADLER LA9417 compact fixtures: {FIXTURE_DESIGNS['LA9417']} mounted on architectural mounting tracks highlighting building entrance and signage. The small black single-module fixtures with their compact rectangular LED panel are visible creating 30° beam spotlighting on brushed steel entrance panels, glass facade sections, and company signage. Modern corporate architecture, polished stone plaza, pedestrians, warm neutral white light (4000K). The compact fixtures provide precise architectural detail lighting. Ultra-realistic, 8K quality corporate architecture photography.""",
            "filename": "la9417_corporate_entrance.jpg",
            "context": "Corporate Building - Entrance Detail"
        }
    ],
    
    "LA9419": [
        {
            "prompt": f"""Professional architectural photography of large football stadium in Dubai at night during match. Four massive 25-meter lighting towers at corners showing ACTUAL ADLER LA9419 fixtures: {FIXTURE_DESIGNS['LA9419']}. Multiple three-module stacked black fixtures are prominently visible on each tower, their heavy-duty construction and substantial size clearly shown, LED arrays glowing bright creating 1200+ lux broadcast illumination across the pitch. Green turf clearly lit, goal posts, packed stadium seating, scoreboard, Dubai skyline with Burj Khalifa in background. The large three-module industrial fixtures dominate the lighting towers. Ultra-realistic, 8K quality professional stadium photography.""",
            "filename": "la9419_football_stadium.jpg",
            "context": "Football Stadium - Broadcast Lighting"
        },
        {
            "prompt": f"""Professional architectural photography of large industrial logistics facility in Jebel Ali, Dubai at night. Wide facility yard with ACTUAL ADLER LA9419 fixtures: {FIXTURE_DESIGNS['LA9419']} mounted on 15-meter steel poles throughout the yard. The three-module vertically-stacked black fixtures are clearly visible, their substantial industrial construction apparent, creating 300+ lux illumination across concrete yard, loading bays, container storage areas. Forklifts operating, truck docks, steel warehouse buildings, organized industrial layout, city lights in background. The large three-module fixtures provide heavy-duty industrial yard lighting. Ultra-realistic, 8K quality industrial facility photography.""",
            "filename": "la9419_industrial_jebel_ali.jpg",
            "context": "Industrial Logistics Facility - Jebel Ali"
        }
    ],
    
    "LA9420": [
        {
            "prompt": f"""Professional architectural photography of premium landscape plaza in Dubai Marina at night. Modern outdoor plaza with ACTUAL ADLER LA9420 fixtures: {FIXTURE_DESIGNS['LA9420']} mounted on 8-meter architectural black poles. The two-module vertically-stacked black fixtures are clearly visible, their dual LED panels creating dramatic uplighting on mature palm trees, water features with reflecting pools, and modern sculptural art installations. Warm neutral white light (4000K), geometric stone paving patterns, modern seating areas, pedestrians, Dubai Marina towers illuminated in background. The two-module fixtures create premium landscape architectural lighting. Ultra-realistic, 8K quality luxury landscape photography.""",
            "filename": "la9420_marina_plaza.jpg",
            "context": "Dubai Marina Plaza - Landscape Uplighting"
        },
        {
            "prompt": f"""Professional architectural photography of modern commercial tower in Dubai Business Bay at night. Ground-level view showing ACTUAL ADLER LA9420 fixtures: {FIXTURE_DESIGNS['LA9420']} mounted at plaza level washing the impressive glass and white stone building facade. The two-module vertically-stacked black fixtures with visible LED panels are prominently positioned in foreground, their 90° wide beams creating dramatic cool white facade illumination from ground to mid-level floors. Landscaped plaza, reflecting pool, modern furniture, pedestrian traffic, Dubai skyline in background. The dual-module fixtures transform the building facade with architectural wash lighting. Ultra-realistic, 8K quality architectural lighting photography.""",
            "filename": "la9420_facade_tower.jpg",
            "context": "Business Bay Tower - Facade Wash"
        }
    ]
}


async def main():
    """Generate benchmark-quality images with CORRECT product appearance"""
    
    output_dir = Path("/app/frontend/public/generated-applications/adler")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 80)
    print("🎨 ADLER IMAGES - FINAL REGENERATION WITH CORRECT PRODUCT APPEARANCE")
    print("   Following paddle court benchmark: ACTUAL fixtures + realistic UAE apps")
    print("=" * 80)
    print()
    
    all_images = []
    for base_code, scenarios in SCENARIOS.items():
        for scenario in scenarios:
            all_images.append((base_code, scenario))
    
    print(f"Total images to generate: {len(all_images)}\n")
    
    for i, (base_code, scenario) in enumerate(all_images, 1):
        print(f"\n[{i}/{len(all_images)}] {base_code} - {scenario['context']}")
        output_path = output_dir / scenario['filename']
        
        success = await generate_image(scenario['prompt'], output_path)
        
        if success and i < len(all_images):
            print(f"  ⏳ Waiting 5s...")
            await asyncio.sleep(5)
    
    print(f"\n{'='*80}")
    print("✅ IMAGE GENERATION COMPLETE")
    print(f"{'='*80}")


if __name__ == "__main__":
    asyncio.run(main())
