#!/usr/bin/env python3
"""
Regenerate ADLER Application Images - Following Benchmark Quality
Uses OpenAI DALL-E 3 to create ultra-realistic images showing ACTUAL products in proper UAE applications

Key learnings from paddle court example:
- Show EXACT product size and mounting (e.g., "10m perimeter masts")
- Realistic lighting effects (beam spread, illumination levels)
- Proper Dubai/UAE context (skyline, architecture, landscape)
- Application-specific context (sports, commercial, industrial)
- Technical accuracy (fixture placement, scale, light effect)
"""
import asyncio
import os
import aiohttp
from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from openai import AsyncOpenAI

load_dotenv()

async def generate_image_dalle(prompt, output_path):
    """Generate image using OpenAI DALL-E 3"""
    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    try:
        print(f"  Generating with DALL-E 3...")
        
        response = await client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1792x1024",
            quality="hd",
            n=1
        )
        
        image_url = response.data[0].url
        print(f"  ✓ Image generated, downloading...")
        
        # Download the image
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    image_bytes = await resp.read()
                    with open(output_path, "wb") as f:
                        f.write(image_bytes)
                    print(f"  ✅ Success: {output_path.name} ({len(image_bytes):,} bytes)")
                    return True
                else:
                    print(f"  ❌ Download failed: {resp.status}")
                    return False
        
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return False


# ADLER PRODUCT SPECIFICATIONS
PRODUCTS = {
    "LA9403": {
        "product_id": "f7258e47-dbc0-4752-8958-fbe246db2860",
        "name": "ADLER LA9403 - FLOOD LIGHT",
        "power": "500W",
        "lumens": "75,000 lm",
        "size": "420×535×180mm",
        "ip": "IP66",
        "description": "High-performance 500W architectural flood light, 75,000 lumens, IP66-rated"
    },
    "LA9410": {
        "product_id": "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7",
        "name": "ADLER LA9410 - FLOOD LIGHT",
        "power": "300W",
        "lumens": "45,000 lm",
        "size": "360×435×165mm",
        "ip": "IP66",
        "description": "Professional-grade 300W flood light, 45,000 lumens, with DALI dimming option, IP66-rated"
    },
    "LA9417": {
        "product_id": "5d10b2c7-e9f1-4304-bed6-900e102e2870",
        "name": "ADLER LA9417 - FLOOD LIGHT",
        "power": "50W",
        "lumens": "7,500 lm",
        "size": "270×107×85mm (compact)",
        "ip": "IP66",
        "description": "Compact 50W modular flood light with Philips LEDs, 7,500 lumens, 15°/30°/60° beam options, IP66-rated"
    },
    "LA9419": {
        "product_id": "ec8fb556-b3e6-4445-b14d-c7349dcf16f2",
        "name": "ADLER LA9419 - FLOOD LIGHT",
        "power": "600W",
        "lumens": "90,000 lm",
        "size": "485×590×200mm",
        "ip": "IP66",
        "description": "Flagship ultra-high-power 600W flood light, 90,000 lumens, integrated DALI dimming, IP66-rated"
    },
    "LA9420": {
        "product_id": "f97e068e-7b75-4aa5-8480-4bc38df2e0c4",
        "name": "ADLER LA9420 - FLOOD LIGHT",
        "power": "350W",
        "lumens": "60,000 lm",
        "size": "370×465×170mm",
        "ip": "IP66",
        "description": "High-efficiency 350W flood light, 60,000 lumens at 171 lm/W, IP66-rated"
    }
}

# IMAGE SCENARIOS - Based on paddle court benchmark quality
SCENARIOS = {
    "LA9403": [
        {
            "prompt": """Professional architectural photography of a premium football stadium in Dubai at twilight. Multiple black powder-coated LED flood light fixtures (500W, 75000 lumens each) mounted on tall 15-meter steel perimeter masts around the pitch. Each fixture is a large rectangular industrial floodlight (420×535×180mm) with visible heat sinks and tempered glass lens, creating powerful wide-angle (90°) illumination across the entire playing field. The fixtures cast brilliant cool white light (6000K) creating uniform 500+ lux illumination on the green artificial turf pitch with white line markings. Modern Dubai skyline visible in background with Burj Khalifa silhouette. Stadium seating, scoreboards, goal posts clearly visible. The massive floodlights create dramatic even lighting with minimal shadows. Ultra-realistic, 8K quality, professional sports lighting installation showcase, golden hour lighting on surroundings contrasting with the bright pitch illumination.""",
            "filename": "la9403_stadium_professional.jpg",
            "context": "Professional Stadium Lighting - Dubai"
        },
        {
            "prompt": """Professional architectural photography of a large outdoor parking structure in Dubai at night. Black industrial LED flood lights (500W, 75000 lumens, 420×535×180mm size) mounted on 8-meter steel poles throughout the multi-level parking facility. The powerful floodlights have visible die-cast aluminum housings with cooling fins and wide-beam lenses (60°), creating bright uniform illumination (200+ lux) across the concrete parking deck. Multiple rows of luxury SUVs and sedans parked, modern glass and steel structure, directional signage illuminated. Background shows Dubai Marina towers lit up at night. The industrial flood lights provide excellent visibility and security lighting with cool white (6000K) LED light. Ultra-realistic, 8K quality, commercial outdoor lighting showcase.""",
            "filename": "la9403_parking_structure.jpg",
            "context": "Multi-Level Parking - Commercial"
        },
        {
            "prompt": """Professional architectural photography of a premium Dubai shopping mall facade and entrance plaza at dusk. Large architectural LED floodlights (500W, black powder-coated, 420×535×180mm) mounted on the building facade, washing the modern glass and white stone exterior with brilliant warm white light (3000K). The massive fixtures create dramatic architectural uplighting and facade illumination. Landscaped entrance with palm trees, water features, pedestrian walkway, luxury shoppers. Background shows Dubai skyline. The professional-grade floodlights create stunning architectural accent lighting with wide beam coverage (90°). Ultra-realistic, 8K quality, premium retail architectural lighting installation.""",
            "filename": "la9403_retail_facade.jpg",
            "context": "Retail Facade Lighting - Premium Mall"
        }
    ],
    
    "LA9410": [
        {
            "prompt": """Professional architectural photography of luxury padel tennis courts in Dubai at night. Multiple black LED flood light fixtures (300W, 45000 lumens, 360×435×165mm size) mounted on tall 10-meter black perimeter masts surrounding 4 vibrant blue padel courts with yellow out-of-bounds areas. Each fixture is a medium-sized professional floodlight with visible heat dissipation design, creating bright uniform illumination (350+ lux) across all courts. Dubai skyline with illuminated skyscrapers in background, glass fence panels around courts, players actively playing, modern clubhouse with palm trees. The industrial flood lights provide excellent sports lighting with wide 90° beam angle and minimal glare. Cool white (6000K) LED light. Ultra-realistic, 8K quality, premium sports facility lighting showcase.""",
            "filename": "la9410_padel_courts_dubai.jpg",
            "context": "Padel Tennis Courts - Sports Facility"
        },
        {
            "prompt": """Professional architectural photography of an outdoor tennis court complex in Dubai at twilight. Black professional LED floodlights (300W, 45000 lumens each) mounted on 12-meter steel poles positioned around multiple hard court tennis courts with green and blue surfaces. The medium-sized industrial fixtures (360×435×165mm) with visible aluminum housing create bright even illumination (400+ lux) with 90° wide beam coverage. Modern tennis facility with net posts, line markings clearly visible, palm trees, Dubai modern residential towers in background, warm evening sky. The professional flood lights ensure optimal visibility for competitive play. Ultra-realistic, 8K quality, professional sports lighting installation.""",
            "filename": "la9410_tennis_courts.jpg",
            "context": "Tennis Courts - Sports Complex"
        }
    ],
    
    "LA9417": [
        {
            "prompt": """Professional architectural photography of a luxury hotel entrance canopy in Dubai at night. Compact modular black LED flood lights (50W, 7500 lumens, 270×107×85mm - small size) discreetly mounted under the modern steel and glass entrance canopy. The small fixtures are barely visible but create focused 30° accent lighting on the polished marble entrance, highlighting architectural details, hotel name signage, and decorative columns. Warm white light (3000K) creates welcoming ambiance. Luxury cars at valet area, uniformed staff, lush landscaping, modern Dubai architecture. The compact floodlights provide precise accent lighting without visual clutter. Ultra-realistic, 8K quality, premium hospitality lighting design.""",
            "filename": "la9417_hotel_entrance.jpg",
            "context": "Hotel Entrance Accent Lighting"
        },
        {
            "prompt": """Professional architectural photography of high-end retail boutique storefront in Dubai mall at evening. Small compact black LED flood lights (50W, 270×107×85mm size) mounted on narrow track rail above storefront windows, creating precise 15° narrow beam spotlighting on luxury fashion displays, mannequins, and window graphics. The tiny modular fixtures are discreetly positioned, creating dramatic spot illumination effects. Modern minimalist storefront design with floor-to-ceiling glass, brushed steel framing, pedestrians shopping, polished marble floors. The compact spot lights create focused retail display lighting with excellent color rendering (CRI 80+). Ultra-realistic, 8K quality, premium retail lighting showcase.""",
            "filename": "la9417_retail_display.jpg",
            "context": "Retail Display Spotlighting"
        }
    ],
    
    "LA9419": [
        {
            "prompt": """Professional architectural photography of a large international cricket stadium in Dubai at night during a match. Massive black industrial LED floodlight arrays (600W, 90000 lumens each, 485×590×200mm - large size) mounted on 20-meter tall lighting towers positioned at all four corners of the oval cricket ground. Each lighting tower has multiple large floodlight fixtures with visible heavy-duty aluminum housing and large front lenses, creating brilliant uniform illumination (1000+ lux) across the entire playing field. The cricket pitch, players in white uniforms, packed stadium seats, scoreboards all clearly visible. Dubai skyline in background. The massive professional sports floodlights create broadcast-quality illumination with excellent uniformity and color rendering. Cool white (6000K) light. Ultra-realistic, 8K quality, world-class stadium lighting installation.""",
            "filename": "la9419_cricket_stadium.jpg",
            "context": "Cricket Stadium - Broadcast Lighting"
        },
        {
            "prompt": """Professional architectural photography of a large outdoor industrial facility or logistics center in Dubai at night. Large industrial black LED flood lights (600W, 90000 lumens, 485×590×200mm size) mounted on tall steel poles (12-15m height) throughout the facility yard and loading areas. The massive fixtures with prominent heat sink fins create powerful wide-angle (90°) illumination (300+ lux) across the entire concrete yard, loading bays, container storage area. Forklifts operating, truck bays, steel warehouse buildings, organized layout. Background shows industrial zone with city lights. The heavy-duty floodlights provide excellent high-bay outdoor industrial lighting with DALI dimming integration. Cool white (6000K) efficient LED light. Ultra-realistic, 8K quality, industrial outdoor lighting installation.""",
            "filename": "la9419_industrial_facility.jpg",
            "context": "Industrial Facility - Yard Lighting"
        }
    ],
    
    "LA9420": [
        {
            "prompt": """Professional architectural photography of a premium outdoor landscape and garden plaza in Dubai at dusk. Medium-large black LED floodlights (350W, 60000 lumens, 370×465×170mm size) mounted on architectural poles (8m height) throughout the landscaped plaza, uplighting palm trees, decorative water features, and modern sculptural elements. The professional fixtures create dramatic uplighting effects and pathway illumination (150+ lux) with neutral white light (4000K). Contemporary Middle Eastern landscape design with geometric patterns, natural stone paving, modern seating areas, pedestrians enjoying the evening. Background shows modern Dubai architecture. The architectural floodlights create beautiful ambient and accent outdoor lighting. Ultra-realistic, 8K quality, luxury landscape lighting design.""",
            "filename": "la9420_landscape_plaza.jpg",
            "context": "Landscape Plaza - Uplighting"
        },
        {
            "prompt": """Professional architectural photography of a modern commercial building facade in Dubai Business Bay at night. Large architectural black LED flood lights (350W, 60000 lumens, 370×465×170mm size) mounted at ground level, grazing and washing the impressive white and glass tower facade with brilliant cool white light (5000K). The fixtures create dramatic architectural facade illumination highlighting the building's modern design features, glass panels, stone cladding. Wide 90° beam creates uniform facade coverage from ground to upper floors. Landscaped plaza below, pedestrian traffic, reflecting pools, Dubai skyline background. The professional architectural floodlights transform the building into a nighttime landmark. Ultra-realistic, 8K quality, premium architectural lighting showcase.""",
            "filename": "la9420_facade_wash.jpg",
            "context": "Building Facade Illumination"
        }
    ]
}


async def main():
    """Generate ALL ADLER images with benchmark-quality prompts"""
    
    output_dir = Path("/app/frontend/public/generated-applications/adler")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 90)
    print("🎨 REGENERATING ADLER FAMILY IMAGES - BENCHMARK QUALITY")
    print("   Following paddle court example: Realistic UAE applications with proper product representation")
    print("=" * 90)
    print()
    
    total_images = sum(len(scenarios) for scenarios in SCENARIOS.values())
    generated_count = 0
    
    # Generate images for each product
    for base_code, scenarios in SCENARIOS.items():
        product = PRODUCTS[base_code]
        print(f"\n{'='*90}")
        print(f"📦 {base_code} - {product['power']} - {product['lumens']}")
        print(f"{'='*90}")
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n📸 Image {i}/{len(scenarios)}: {scenario['context']}")
            output_path = output_dir / scenario['filename']
            
            success = await generate_image_dalle(scenario['prompt'], output_path)
            if success:
                generated_count += 1
            
            # Delay between requests to respect rate limits
            if generated_count < total_images:
                print(f"  ⏳ Waiting 4s before next generation...")
                await asyncio.sleep(4)
    
    print(f"\n{'='*90}")
    print(f"✅ IMAGE GENERATION COMPLETE: {generated_count}/{total_images} images created")
    print(f"{'='*90}")
    
    # Update database with new image URLs
    if generated_count > 0:
        print(f"\n💾 Updating database with application images...")
        mongo_url = os.getenv('MONGO_URL')
        client = AsyncIOMotorClient(mongo_url)
        db = client.lumibright
        
        for base_code, scenarios in SCENARIOS.items():
            product = PRODUCTS[base_code]
            app_images = []
            
            for scenario in scenarios:
                img_path = output_dir / scenario['filename']
                if img_path.exists():
                    app_images.append({
                        "url": f"/generated-applications/adler/{scenario['filename']}",
                        "context": scenario['context'],
                        "alt": f"{product['name']} installed in {scenario['context']}"
                    })
            
            if app_images:
                result = await db.products.update_one(
                    {"product_id": product['product_id']},
                    {"$set": {"application_images": app_images}}
                )
                print(f"   ✅ {base_code}: Updated with {len(app_images)} images (matched: {result.matched_count})")
        
        client.close()
        print(f"\n✅ Database update complete")
    
    print(f"\n{'='*90}")
    print(f"🎉 ADLER IMAGE REGENERATION COMPLETE")
    print(f"   All images now match benchmark quality with realistic UAE applications")
    print(f"{'='*90}")


if __name__ == "__main__":
    asyncio.run(main())
