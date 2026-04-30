"""
Form-factor-aware application image generation for 5 families.
Each group gets a unique image based on PHYSICAL FORM + SIZE + BEAM + APPLICATION.
"""
import asyncio, os, base64, uuid, re
import pymongo
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.chat import LlmChat, UserMessage

EMERGENT_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"
os.makedirs(IMAGE_DIR, exist_ok=True)

client = pymongo.MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

SYS_MSG = (
    "Generate photorealistic architectural photography. "
    "Never show visible light beams, cones, or rays in the air. "
    "Light is only visible through its effect on surfaces, atmosphere, and mood. "
    "Must look like a real photograph taken with a professional camera in a real completed building. "
    "The image should look like it belongs in Dezeen, ArchDaily, or Wallpaper magazine."
)

# ═══════════════════════════════════════════════════════════════════
# CALLEJON — Ceiling Recessed Light (round + square)
# ═══════════════════════════════════════════════════════════════════
CALLEJON_GROUPS = [
    {
        "slug": "callejon_round_tiny_pinhole",
        "label": "Round Tiny Pinhole (Ø45-54mm, 7-10W)",
        "match": {"family": "CALLEJON", "dimension": {"$regex": "Ø(4[5-9]|5[0-4])"}},
        "prompt": (
            "A real photograph of a high-end jewelry boutique. The ceiling has barely visible tiny round "
            "pinhole apertures — each one only 45mm across, just a small dark dot in smooth white plaster. "
            "These tiny fixtures cast precise focused warm 2700K pools of light onto glass jewelry vitrines below. "
            "The apertures are so small they almost disappear into the ceiling. "
            "Black granite counter, oak cabinetry, terrazzo floor, brass fixtures. "
            "Shot on Canon R5, 24mm, for Architectural Digest."
        )
    },
    {
        "slug": "callejon_round_small_accent",
        "label": "Round Small (Ø60-85mm, 9-10W, narrow beam)",
        "match": {"family": "CALLEJON", "dimension": {"$regex": "Ø(5[5-9]|6[0-9]|7[0-6]|8[0-9]|9[0-5])x(6[5-9]|7[0-9]|8[0-9]|9[0-9])"}},
        "prompt": (
            "A real photograph of a contemporary art museum gallery. The high white ceiling has compact round "
            "recessed downlights — each aperture about 70mm diameter, cleanly trimmed in white or black. "
            "They provide focused narrow-beam accent light on individual paintings and sculptures. "
            "The artwork is beautifully illuminated with high CRI 4000K light. "
            "Polished concrete floor, concrete columns, motion-blurred visitors. "
            "Shot on Phase One IQ4, wide angle, for ArchDaily."
        )
    },
    {
        "slug": "callejon_round_medium_downlight",
        "label": "Round Medium (Ø82-100mm, 14-25W)",
        "match": {"family": "CALLEJON", "structured_specs.Physical.Cut-out Size": {"$regex": "Ø(8[2-9]|9[0-9]|100)"}},
        "prompt": (
            "A real photograph of an upscale restaurant dining room. The ceiling has medium-sized round "
            "recessed downlights — each aperture about 90-100mm across with a clean white trim ring. "
            "Each table has its own dedicated downlight providing warm 2700K focused illumination. "
            "White tablecloths glow softly, food looks beautiful. Stone accent wall, oak herringbone floor, "
            "leather banquette seating. Guests dining, wine glasses sparkling. "
            "Shot by professional food photographer for Condé Nast Traveller."
        )
    },
    {
        "slug": "callejon_round_large_highpower",
        "label": "Round Large (Ø128mm, 32W)",
        "match": {"family": "CALLEJON", "structured_specs.Physical.Cut-out Size": {"$regex": "Ø128"}},
        "prompt": (
            "A real photograph of a grand corporate reception lobby with 5-meter ceiling. "
            "The ceiling has large round recessed downlights — each aperture about 128mm across, "
            "clearly visible as substantial round openings in the white plaster ceiling. "
            "They provide powerful warm 3000K illumination flooding down to the stone lobby floor. "
            "Curved timber reception desk, living green wall, floor-to-ceiling glass facade. "
            "People in business attire walking through. Shot by Hufton+Crow for Foster+Partners."
        )
    },
    {
        "slug": "callejon_square_accent",
        "label": "Square (60-100mm, 10-25W)",
        "match": {"family": "CALLEJON", "structured_specs.Physical.Cut-out Size": {"$regex": "x\\d+mm$"}},
        "prompt": (
            "A real photograph of a modern minimalist office with clean suspended ceiling grid. "
            "The ceiling has square recessed downlights — each with a precise square trim "
            "flush with the ceiling tile. The square apertures give a geometric, architectural look. "
            "Bright 4000K neutral light evenly illuminates standing desks with monitors, meeting pods, "
            "and a glass-walled conference room. Oak desks, indoor plants, ergonomic chairs. "
            "Shot on Canon R5, tilt-shift lens, for ArchDaily."
        )
    },
]

# ═══════════════════════════════════════════════════════════════════
# TRESCO — Track-mounted Spot Lights
# ═══════════════════════════════════════════════════════════════════
TRESCO_GROUPS = [
    {
        "slug": "tresco_small_track_spot",
        "label": "Small Track Spot (7-10W, compact body)",
        "match": {"family": "TRESCO", "power_numeric": {"$lte": 10}},
        "prompt": (
            "A real photograph of a boutique clothing store with track lighting. "
            "A slim black ceiling track carries small compact adjustable spotlights — "
            "each head only about 80mm long, cylindrical, minimal design. "
            "They cast warm 3000K focused accent light on cashmere sweaters and silk scarves "
            "displayed on light oak tables. The track and fixtures are visible but elegant. "
            "White walls, concrete floor, brass clothing rails. Intimate boutique atmosphere. "
            "Shot for Wallpaper magazine."
        )
    },
    {
        "slug": "tresco_medium_track_spot",
        "label": "Medium Track Spot (12-16W)",
        "match": {"family": "TRESCO", "power_numeric": {"$gt": 10, "$lte": 16}},
        "prompt": (
            "A real photograph of a contemporary art gallery with track-mounted spotlights. "
            "Black ceiling tracks carry medium-sized adjustable spot heads — "
            "each about 110mm, cylindrical with visible cooling fins. "
            "They're aimed at large paintings and installations on white walls, "
            "providing bright 4000K accent light with excellent CRI. "
            "Polished concrete floor, high 4m ceiling, visitors viewing art. "
            "The track system is architectural and minimal. Shot for Dezeen."
        )
    },
    {
        "slug": "tresco_large_track_spot",
        "label": "Large Track Spot (20-30W, large body)",
        "match": {"family": "TRESCO", "power_numeric": {"$gt": 16}},
        "prompt": (
            "A real photograph of a luxury furniture showroom with professional track lighting. "
            "Ceiling-mounted tracks carry large powerful spot heads — "
            "each about 130-150mm, substantial cylindrical fixtures with adjustable aiming. "
            "They flood display vignettes with bright 3000K light — a designer sofa, "
            "a dining table setting, a bedroom suite. Each zone brightly lit. "
            "High 5m ceiling, polished concrete floor, timber display platforms. "
            "Shot by professional commercial photographer."
        )
    },
]

# ═══════════════════════════════════════════════════════════════════
# DIYAS-R — Linear strips + cube spots
# ═══════════════════════════════════════════════════════════════════
DIYAS_GROUPS = [
    {
        "slug": "diyas_r_cube_spot",
        "label": "Cube Spot (40-60mm, 8-18W)",
        "match": {"family": "DIYAS-R", "dimension": {"$regex": "(40x40|60x60)"}},
        "prompt": (
            "A real photograph of a high-end retail display window. "
            "Tiny cube-shaped surface-mounted spots — each about 40-60mm, barely visible — "
            "are installed on a ceiling rail, providing focused adjustable accent light "
            "onto luxury handbags and watches on glass shelves. "
            "The miniature fixtures are almost invisible against the dark display ceiling. "
            "Clean black background, glass shelving, dramatic focused pools on products. "
            "Shot for luxury retail design magazine."
        )
    },
    {
        "slug": "diyas_r_short_linear",
        "label": "Short Linear Bar (280-560mm, 7-14W)",
        "match": {"family": "DIYAS-R", "power_numeric": {"$lte": 14}},
        "prompt": (
            "A real photograph of a luxury kitchen with under-cabinet linear LED bars. "
            "Short linear light strips about 300-500mm long are mounted under wall cabinets, "
            "casting even warm 3000K light across the marble countertop work surface. "
            "The slim aluminum profile of each bar is visible, clean and minimal. "
            "White shaker cabinets, marble backsplash, brass tap, fresh herbs. "
            "Bright task lighting for food prep. Shot for Elle Decoration."
        )
    },
    {
        "slug": "diyas_r_medium_linear",
        "label": "Medium Linear Bar (600-1120mm, 10-28W)",
        "match": {"family": "DIYAS-R", "power_numeric": {"$gt": 14, "$lte": 28}},
        "prompt": (
            "A real photograph of a modern hotel reception desk. "
            "Medium-length linear LED bars about 600-1000mm are surface-mounted under "
            "a floating timber shelf above the reception, providing bright even 4000K illumination "
            "on the check-in counter below. The sleek aluminum profiles are visible as thin lines. "
            "Stone desk, leather chairs, marble floor, branded signage. "
            "Shot for hospitality design magazine."
        )
    },
    {
        "slug": "diyas_r_long_linear",
        "label": "Long Linear Bar (2240mm, 56W)",
        "match": {"family": "DIYAS-R", "power_numeric": {"$gt": 28}},
        "prompt": (
            "A real photograph of a modern commercial corridor with long continuous linear LED bars. "
            "A 2-meter-long slim surface-mounted linear fixture runs along the ceiling center, "
            "providing bright uniform 4000K illumination along the full length of a clean corridor. "
            "The slim aluminum profile creates a crisp line of light architecture. "
            "White walls, timber floor, fire doors at the end. "
            "Shot for ArchDaily commercial interiors."
        )
    },
]

# ═══════════════════════════════════════════════════════════════════
# ASTRO — Cylindrical surface-mounted spots
# ═══════════════════════════════════════════════════════════════════
ASTRO_GROUPS = [
    {
        "slug": "astro_micro_cylinder",
        "label": "Micro Cylinder (Ø35mm, 7W)",
        "match": {"family": "ASTRO", "power_numeric": 7},
        "prompt": (
            "A real photograph of a luxury walk-in wardrobe/closet. "
            "Tiny cylindrical surface-mounted spotlights — each only 35mm diameter, "
            "like slim black or white tubes projecting from the ceiling — "
            "provide focused warm 2700K accent light on clothing racks and shoe shelves. "
            "The micro cylinders are elegant and barely noticeable. "
            "Built-in oak wardrobes, glass display shelves, velvet-lined drawers, full-length mirror. "
            "Shot for Architectural Digest."
        )
    },
    {
        "slug": "astro_small_cylinder",
        "label": "Small Cylinder (Ø45mm, 10W)",
        "match": {"family": "ASTRO", "power_numeric": 10},
        "prompt": (
            "A real photograph of a luxury boutique hotel room. "
            "Small cylindrical surface-mounted ceiling spots — each about 45mm diameter, "
            "slim white tubes projecting 100mm from the ceiling — provide focused warm 3000K "
            "accent light on artwork above the headboard and on the bedside reading area. "
            "The small cylinders are clean and architecturally minimal. "
            "Crisp white linen, walnut headboard, wool carpet, curtained window. "
            "Shot for Design Hotels."
        )
    },
    {
        "slug": "astro_medium_cylinder",
        "label": "Medium Cylinder (Ø54-55mm, 12-15W)",
        "match": {"family": "ASTRO", "power_numeric": {"$in": [12, 15]}},
        "prompt": (
            "A real photograph of a high-end wine bar interior. "
            "Medium cylindrical surface-mounted ceiling spots — each about 55mm diameter, "
            "matte black tubes projecting from a dark painted ceiling — "
            "provide focused warm accent light on the wine bottle display wall and bar counter. "
            "The cylinders have a professional, gallery-like quality. "
            "Wine bottles glowing, timber bar, leather stools, stone walls. "
            "Shot for Condé Nast Traveller."
        )
    },
    {
        "slug": "astro_large_cylinder",
        "label": "Large Cylinder (Ø62mm, 20W)",
        "match": {"family": "ASTRO", "power_numeric": 20},
        "prompt": (
            "A real photograph of a premium automotive dealership showroom. "
            "Large cylindrical surface-mounted ceiling spots — each about 62mm diameter, "
            "substantial matte white tubes with visible heat sinks — "
            "provide powerful 4000K flood light down onto displayed luxury vehicles. "
            "The large fixtures deliver high-output commercial-grade illumination. "
            "Polished floor, glass walls, branded reception, cars gleaming under bright light. "
            "Shot for automotive dealership design publication."
        )
    },
]

# ═══════════════════════════════════════════════════════════════════
# FILLY — Surface-mounted compact spots
# ═══════════════════════════════════════════════════════════════════
FILLY_GROUPS = [
    {
        "slug": "filly_tiny_minispot",
        "label": "Tiny Mini Spot (65mm, 7W)",
        "match": {"family": "FILLY", "power_numeric": 7},
        "prompt": (
            "A real photograph of a luxury residential bookshelf wall. "
            "Tiny surface-mounted mini spots — each about 65mm, compact little cylinders — "
            "are installed on the ceiling near the wall, casting focused warm 2700K accent light "
            "down onto art books, ceramics, and decorative objects on oak shelves. "
            "The miniature fixtures are subtle and decorative. "
            "Mid-century furniture, wool rug, linen sofa, curated art. "
            "Shot for Kinfolk or Cereal magazine."
        )
    },
    {
        "slug": "filly_small_cubic",
        "label": "Small Cubic (70-80mm, 9-12W)",
        "match": {"family": "FILLY", "power_numeric": {"$in": [9, 12]}},
        "prompt": (
            "A real photograph of a boutique cafe interior. "
            "Small cubic surface-mounted ceiling spots — about 70-80mm, compact boxes or short cylinders — "
            "provide warm focused 3000K accent light on the counter display of pastries and coffee equipment. "
            "The fixtures have a charming, slightly industrial aesthetic visible on the exposed ceiling. "
            "Timber counter, marble pastry display, espresso machine, chalkboard menu. "
            "Morning light from large windows. Shot for Monocle Cafe Guide."
        )
    },
    {
        "slug": "filly_medium_surface",
        "label": "Medium Surface Spot (90mm, 11W, adjustable)",
        "match": {"family": "FILLY", "power_numeric": 11},
        "prompt": (
            "A real photograph of a modern design showroom. "
            "Medium surface-mounted ceiling spots — about 90mm, cylindrical with adjustable tilt heads — "
            "are surface-mounted on a white ceiling, providing 3000K accent light onto "
            "designer furniture pieces and lighting fixtures on display. "
            "Each fixture head is tilted to aim at a different product. "
            "Polished concrete floor, white walls, mid-century furniture, pendant lamps. "
            "Shot for Dezeen Showroom."
        )
    },
    {
        "slug": "filly_elongated_bar",
        "label": "Elongated Bar Spot (135-170mm, 6-9W)",
        "match": {"family": "FILLY", "power_numeric": {"$in": [6, 6.2]}},
        "prompt": (
            "A real photograph of a luxury hotel bathroom vanity area. "
            "Elongated slim surface-mounted spots — about 135mm long, rectangular profile — "
            "are mounted on the ceiling above the vanity mirror, providing bright even 4000K task light "
            "for grooming. The elongated form creates a linear accent on the ceiling. "
            "Double basins in marble, large mirror, white towels, glass shower enclosure. "
            "Bright, clean, spa-like atmosphere. Shot for Elle Decoration."
        )
    },
]

ALL_GROUPS = CALLEJON_GROUPS + TRESCO_GROUPS + DIYAS_GROUPS + ASTRO_GROUPS + FILLY_GROUPS

async def generate_all():
    total = len(ALL_GROUPS)
    print(f"{'='*60}")
    print(f"Generating {total} form-factor-specific application images")
    print(f"{'='*60}")
    
    results = []
    for i, group in enumerate(ALL_GROUPS):
        slug = group["slug"]
        filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
        
        # Skip if exists
        if os.path.exists(filepath):
            print(f"\n[{i+1}/{total}] SKIP (exists): {slug}")
            continue
        
        print(f"\n[{i+1}/{total}] {group['label']}")
        print(f"  slug: {slug}")
        
        try:
            chat = LlmChat(
                api_key=EMERGENT_KEY,
                session_id=f"ff-{uuid.uuid4().hex[:8]}",
                system_message=SYS_MSG
            )
            chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])
            
            msg = UserMessage(text=f"Create: {group['prompt']}")
            text, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                img_data = base64.b64decode(images[0]['data'])
                with open(filepath, "wb") as f:
                    f.write(img_data)
                
                img_path = f"/product-images/application/{slug}.png"
                
                # Map to matching products
                query = group["match"]
                result = db.products.update_many(query, {"$addToSet": {"images": img_path}})
                
                results.append({
                    "slug": slug,
                    "path": img_path,
                    "products_matched": result.modified_count,
                    "size": len(img_data)
                })
                print(f"  OK: {len(img_data)} bytes -> {result.modified_count} products")
            else:
                print(f"  WARNING: No image returned")
                if text:
                    print(f"  Text: {str(text)[:100]}")
        except Exception as e:
            print(f"  ERROR: {e}")
    
    print(f"\n{'='*60}")
    print(f"COMPLETE: {len(results)}/{total} images generated")
    for r in results:
        print(f"  {r['slug']}: {r['products_matched']} products ({r['size']} bytes)")
    
    return results

asyncio.run(generate_all())
