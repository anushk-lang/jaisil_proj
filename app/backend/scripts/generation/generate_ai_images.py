"""
Batch AI Image Generation Script for LumiBright Applications
Generates 45+ photorealistic architectural lighting images using OpenAI gpt-image-1
"""

import asyncio
import json
import os
import base64
from pathlib import Path
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

# Load environment variables
load_dotenv()

# Image prompts from design guidelines
IMAGE_PROMPTS = [
    {
        "id": "OFF-01",
        "application": "offices",
        "zone": "workstations",
        "shot": "primary",
        "prompt": "Dubai premium open-plan office with warm oak workstations and acoustic ceiling baffles, human-centric tunable white lighting showing a 4000K neutral daytime scene, low glare downlights and soft indirect cove perimeter glow, photorealistic architectural lighting visualization, clean verticals, 24mm wide angle, no people faces, no text"
    },
    {
        "id": "OFF-02",
        "application": "offices",
        "zone": "workstations",
        "shot": "alternate",
        "prompt": "Same Dubai premium open-plan office, evening circadian scene at 3000K warm light, desk task lighting highlights, subtle wallwash on microcement columns, photorealistic, 24mm wide angle, no text, no logos"
    },
    {
        "id": "OFF-03",
        "application": "offices",
        "zone": "meeting-rooms",
        "shot": "primary",
        "prompt": "High-end Dubai corporate meeting room with travertine feature wall, linear pendant lighting with low glare optics, dimmable scene at 3500K, wallwash revealing stone texture, reflections controlled, photorealistic architectural lighting render, 24mm lens, no signage"
    },
    {
        "id": "OFF-04",
        "application": "offices",
        "zone": "reception",
        "shot": "primary",
        "prompt": "Luxury Dubai office reception with curved desk in brushed bronze, halo backlit wall panel, concealed cove lighting, high uniformity indirect glow, warm 3000K, photorealistic, clean composition, no text"
    },
    {
        "id": "OFF-05",
        "application": "offices",
        "zone": "collaborative-lounge",
        "shot": "primary",
        "prompt": "Dubai premium collaboration lounge with modular seating, acoustic lighting feature (luminous acoustic panels), soft diffuse indirect light, accent grazing on ribbed wood wall, 3000K warm, photorealistic architectural lighting visualization, 24mm"
    },
    {
        "id": "HOS-01",
        "application": "hospitality",
        "zone": "lobby",
        "shot": "primary",
        "prompt": "Dubai luxury hotel lobby with double-height atrium, dramatic cove lighting and chandelier-like linear sculpture, warm 2700K ambient with layered accent spots on palm-inspired textures, glossy marble but controlled reflections, photorealistic, 24mm lens, no people"
    },
    {
        "id": "HOS-02",
        "application": "hospitality",
        "zone": "lobby",
        "shot": "detail",
        "prompt": "Close-up detail of wallwash lighting revealing travertine texture in Dubai hotel lobby, soft shadows, warm 2700K, photorealistic macro architectural lighting photo style, no text"
    },
    {
        "id": "HOS-03",
        "application": "hospitality",
        "zone": "guest-corridor",
        "shot": "primary",
        "prompt": "High-end Dubai hotel guest corridor with continuous cove lighting, low glare downlights, subtle floor-level guidance lighting, warm 2700K, plush materials, photorealistic architectural lighting visualization, 24mm lens"
    },
    {
        "id": "HOS-04",
        "application": "hospitality",
        "zone": "restaurant",
        "shot": "primary",
        "prompt": "Dubai fine dining restaurant with layered lighting: warm pendants over tables, soft indirect ceiling glow, accent spots on art niches, 2700K, high CRI feel, photorealistic, no text"
    },
    {
        "id": "HOS-05",
        "application": "hospitality",
        "zone": "spa",
        "shot": "primary",
        "prompt": "Dubai spa relaxation room with indirect cove lighting, very soft gradients of illumination, warm 2700K, hidden sources, tranquil mood, photorealistic architectural lighting visualization, 24mm lens"
    },
    {
        "id": "RET-01",
        "application": "retail",
        "zone": "feature-display",
        "shot": "primary",
        "prompt": "Dubai premium retail boutique with wall-integrated linear lighting and adjustable accent spotlights highlighting feature display, neutral 3500K, high contrast but controlled glare, photorealistic, 24mm lens, no brand logos"
    },
    {
        "id": "RET-02",
        "application": "retail",
        "zone": "aisles",
        "shot": "primary",
        "prompt": "Luxury retail aisle with continuous linear ceiling light, uniform vertical illumination on shelving, UGR-controlled optics, neutral 4000K, photorealistic architectural lighting visualization, no text"
    },
    {
        "id": "RET-03",
        "application": "retail",
        "zone": "cash-wrap",
        "shot": "primary",
        "prompt": "Dubai boutique checkout counter with soft indirect ceiling wash, accent halo behind counter, warm 3000K, brushed bronze + microcement surfaces, photorealistic, no signage"
    },
    {
        "id": "RET-04",
        "application": "retail",
        "zone": "fitting-rooms",
        "shot": "primary",
        "prompt": "Premium fitting room corridor with vertical mirror lighting designed for accurate color rendering, CRI 95 look, 3500K neutral, soft shadow control, photorealistic lighting visualization, no text"
    },
    {
        "id": "RET-05",
        "application": "retail",
        "zone": "window-display",
        "shot": "primary",
        "prompt": "Dubai storefront window display at dusk with accent lighting, grazing on textured backdrop, warm 3000K, reflections controlled, photorealistic, no brand text"
    },
    {
        "id": "EDU-01",
        "application": "education",
        "zone": "classroom",
        "shot": "primary",
        "prompt": "Modern Dubai international school classroom with human-centric tunable white lighting, 5000K alert daytime scene, uniform desk illumination, low glare optics, photorealistic architectural lighting visualization, 24mm lens"
    },
    {
        "id": "EDU-02",
        "application": "education",
        "zone": "classroom",
        "shot": "alternate",
        "prompt": "Same classroom but calm focus scene at 3500K, softer indirect ceiling wash, photorealistic, no text"
    },
    {
        "id": "EDU-03",
        "application": "education",
        "zone": "library",
        "shot": "primary",
        "prompt": "Dubai school library with warm oak shelving, vertical wallwash lighting for book spines, reading tables with low glare pendants, 3500K, photorealistic lighting visualization"
    },
    {
        "id": "EDU-04",
        "application": "education",
        "zone": "lecture-hall",
        "shot": "primary",
        "prompt": "University lecture hall with indirect cove lighting and step lighting, balanced 4000K, audience area softly lit, photorealistic architectural lighting visualization, no signage"
    },
    {
        "id": "EDU-05",
        "application": "education",
        "zone": "corridor",
        "shot": "primary",
        "prompt": "Educational corridor with continuous linear lighting, wayfinding accent at doors, neutral 4000K, low glare, photorealistic, no text"
    },
    {
        "id": "HEA-01",
        "application": "healthcare",
        "zone": "patient-room",
        "shot": "primary",
        "prompt": "Dubai premium hospital patient room with human-centric lighting: daytime 5000K + soft indirect cove, clean clinical materials, glare controlled, photorealistic architectural lighting visualization, no people faces"
    },
    {
        "id": "HEA-02",
        "application": "healthcare",
        "zone": "patient-room",
        "shot": "night",
        "prompt": "Same patient room night scene: very low-level amber guidance lighting near floor, warm 2200K feel, calm environment, photorealistic, no text"
    },
    {
        "id": "HEA-03",
        "application": "healthcare",
        "zone": "nurse-station",
        "shot": "primary",
        "prompt": "Healthcare nurse station with uniform task lighting, low glare linear luminaires, neutral 4000K, clean microcement + matte white surfaces, photorealistic"
    },
    {
        "id": "HEA-04",
        "application": "healthcare",
        "zone": "waiting-area",
        "shot": "primary",
        "prompt": "Hospital waiting area with warm indirect ceiling lighting and accent wallwash, calming 3500K, comfortable seating, photorealistic, no text"
    },
    {
        "id": "HEA-05",
        "application": "healthcare",
        "zone": "corridor",
        "shot": "primary",
        "prompt": "Healthcare corridor with continuous cove lighting and low glare downlights, uniform vertical illumination, neutral 4000K, photorealistic"
    },
    {
        "id": "RES-01",
        "application": "residential",
        "zone": "living-room",
        "shot": "primary",
        "prompt": "Dubai luxury residential living room with concealed cove lighting, warm 2700K, grazing light on textured plaster wall, high CRI mood, photorealistic architectural lighting visualization"
    },
    {
        "id": "RES-02",
        "application": "residential",
        "zone": "kitchen",
        "shot": "primary",
        "prompt": "Premium Dubai kitchen with under-cabinet task lighting, neutral 3500K, soft ceiling wash, reflections controlled on stone countertop, photorealistic"
    },
    {
        "id": "RES-03",
        "application": "residential",
        "zone": "bedroom",
        "shot": "primary",
        "prompt": "Dubai luxury bedroom with indirect headboard backlighting and soft cove perimeter glow, very warm 2400K evening scene, photorealistic, no text"
    },
    {
        "id": "RES-04",
        "application": "residential",
        "zone": "bathroom",
        "shot": "primary",
        "prompt": "High-end bathroom with mirror lighting for accurate skin tones, CRI 95 look, neutral 3500K, soft ceiling wash, photorealistic, no signage"
    },
    {
        "id": "RES-05",
        "application": "residential",
        "zone": "corridor",
        "shot": "primary",
        "prompt": "Residential corridor with linear slot lighting and wallwash on art niches, warm 2700K, premium materials, photorealistic"
    },
    {
        "id": "IND-01",
        "application": "industrial",
        "zone": "warehouse",
        "shot": "primary",
        "prompt": "Modern Dubai logistics warehouse with high-bay lighting, uniform illumination, neutral 5000K, glare control, clean industrial architecture, photorealistic architectural lighting visualization"
    },
    {
        "id": "IND-02",
        "application": "industrial",
        "zone": "production-line",
        "shot": "primary",
        "prompt": "Industrial production line with linear task lighting, high uniformity, 5000K, safety-focused scene, photorealistic, no text"
    },
    {
        "id": "IND-03",
        "application": "industrial",
        "zone": "quality-control",
        "shot": "primary",
        "prompt": "Quality control station with high CRI lighting for inspection, neutral 4000K, controlled shadows, photorealistic"
    },
    {
        "id": "IND-04",
        "application": "industrial",
        "zone": "loading-bay",
        "shot": "primary",
        "prompt": "Loading bay with robust outdoor-rated luminaires, neutral 5000K, crisp visibility, photorealistic"
    },
    {
        "id": "IND-05",
        "application": "industrial",
        "zone": "office",
        "shot": "primary",
        "prompt": "Small industrial admin office with human-centric tunable lighting, 4000K, acoustic panels, photorealistic"
    },
    {
        "id": "OUT-01",
        "application": "outdoor",
        "zone": "facade-wall-grazing",
        "shot": "primary",
        "prompt": "Dubai modern building facade at night with precise wall grazing light revealing stone texture, warm 3000K, minimal light spill, photorealistic architectural night photography style, no text"
    },
    {
        "id": "OUT-02",
        "application": "outdoor",
        "zone": "pathways",
        "shot": "primary",
        "prompt": "Outdoor pathway in Dubai landscape with low-level bollard lighting, warm 2700K, glare controlled, desert plants, photorealistic night scene"
    },
    {
        "id": "OUT-03",
        "application": "outdoor",
        "zone": "parking",
        "shot": "primary",
        "prompt": "Parking area lighting with high uniformity and safety, neutral 4000K, minimal glare, photorealistic"
    },
    {
        "id": "OUT-04",
        "application": "outdoor",
        "zone": "canopy",
        "shot": "primary",
        "prompt": "Architectural canopy lighting under a hotel drop-off in Dubai, concealed linear luminaires, warm 3000K, photorealistic night photography style"
    },
    {
        "id": "OUT-05",
        "application": "outdoor",
        "zone": "public-plaza",
        "shot": "primary",
        "prompt": "Dubai public plaza at dusk with layered lighting: step lights, tree uplights, soft ambient glow, warm 3000K, photorealistic"
    },
    {
        "id": "WOR-01",
        "application": "worship",
        "zone": "prayer-hall",
        "shot": "primary",
        "prompt": "Contemporary Dubai worship hall interior with indirect cove lighting, soft wallwash on geometric patterns, warm 2700K, serene atmosphere, photorealistic architectural lighting visualization, no text"
    },
    {
        "id": "WOR-02",
        "application": "worship",
        "zone": "entry",
        "shot": "primary",
        "prompt": "Worship entry space with halo backlit feature wall and soft downlights, warm 3000K, premium materials, photorealistic"
    },
    {
        "id": "WOR-03",
        "application": "worship",
        "zone": "ablution-area",
        "shot": "primary",
        "prompt": "Ablution area with glare-controlled downlights and uniform vertical illumination, neutral 3500K, clean stone finishes, photorealistic"
    },
    {
        "id": "WOR-04",
        "application": "worship",
        "zone": "corridors",
        "shot": "primary",
        "prompt": "Worship facility corridor with continuous cove lighting and subtle floor guidance, warm 2700K, photorealistic"
    },
    {
        "id": "WOR-05",
        "application": "worship",
        "zone": "exterior",
        "shot": "primary",
        "prompt": "Exterior night scene of a contemporary worship building in Dubai with facade wallwash and grazing light, warm 3000K, minimal spill, photorealistic"
    }
]

# Hero images for each application
HERO_PROMPTS = [
    {
        "id": "OFF-HERO",
        "application": "offices",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Dubai premium corporate office panoramic view showing multiple lighting zones: workstations with human-centric lighting, cove perimeter glow, acoustic ceiling features, clean modern architecture, photorealistic architectural lighting visualization, 24mm wide angle, no people faces, no text, golden hour natural light mixed with artificial"
    },
    {
        "id": "HOS-HERO",
        "application": "hospitality",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Dubai luxury hotel lobby panoramic view with dramatic lighting: double-height atrium, cove lighting, accent spots, warm 2700K layered illumination, marble and bronze finishes, photorealistic architectural photography, no people, no text"
    },
    {
        "id": "RET-HERO",
        "application": "retail",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Dubai premium retail boutique interior panorama showing sophisticated lighting design: accent spots on displays, uniform aisle lighting, feature wall with grazing light, neutral 3500K, photorealistic, no brand logos, no text"
    },
    {
        "id": "EDU-HERO",
        "application": "education",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Modern Dubai international school interior panorama with human-centric tunable white lighting, showing classroom and common areas, neutral to warm lighting zones, photorealistic architectural lighting visualization, no people faces, no text"
    },
    {
        "id": "HEA-HERO",
        "application": "healthcare",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Dubai premium healthcare facility panorama showing patient room with circadian lighting, clean clinical design, indirect cove lighting, neutral to warm zones, photorealistic architectural lighting visualization, no people, no text"
    },
    {
        "id": "RES-HERO",
        "application": "residential",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Dubai luxury residential interior panorama with concealed lighting: cove glow, wallwash on texture, warm 2700K, high-end materials, photorealistic architectural lighting visualization, no text"
    },
    {
        "id": "IND-HERO",
        "application": "industrial",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Modern Dubai industrial facility with high-bay lighting, uniform illumination, clean architecture, 5000K neutral, photorealistic architectural lighting visualization, no text"
    },
    {
        "id": "OUT-HERO",
        "application": "outdoor",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Dubai building exterior at night showing facade grazing, pathway lighting, landscape accent lights, warm 3000K, photorealistic architectural night photography, no text"
    },
    {
        "id": "WOR-HERO",
        "application": "worship",
        "zone": "hero",
        "shot": "hero",
        "prompt": "Contemporary Dubai worship building interior panorama with soft indirect lighting, cove glow, geometric pattern wallwash, warm 2700K, serene atmosphere, photorealistic architectural lighting visualization, no text"
    }
]

# Combine all prompts
ALL_PROMPTS = IMAGE_PROMPTS + HERO_PROMPTS

async def generate_single_image(image_gen, prompt_data, output_dir):
    """Generate a single image and save it"""
    try:
        print(f"\n🎨 Generating {prompt_data['id']}...")
        print(f"   App: {prompt_data['application']} | Zone: {prompt_data['zone']}")
        
        # Generate image
        images = await image_gen.generate_images(
            prompt=prompt_data['prompt'],
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            # Create directory structure
            app_dir = output_dir / prompt_data['application'] / prompt_data['zone']
            app_dir.mkdir(parents=True, exist_ok=True)
            
            # Save image
            filename = f"{prompt_data['shot']}.png"
            filepath = app_dir / filename
            
            with open(filepath, "wb") as f:
                f.write(images[0])
            
            print(f"   ✅ Saved to: {filepath}")
            
            return {
                "id": prompt_data['id'],
                "application": prompt_data['application'],
                "zone": prompt_data['zone'],
                "shot": prompt_data['shot'],
                "path": str(filepath.relative_to(output_dir.parent.parent)),
                "url": f"/ai/applications/{prompt_data['application']}/{prompt_data['zone']}/{filename}",
                "alt": f"{prompt_data['application'].title()} - {prompt_data['zone'].replace('-', ' ').title()} lighting showcase",
                "success": True
            }
        else:
            print(f"   ❌ No image generated")
            return {
                "id": prompt_data['id'],
                "success": False,
                "error": "No image returned"
            }
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return {
            "id": prompt_data['id'],
            "success": False,
            "error": str(e)
        }

async def generate_all_images():
    """Generate all images in batches"""
    # Initialize image generator
    api_key = os.environ.get('OPENAI_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
    if not api_key:
        raise ValueError("No API key found. Set OPENAI_API_KEY or EMERGENT_LLM_KEY")
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    
    # Set up output directory
    output_dir = Path("/app/frontend/public/ai/applications")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"🚀 Starting AI Image Generation")
    print(f"{'='*60}")
    print(f"Total images to generate: {len(ALL_PROMPTS)}")
    print(f"Output directory: {output_dir}")
    print(f"{'='*60}\n")
    
    # Generate images with rate limiting (to avoid API throttling)
    results = []
    batch_size = 5  # Generate 5 at a time
    delay_between_batches = 10  # 10 seconds between batches
    
    for i in range(0, len(ALL_PROMPTS), batch_size):
        batch = ALL_PROMPTS[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(ALL_PROMPTS) + batch_size - 1) // batch_size
        
        print(f"\n📦 Batch {batch_num}/{total_batches}")
        print(f"{'='*60}")
        
        # Generate batch concurrently
        batch_results = await asyncio.gather(
            *[generate_single_image(image_gen, prompt, output_dir) for prompt in batch],
            return_exceptions=True
        )
        
        results.extend(batch_results)
        
        # Delay between batches (except after last batch)
        if i + batch_size < len(ALL_PROMPTS):
            print(f"\n⏳ Waiting {delay_between_batches}s before next batch...")
            await asyncio.sleep(delay_between_batches)
    
    # Save manifest
    manifest = {
        "generated_at": asyncio.get_event_loop().time(),
        "total_images": len(ALL_PROMPTS),
        "successful": sum(1 for r in results if isinstance(r, dict) and r.get('success')),
        "failed": sum(1 for r in results if isinstance(r, dict) and not r.get('success')),
        "images": [r for r in results if isinstance(r, dict)]
    }
    
    manifest_path = output_dir / "manifest.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"✨ Generation Complete!")
    print(f"{'='*60}")
    print(f"✅ Successful: {manifest['successful']}")
    print(f"❌ Failed: {manifest['failed']}")
    print(f"📄 Manifest saved to: {manifest_path}")
    print(f"{'='*60}\n")
    
    # Print failed images if any
    failed = [r for r in results if isinstance(r, dict) and not r.get('success')]
    if failed:
        print("\n⚠️  Failed Images:")
        for f in failed:
            print(f"   - {f['id']}: {f.get('error', 'Unknown error')}")
    
    return manifest

if __name__ == "__main__":
    asyncio.run(generate_all_images())
