"""
Intelligent Application Image Generator for ALL lumi-indoor families.

Logic flow:
1. For each family, analyze: category, power range, beam angles, IP rating, dimensions
2. A lighting designer maps these specs to the RIGHT real-world application
3. Generate one image per distinct power/size group within each family
4. No visible beam cones — real architectural photography only

Category → Application mapping (lighting designer logic):
- SPOT LIGHT (low power 1-5W): Display cabinets, shelving, accent niches
- SPOT LIGHT (mid power 5-15W): Retail accent, gallery, hospitality accent
- SPOT LIGHT (high power 15-50W): Commercial showroom, lobby accent, high-ceiling retail
- DOWN LIGHT (low 5-12W): Residential, boutique hotel rooms, corridors
- DOWN LIGHT (mid 12-25W): Office, retail, restaurant, healthcare
- DOWN LIGHT (high 25-60W): Large retail, lobby, conference, high-bay
- WALL LIGHT: Corridors, stairwells, facade wash, bedroom headboard
- TRACK LIGHT: Gallery, retail flexible, showroom
- PANEL LIGHT: Office, classroom, healthcare, clean room
- CEILING RECESSED: Similar to DOWN LIGHT but flush
- CEILING SURFACE: Utility, corridor, service areas
- PENDANT LIGHT: Restaurant bar, reception, residential dining
- TASK LIGHT: Office desk, reading, workbench
- INDUSTRIAL: Warehouse, factory, logistics
- COMBO LIGHT: Multi-functional spaces
"""
import asyncio, os, base64, uuid, json
from datetime import datetime, timezone
import pymongo
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.chat import LlmChat, UserMessage

EMERGENT_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"
os.makedirs(IMAGE_DIR, exist_ok=True)

client = pymongo.MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

def get_application_scene(category, power, beam_angle=None, ip_rating=None):
    """A lighting designer's logic: given product specs, what's the right application?"""
    cat = category.upper() if category else ''
    pw = power or 0

    if 'SPOT' in cat or 'RECESSED' in cat:
        if pw <= 3:
            return {
                "scene": "luxury_residential_detail",
                "desc": "A real photograph of a luxury residential interior. Miniature accent lights highlight architectural niches, bookshelves, and decorative objects. Warm 2700K ambient glow. Italian marble surfaces, walnut millwork, linen sofa. Shot by professional interior photographer for Elle Decor."
            }
        elif pw <= 7:
            return {
                "scene": "boutique_retail_accent",
                "desc": "A real photograph of a high-end boutique shop interior. Small recessed accent lights highlight merchandise on oak shelving and glass display cases. Warm focused pools of light draw attention to featured products. Terrazzo floor, brass fixtures, clean minimal design. Shot by professional architectural photographer for Wallpaper magazine."
            }
        elif pw <= 15:
            return {
                "scene": "hospitality_lounge",
                "desc": "A real photograph of a luxury hotel lounge and bar area. Medium-power ceiling spotlights provide focused accent on seating areas, artwork, and the bar counter. Warm 3000K light on natural stone, leather furniture, and timber surfaces. Guests relaxing with cocktails. Shot by professional interior photographer for Condé Nast Traveller."
            }
        elif pw <= 30:
            return {
                "scene": "high_end_retail_floor",
                "desc": "A real photograph of a premium department store interior. Powerful recessed spotlights illuminate fashion displays, mannequins, and merchandise from above. Bright, even illumination with excellent color rendering. Oak fixtures, polished concrete floor, glass facade. Shot by professional architectural photographer for Dezeen."
            }
        else:
            return {
                "scene": "commercial_showroom",
                "desc": "A real photograph of a large automotive or furniture showroom with high ceilings. Very powerful recessed ceiling fixtures flood the space with bright neutral light. Cars or furniture pieces are evenly and brightly lit. Polished epoxy floor, clean white ceiling grid. Shot by professional commercial photographer."
            }

    elif 'DOWN' in cat:
        if pw <= 10:
            return {
                "scene": "boutique_hotel_room",
                "desc": "A real photograph of a luxury boutique hotel bedroom. Soft warm downlights in the ceiling provide intimate ambient illumination. The bed has crisp white linen glowing softly. Warm timber headboard, wool carpet, bedside table with flowers. 2700K warm atmosphere. Shot by professional hotel photographer for Design Hotels."
            }
        elif pw <= 18:
            return {
                "scene": "modern_office_workspace",
                "desc": "A real photograph of a contemporary open-plan office interior. Ceiling downlights provide bright, comfortable, even illumination across workstations with standing desks and monitors. Natural daylight from glass curtain wall supplements the artificial lighting. Oak desks, ergonomic chairs, indoor plants. 4000K neutral white light. Shot by professional architectural photographer for ArchDaily."
            }
        elif pw <= 30:
            return {
                "scene": "restaurant_dining_hall",
                "desc": "A real photograph of a spacious upscale restaurant dining room. Ceiling downlights illuminate each table with warm focused light. White tablecloths glow softly, food looks beautiful with high CRI lighting. Stone feature wall, herringbone timber floor, leather banquettes. Guests dining. 3000K warm ambiance. Shot by professional food and interior photographer."
            }
        else:
            return {
                "scene": "corporate_lobby",
                "desc": "A real photograph of a grand corporate office lobby with double-height ceiling. Large powerful ceiling downlights illuminate the spacious reception area from above. Stone floor tiles, curved timber reception desk, living green wall. Floor-to-ceiling glass facade. People walking through. Warm 3000K light blending with daylight. Shot by professional architectural photographer like Hufton+Crow."
            }

    elif 'WALL' in cat:
        if pw <= 5:
            return {
                "scene": "hotel_corridor_wall",
                "desc": "A real photograph of a luxury hotel corridor. Small wall-mounted fixtures create gentle up-and-down wash patterns on textured linen walls. Warm 3000K ambient glow. Oak hardwood floor, dark timber door frames, brass room numbers. The wall lights create a rhythmic pattern of warm illumination along the hallway. Shot by professional interior photographer."
            }
        else:
            return {
                "scene": "residential_stairwell",
                "desc": "A real photograph of a modern residential staircase with wall-mounted lights. The fixtures wash warm light up and down the plastered white walls, creating gentle brightness gradients. Oak timber treads, steel balustrade, polished concrete landing. Natural and warm atmosphere. Shot by professional architectural photographer for Dezeen."
            }

    elif 'TRACK' in cat:
        if pw <= 20:
            return {
                "scene": "art_gallery_flexible",
                "desc": "A real photograph of a contemporary art gallery with track-mounted spotlights. Adjustable track lights on a minimal black rail system highlight paintings and installations. White gallery walls, polished concrete floor, high ceilings. Art is brightly and evenly illuminated. Motion-blurred visitors. 4000K neutral light. Shot by professional museum photographer."
            }
        else:
            return {
                "scene": "retail_fashion_track",
                "desc": "A real photograph of a luxury fashion retail store interior. Track-mounted spotlights on ceiling rails provide flexible, adjustable accent lighting on clothing racks and display tables. Bright focused light on merchandise with excellent color rendering. Oak fixtures, brass rails, concrete floor. Shot by professional retail photographer."
            }

    elif 'PANEL' in cat:
        return {
            "scene": "modern_office_panel",
            "desc": "A real photograph of a contemporary corporate office with ceiling panel lights. Flat LED panels integrated into the suspended ceiling grid provide bright, uniform, glare-free illumination across an open-plan workspace. Standing desks, monitors, meeting pods, indoor plants. 4000K neutral daylight quality. Bright, productive atmosphere. Shot by professional office interior photographer."
        }

    elif 'PENDANT' in cat:
        return {
            "scene": "restaurant_bar_pendant",
            "desc": "A real photograph of a modern restaurant bar area with pendant lights hanging above the counter. Warm intimate pools of light on the marble bar top. Bottles backlit on shelves, bar stools, guests at the counter. The pendants are elegant minimal forms casting warm 2700K light downward. Shot by professional hospitality interior photographer."
        }

    elif 'TASK' in cat:
        return {
            "scene": "executive_office_desk",
            "desc": "A real photograph of a modern executive office with a task lamp on a clean walnut desk. The lamp provides focused directional light on documents and a laptop keyboard. Monitor, pen holder, coffee cup. Large window with city view in background. Warm 3000K focused light contrasting with cooler ambient light from the window. Shot by professional interior photographer."
        }

    elif 'INDUSTRIAL' in cat:
        return {
            "scene": "warehouse_industrial",
            "desc": "A real photograph of a modern logistics warehouse interior. High-bay industrial lights mounted at 8-meter ceiling height flood the storage aisles with bright neutral light. Metal racking with boxes, forklift in the distance, polished concrete floor. Very bright, even illumination with no dark spots. 5000K cool white light. Shot by professional commercial photographer."
        }

    # Default fallback
    return {
        "scene": "contemporary_interior",
        "desc": "A real photograph of a contemporary architectural interior. Ceiling lights provide comfortable illumination in a modern space with natural materials — timber, stone, plaster, glass. The lighting feels natural and effortless, enhancing the architecture. Shot by a professional architectural photographer for ArchDaily."
    }


def get_power_groups(family_name):
    """Get distinct power groups for a family"""
    products = list(db.products.find(
        {'family': family_name, 'is_parent': True},
        {'_id': 0, 'base_code': 1, 'power_numeric': 1, 'category': 1,
         'beam_angle_numeric': 1, 'ip_rating_normalized': 1, 'dimension': 1}
    ))
    
    # Group by power
    groups = {}
    for p in products:
        pw = p.get('power_numeric')
        if pw is None:
            pw = 0
        pw = round(pw)
        if pw not in groups:
            groups[pw] = {
                'power': pw,
                'codes': [],
                'category': p.get('category', ''),
                'beam': p.get('beam_angle_numeric'),
                'ip': p.get('ip_rating_normalized'),
                'dim': p.get('dimension')
            }
        groups[pw]['codes'].append(p['base_code'])
    
    return groups


async def generate_family_images(family_name, dry_run=False):
    """Generate application images for all power groups in a family"""
    groups = get_power_groups(family_name)
    if not groups:
        return []

    category = list(groups.values())[0]['category']
    family_slug = family_name.lower().replace(' ', '_').replace('-', '_')
    results = []

    for pw, group in sorted(groups.items()):
        scene = get_application_scene(category, pw, group.get('beam'), group.get('ip'))
        slug = f"{family_slug}_{pw}w_{scene['scene']}"

        if dry_run:
            results.append({
                'slug': slug,
                'power': pw,
                'scene': scene['scene'],
                'codes': group['codes'],
                'category': category
            })
            continue

        print(f"    Generating: {slug} ({pw}W, {len(group['codes'])} products)...")
        try:
            chat = LlmChat(
                api_key=EMERGENT_KEY,
                session_id=f"app-{uuid.uuid4().hex[:8]}",
                system_message="Generate photorealistic architectural photography. Never show visible light beams, cones, or rays in the air. Light is only visible through its effect on surfaces, atmosphere, and mood. The image must look like it was taken by a professional photographer with a real camera in a real completed building."
            )
            chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])

            prompt = (
                f"Create a photorealistic architectural interior photograph for a {family_name} {category.lower()} "
                f"at {pw}W power level. {scene['desc']} "
                f"No visible light beams, cones, or rays. No CGI or rendering artifacts. "
                f"This must look like a real photograph taken with a Canon or Phase One camera."
            )

            msg = UserMessage(text=prompt)
            text, images = await chat.send_message_multimodal_response(msg)

            if images and len(images) > 0:
                img_data = base64.b64decode(images[0]['data'])
                filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
                with open(filepath, "wb") as f:
                    f.write(img_data)
                
                img_path = f"/product-images/application/{slug}.png"
                
                # Map to products in DB
                db.products.update_many(
                    {'family': family_name, 'power_numeric': float(pw) if pw > 0 else None},
                    {'$addToSet': {'images': img_path}}
                )
                # Also map to products without power_numeric if pw is 0
                if pw == 0:
                    db.products.update_many(
                        {'family': family_name, 'power_numeric': None},
                        {'$addToSet': {'images': img_path}}
                    )

                results.append({
                    'slug': slug,
                    'path': img_path,
                    'power': pw,
                    'codes_count': len(group['codes']),
                    'size': len(img_data)
                })
                print(f"      Saved: {filepath} ({len(img_data)} bytes) -> {len(group['codes'])} products")
            else:
                print(f"      WARNING: No image returned")
        except Exception as e:
            print(f"      ERROR: {e}")

    return results


async def process_families(family_list):
    """Process a list of families"""
    all_results = {}
    for family in family_list:
        print(f"\n  [{family}]")
        results = await generate_family_images(family)
        all_results[family] = results
    return all_results


if __name__ == '__main__':
    import sys
    
    # Get families to process from command line or use defaults
    if len(sys.argv) > 1:
        families = sys.argv[1:]
    else:
        # Top priority families by product count (excluding ones already done)
        families = ['ESPADA']  # Biggest family, 193 parents, NO images!
    
    print("=" * 60)
    print(f"Application Image Generator — {len(families)} families")
    print("=" * 60)
    
    results = asyncio.run(process_families(families))
    
    total_images = sum(len(r) for r in results.values())
    print(f"\n{'='*60}")
    print(f"COMPLETE: {total_images} images generated across {len(results)} families")
    for fam, res in results.items():
        print(f"  {fam}: {len(res)} images")
