"""
Batch application image generator — processes top families with consolidated power bands.
Groups similar wattages to avoid generating 25 images for one family.
"""
import asyncio, os, base64, uuid, math
import pymongo
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.chat import LlmChat, UserMessage

EMERGENT_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"
os.makedirs(IMAGE_DIR, exist_ok=True)

client = pymongo.MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

# ─── Power band consolidation ───
POWER_BANDS = [
    (0, 3, "micro"),      # Micro accent
    (3, 7, "small"),      # Small accent
    (7, 12, "compact"),   # Compact
    (12, 20, "medium"),   # Medium
    (20, 35, "standard"), # Standard
    (35, 60, "large"),    # Large
    (60, 200, "xlarge"),  # Extra large
]

def get_band(power):
    for lo, hi, name in POWER_BANDS:
        if lo <= power < hi:
            return name, lo, hi
    return "xlarge", 60, 200

# ─── Application scene lookup ───
SCENES = {
    # SPOT LIGHT scenes
    ("SPOT LIGHT", "micro"): "A real photograph of a luxury penthouse living room. Micro accent lights built into walnut shelving highlight curated objects — a ceramic vase, a stack of art books, a small bronze sculpture. Warm 2700K glow makes objects feel precious. Linen sofa, wool rug, large window with city twilight. Shot for Architectural Digest.",
    ("SPOT LIGHT", "small"): "A real photograph of a high-end boutique fashion store. Small ceiling spotlights accent-light individual handbags and shoes displayed on oak pedestals and glass shelves. Warm focused pools of light draw customers to featured pieces. Terrazzo floor, brass fixtures, fresh flowers. Shot by professional retail photographer for Wallpaper magazine.",
    ("SPOT LIGHT", "compact"): "A real photograph of a luxury hotel spa reception. Compact recessed spotlights provide soft focused illumination on the stone reception desk and product display shelves. Warm 3000K ambient light reflects off polished plaster walls. Natural timber, indoor plants, calming neutral palette. Shot for Design Hotels.",
    ("SPOT LIGHT", "medium"): "A real photograph of a contemporary art gallery during an opening reception. Medium-power ceiling spotlights illuminate large artworks with precise neutral 4000K light. Visitors in smart attire viewing art, wine glasses in hand. Polished concrete floor, high white ceilings, motion-blur on walking figures. Shot for Dezeen or Architectural Record.",
    ("SPOT LIGHT", "standard"): "A real photograph of a large luxury car dealership showroom. Powerful ceiling spotlights provide bright focused illumination on displayed vehicles. Polished floor reflects the car silhouettes. Glass facade, high ceiling, branded reception area. Very bright, professional commercial environment. Shot by professional automotive photographer.",
    ("SPOT LIGHT", "large"): "A real photograph of a convention center exhibition hall during a trade show. High-powered ceiling lights flood exhibition stands with bright even light. Display booths, signage, visitors walking through. Very high ceilings, industrial ceiling grid. Shot by professional event photographer.",
    ("SPOT LIGHT", "xlarge"): "A real photograph of a large sports arena interior showing the seating and court area. Very powerful overhead fixtures provide broadcast-quality illumination. The entire space is brilliantly lit. Professional sports venue photography.",

    # DOWN LIGHT scenes
    ("DOWN LIGHT", "micro"): "A real photograph of a luxury bathroom ensuite. Tiny warm downlights in the ceiling create soft ambient pools of light on marble vanity top and freestanding bathtub. Chrome fixtures, folded white towels, orchid plant. Warm 2700K IP44 rated lighting for a damp environment. Shot for Elle Decoration.",
    ("DOWN LIGHT", "small"): "A real photograph of a luxury boutique hotel bedroom. Small warm downlights in a clean white ceiling provide intimate ambient light. Crisp white bed linen glows softly, warm timber headboard, wool carpet, bedside flowers. 2700K warm atmosphere creating a restful mood. Shot for Design Hotels.",
    ("DOWN LIGHT", "compact"): "A real photograph of a Scandinavian-style residential kitchen and dining area. Compact ceiling downlights provide comfortable general illumination over a timber dining table set for dinner. White kitchen cabinetry, marble countertop, pendant light over the island. 3000K warm white, bright and inviting. Shot for Kinfolk magazine.",
    ("DOWN LIGHT", "medium"): "A real photograph of a modern open-plan corporate office. Ceiling downlights provide bright, comfortable, uniform illumination across rows of standing desks with monitors. Large glass curtain wall with city view, indoor plants, collaborative meeting pods. 4000K neutral white, productive atmosphere. Shot for ArchDaily.",
    ("DOWN LIGHT", "standard"): "A real photograph of a premium restaurant dining room with 50 covers. Ceiling downlights illuminate each table individually. White tablecloths glow with warm 3000K light, food looks beautiful, wine glasses sparkle. Stone accent wall, oak herringbone floor, leather seating. Guests dining. Shot by professional hospitality photographer.",
    ("DOWN LIGHT", "large"): "A real photograph of a grand corporate reception lobby with double-height ceiling. Powerful ceiling downlights illuminate the spacious marble-floored reception from high above. Curved timber desk, living green wall, glass facade with city view. People in business attire. 3000K warm blending with daylight. Shot by Hufton+Crow.",
    ("DOWN LIGHT", "xlarge"): "A real photograph of a large hotel ballroom set for a gala dinner. Very powerful ceiling downlights illuminate round tables with white linen, crystal glassware, and floral centerpieces. Chandeliers complement the recessed lighting. Plush carpet, high ornate ceiling, 300 guests. Shot by professional event photographer.",

    # WALL LIGHT scenes
    ("WALL LIGHT", "micro"): "A real photograph of a luxury hotel room with small wall-mounted reading lights beside the bed headboard. Warm focused light falls on white pillows and a book. Dark timber headboard, linen bedding, bedside table with flowers. Intimate 2700K warm glow. Shot for Condé Nast Traveller.",
    ("WALL LIGHT", "small"): "A real photograph of a modern residential staircase with wall lights. Small fixtures wash warm light up and down white plastered walls, creating gentle brightness gradients on each landing. Oak timber treads, steel wire balustrade, large window. Shot for Dezeen.",
    ("WALL LIGHT", "compact"): "A real photograph of a luxury hotel corridor. Wall-mounted fixtures create rhythmic up-and-down wash patterns on textured linen walls. Oak hardwood floor with runner carpet, dark timber door frames, brass room numbers. Warm 3000K ambient glow. Shot by professional hotel photographer.",
    ("WALL LIGHT", "medium"): "A real photograph of a modern building exterior facade at dusk. Wall-mounted fixtures wash light upward and downward on the stone cladding, revealing its natural texture. The building entrance glows warmly against the blue twilight sky. People entering through glass doors. Shot by professional architectural photographer at blue hour.",

    # TRACK LIGHT scenes
    ("TRACK LIGHT", "micro"): "A real photograph of a small art gallery with track lighting. Minimal black track rail with tiny adjustable spots highlighting small framed photographs on white walls. Intimate space, oak floor, white ceiling. 4000K neutral light. Shot for gallery exhibition documentation.",
    ("TRACK LIGHT", "small"): "A real photograph of a contemporary art gallery with track-mounted spotlights. Adjustable fixtures on slim ceiling rails illuminate paintings and installations individually. White walls, polished concrete floor, high ceiling. Art is beautifully lit with perfect color rendering. Shot by professional museum photographer.",
    ("TRACK LIGHT", "compact"): "A real photograph of a boutique retail store with flexible track lighting. Track-mounted spots accent clothing displays and mannequins, allowing the shop to reconfigure lighting as merchandise changes. Oak fixtures, brass rails, terrazzo floor. Bright, inviting atmosphere. Shot for retail design publication.",
    ("TRACK LIGHT", "medium"): "A real photograph of a large fashion retail store with track lighting systems. Multiple tracks across the ceiling carry powerful spotlights that illuminate clothing racks, shoe displays, and accessory walls. Bright, even, commercial-grade illumination with excellent CRI. Shot by professional retail photographer.",
    ("TRACK LIGHT", "standard"): "A real photograph of a museum exhibition hall with professional track lighting. High-powered track spots illuminate large artworks, sculptures, and interactive displays in a major exhibition. High ceilings, dark painted walls, polished floor. Shot for exhibition catalogue.",
    ("TRACK LIGHT", "large"): "A real photograph of a luxury car dealership showroom with track lighting. Very powerful adjustable track fixtures highlight vehicles on the display floor. Polished concrete, glass walls, branded environment. Shot by professional automotive photographer.",

    # PANEL LIGHT scenes
    ("PANEL LIGHT", "micro"): "A real photograph of a modern dental clinic treatment room. Flat LED ceiling panels provide bright, uniform, shadow-free illumination. Dental chair, equipment trolley, clean white surfaces. 5000K daylight quality for clinical accuracy. Shot for healthcare design magazine.",
    ("PANEL LIGHT", "small"): "A real photograph of a modern primary school classroom. Ceiling panel lights provide bright, even, glare-free illumination across student desks and the interactive whiteboard. Colorful children's artwork on walls, small chairs, natural daylight from windows. 4000K neutral light. Shot for education design publication.",
    ("PANEL LIGHT", "compact"): "A real photograph of a modern open-plan corporate office with ceiling panel lights. Large flat LED panels in the suspended ceiling grid provide uniform, comfortable, glare-free illumination. Standing desks, monitors, meeting rooms with glass walls, indoor plants. 4000K productive atmosphere. Shot for ArchDaily.",
    ("PANEL LIGHT", "medium"): "A real photograph of a clean-room pharmaceutical laboratory. Ceiling panels provide very bright, uniform illumination across lab benches with microscopes and equipment. White surfaces, stainless steel, controlled environment. 5000K daylight quality, high CRI for specimen analysis. Shot for scientific facility documentation.",
    ("PANEL LIGHT", "standard"): "A real photograph of a large supermarket interior. Ceiling panel lights in a drop-ceiling grid provide very bright, uniform illumination across product aisles. Refrigerated displays, fresh produce, colorful packaging all rendered with excellent color accuracy. 4000K bright commercial lighting. Shot by professional retail photographer.",
    ("PANEL LIGHT", "large"): "A real photograph of a large open-plan trading floor in a financial services office. Rows of ceiling panel lights provide very bright, even illumination across hundreds of desks with multiple monitors. High energy, professional environment. 4000K bright neutral light. Shot for financial services interior design publication.",

    # PENDANT LIGHT scenes
    ("PENDANT LIGHT", "small"): "A real photograph of a modern restaurant bar counter. Elegant pendant lights hang at varied heights above the marble bar top, casting warm intimate pools of light. Bottles backlit on shelves, leather bar stools, bartender serving cocktails. 2700K warm amber glow. Shot for Time Out or Eater.",
    ("PENDANT LIGHT", "medium"): "A real photograph of a large modern restaurant with pendant lights above dining tables. Each table has its own pendant creating a warm intimate zone. Long communal timber table, concrete floors, industrial-chic aesthetic. Shot by professional hospitality photographer.",
    ("PENDANT LIGHT", "large"): "A real photograph of a corporate reception area with large decorative pendant lights hanging from a high ceiling. The pendants are architectural statement pieces providing both ambient and task light. Stone reception desk, company logo, visitors seating. Shot for corporate interior design magazine.",

    # TASK LIGHT scenes
    ("TASK LIGHT", "micro"): "A real photograph of a modern executive desk with a minimalist task lamp. The lamp provides focused warm light on documents, a leather blotter, and a coffee cup. Clean walnut desk surface, monitor with financial data, pen holder. Large window with city skyline. Shot for Monocle or Wallpaper magazine.",

    # INDUSTRIAL scenes
    ("INDUSTRIAL LIGHT", "large"): "A real photograph of a modern logistics distribution center with high-bay LED fixtures. Very bright illumination from 10-meter ceiling height floods the warehouse aisles evenly. Metal pallet racking, forklifts, conveyor systems. Polished concrete floor, no dark spots. 5000K cool white. Shot for industrial facility documentation.",
    ("INDUSTRIAL LIGHT", "xlarge"): "A real photograph of a large manufacturing factory floor with high-bay industrial lights. Extremely bright even illumination across CNC machines, assembly lines, and quality inspection stations. Workers in safety gear. Very high steel truss ceiling. 5000K daylight quality. Shot for industrial design publication.",

    # CEILING RECESSED LIGHT scenes (same mapping as SPOT/DOWN based on power)
    ("CEILING RECESSED LIGHT", "micro"): "A real photograph of a luxury bathroom with tiny recessed ceiling lights. Warm miniature downlights create soft ambient light reflecting off marble surfaces and a freestanding bathtub. Chrome fixtures, white towels. IP44 damp-rated. 2700K. Shot for Elle Decoration.",
    ("CEILING RECESSED LIGHT", "small"): "A real photograph of a high-end jewelry store. Small flush recessed ceiling lights illuminate glass display cases from above. Warm 2700K light makes diamonds sparkle naturally. Dark stone counter, oak millwork, brass details. Shot for Wallpaper magazine.",
    ("CEILING RECESSED LIGHT", "compact"): "A real photograph of a boutique hotel lobby reception. Compact recessed fixtures provide comfortable ambient illumination. Natural stone floor, timber desk, curated art on walls. 3000K warm welcoming atmosphere. Shot for Design Hotels.",
    ("CEILING RECESSED LIGHT", "medium"): "A real photograph of a modern medical clinic waiting area. Recessed ceiling lights provide bright, comfortable illumination. Clean design with upholstered seating, indoor plants, reception desk. 4000K neutral light, calming atmosphere. Shot for healthcare design magazine.",
    
    # CEILING SURFACE LIGHT
    ("CEILING SURFACE LIGHT", "small"): "A real photograph of a modern apartment utility corridor with ceiling surface-mounted fixtures. Clean white fixtures provide functional bright light in a compact space. White walls, timber door, coat hooks. Practical and clean. Shot for residential interior design.",
    ("CEILING SURFACE LIGHT", "medium"): "A real photograph of a building service corridor with ceiling surface-mounted lights. Functional fixtures provide even illumination along a clean corridor with fire doors and emergency signage. IP44 rated for utility areas. Shot for building services documentation.",

    # COMBO LIGHT
    ("COMBO LIGHT", "compact"): "A real photograph of a contemporary residential living and dining room. Combination up-and-down light fixtures provide both ambient ceiling glow and focused task light. Open plan space with dining table, living sofa, kitchen island. Warm 3000K, oak floor, linen fabrics. Shot for Dwell magazine.",
    ("COMBO LIGHT", "medium"): "A real photograph of a hotel suite living area. Multi-directional ceiling lights provide flexible illumination — ambient uplight on the ceiling and focused downlight on seating and desk areas. Luxury furnishings, city view window, warm atmosphere. Shot for Design Hotels.",
    ("COMBO LIGHT", "standard"): "A real photograph of a modern co-working space. Ceiling fixtures provide both direct and indirect lighting for comfortable all-day use. Communal desks, private phone booths, lounge area. Oak, plants, warm industrial aesthetic. 4000K productive light. Shot for WeWork-style workspace design.",
}

def get_scene_prompt(category, band_name):
    """Get the scene prompt for a category and power band"""
    cat = category.upper().strip()
    key = (cat, band_name)
    if key in SCENES:
        return SCENES[key]
    
    # Try partial category match
    for (sc, sb), prompt in SCENES.items():
        if sc in cat and sb == band_name:
            return prompt
    
    # Fallback
    return f"A real photograph of a contemporary architectural interior with {cat.lower()} fixtures providing comfortable illumination. Natural materials — timber, stone, plaster, glass. The lighting feels natural and effortless. Shot by a professional architectural photographer."


def consolidate_power_groups(family_name):
    """Get consolidated power bands for a family"""
    products = list(db.products.find(
        {'family': family_name},
        {'_id': 0, 'base_code': 1, 'power_numeric': 1, 'category': 1}
    ))
    
    bands = {}
    category = ''
    for p in products:
        pw = p.get('power_numeric') or 0
        band_name, lo, hi = get_band(pw)
        if not category:
            category = p.get('category', '')
        if band_name not in bands:
            bands[band_name] = {'lo': lo, 'hi': hi, 'codes': [], 'powers': set()}
        bands[band_name]['codes'].append(p['base_code'])
        bands[band_name]['powers'].add(pw)
    
    return bands, category


async def generate_for_family(family_name):
    """Generate images for one family"""
    bands, category = consolidate_power_groups(family_name)
    if not bands:
        return []

    family_slug = family_name.lower().replace(' ', '_').replace('-', '_')
    results = []

    for band_name, band_info in sorted(bands.items(), key=lambda x: x[1]['lo']):
        scene_prompt = get_scene_prompt(category, band_name)
        slug = f"{family_slug}_{band_name}"
        filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
        
        # Skip if already exists
        if os.path.exists(filepath):
            print(f"    SKIP (exists): {slug}")
            continue

        print(f"    Generating: {slug} ({band_name}, {len(band_info['codes'])} products, {category})...")
        try:
            chat = LlmChat(
                api_key=EMERGENT_KEY,
                session_id=f"app-{uuid.uuid4().hex[:8]}",
                system_message="Generate photorealistic architectural photography. Never show visible light beams, cones, or rays. Light is only visible through its effect on surfaces. Must look like a real photo by a professional photographer."
            )
            chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])

            prompt = f"Create: {scene_prompt} No visible light beams, cones, or CGI effects. Real camera photograph only."
            msg = UserMessage(text=prompt)
            text, images = await chat.send_message_multimodal_response(msg)

            if images and len(images) > 0:
                img_data = base64.b64decode(images[0]['data'])
                with open(filepath, "wb") as f:
                    f.write(img_data)
                
                img_path = f"/product-images/application/{slug}.png"
                
                # Map to products by power range
                for pw in band_info['powers']:
                    if pw > 0:
                        db.products.update_many(
                            {'family': family_name, 'power_numeric': pw},
                            {'$addToSet': {'images': img_path}}
                        )
                    else:
                        db.products.update_many(
                            {'family': family_name, 'power_numeric': {'$in': [None, 0]}},
                            {'$addToSet': {'images': img_path}}
                        )

                results.append({
                    'slug': slug, 'path': img_path,
                    'band': band_name, 'products': len(band_info['codes']),
                    'size': len(img_data)
                })
                print(f"      OK ({len(img_data)} bytes) -> {len(band_info['codes'])} products")
        except Exception as e:
            print(f"      ERROR: {e}")
            import traceback; traceback.print_exc()

    return results


async def main(families):
    print("=" * 60)
    print(f"Batch Application Image Generator — {len(families)} families")
    print("=" * 60)
    
    total = 0
    for fam in families:
        print(f"\n  [{fam}]")
        results = await generate_for_family(fam)
        total += len(results)
        for r in results:
            print(f"    {r['band']}: {r['products']} products")
    
    print(f"\n{'='*60}")
    print(f"COMPLETE: {total} images generated")


if __name__ == '__main__':
    import sys
    families = sys.argv[1:] if len(sys.argv) > 1 else ['ESPADA']
    asyncio.run(main(families))
