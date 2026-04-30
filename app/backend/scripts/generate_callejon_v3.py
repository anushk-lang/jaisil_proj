"""
CALLEJON application images — V3: True architectural photography style.

NO visible beam cones. NO CGI effects. NO artificial light rays.
Shot like a real photographer with a real camera in a real completed project.
Light is FELT, not SEEN. You see its effect on surfaces and atmosphere.
"""
import asyncio, os, base64, uuid
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.chat import LlmChat, UserMessage

EMERGENT_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"
os.makedirs(IMAGE_DIR, exist_ok=True)

PROMPTS = [
    {
        "slug": "callejon_7w_jewelry_boutique",
        "power": "7W",
        "codes": ["L01130","L01131","L01132","L01133","L01176","L01177","L01178","L01179"],
        "prompt": (
            "A real photograph of a luxury jewelry store interior taken by a professional architectural photographer. "
            "Shot on a Canon EOS R5 with a 24mm tilt-shift lens, f/8, tripod-mounted. "
            "The ceiling has tiny recessed downlights that are barely noticeable — just small dark circles in white plaster. "
            "The jewelry display cases are beautifully lit with warm golden light, diamonds sparkle naturally. "
            "The stone countertop has soft pools of warm light falling on it from above. "
            "No visible beams or light rays in the air. The lighting feels natural and effortless. "
            "White oak millwork, polished black granite counter, brass and glass vitrines, terrazzo floor. "
            "Warm intimate atmosphere, 2700K color temperature throughout. "
            "This looks exactly like a photo published in Architectural Digest or Wallpaper magazine."
        )
    },
    {
        "slug": "callejon_9w_museum_gallery",
        "power": "9W",
        "codes": ["L01172","L01173","L01174","L01175","L01180","L01181","L01182","L01183"],
        "prompt": (
            "A real photograph of a contemporary art museum gallery taken by a professional architectural photographer. "
            "Shot on a Phase One IQ4 medium format camera, wide angle, perfectly straight verticals. "
            "White gallery walls with artworks that are brightly and evenly lit — the paintings glow against the wall. "
            "A bronze sculpture on a white pedestal catches light beautifully. "
            "The ceiling is high and clean with small recessed fixtures barely visible as tiny dark dots. "
            "The polished concrete floor has subtle reflections of the lit artworks. "
            "People are walking through the gallery at a distance, slightly motion-blurred. "
            "No visible light beams or rays. The artworks simply look perfectly illuminated as if by magic. "
            "Neutral 4000K daylight-quality illumination. Colors on the paintings look vivid and true. "
            "This looks exactly like a museum project photo published in Dezeen or ArchDaily."
        )
    },
    {
        "slug": "callejon_10w_hospitality_corridor",
        "power": "10W",
        "codes": ["L01134","L01135","L01136","L01137","L01138","L01139","L01140","L01141","L01142","L01143","L01164","L01165","L01166","L01167"],
        "prompt": (
            "A real photograph of a luxury five-star hotel corridor taken by a professional interior photographer. "
            "Shot on a Sony A7R V, 35mm lens, f/5.6, natural perspective. "
            "A long elegant hallway with warm ambient light. The corridor feels welcoming and intimate. "
            "Soft warm light washes down the textured linen walls creating gentle brightness gradients. "
            "The natural oak hardwood floor has subtle warm highlights from the ceiling lights above. "
            "Dark stained timber door frames, brass room numbers, a framed artwork on the wall. "
            "The recessed ceiling lights are barely visible — just small unobtrusive circles in the ceiling. "
            "No visible light beams. The warmth of 3000K light makes everything feel cozy and inviting. "
            "Shot at eye-level looking down the corridor showing depth. "
            "This looks like a photo from a Aman or Edition hotel project published in Interior Design magazine."
        )
    },
    {
        "slug": "callejon_14w_fine_dining",
        "power": "14W",
        "codes": ["L01184","L01185","L01186"],
        "prompt": (
            "A real photograph of an upscale fine-dining restaurant interior during evening service. "
            "Shot by a professional food and interior photographer on a Canon R5, 35mm, f/2.8. "
            "Elegant dining tables with white linen tablecloths that glow softly under warm overhead light. "
            "Guests are dining — a couple at one table, a group at another, slightly soft-focused. "
            "Wine glasses catch warm highlights. Plated food looks beautiful with natural color rendering. "
            "A natural stone feature wall has beautiful warm light falling on it, revealing its rough texture. "
            "Dark oak herringbone floor, tan leather dining chairs, a long banquette. "
            "The ceiling is clean and uncluttered with small recessed apertures that blend in. "
            "No visible light beams or rays. The atmosphere simply feels warm, intimate, and sophisticated. "
            "2700K warm white creates a golden-hour ambiance. "
            "This looks like a photo from Michelin Guide or Condé Nast Traveller."
        )
    },
]

async def generate_batch(prompts):
    results = {}
    for item in prompts:
        slug = item["slug"]
        print(f"\n  Generating: {slug} ({item['power']})...")
        try:
            chat = LlmChat(api_key=EMERGENT_KEY, session_id=f"cal3-{uuid.uuid4().hex[:8]}",
                          system_message="You are generating photorealistic architectural photography. Never show visible light beams or rays in the air. Light should be felt through its effect on surfaces and atmosphere, never seen as a visible cone or ray.")
            chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])
            msg = UserMessage(text=item["prompt"])
            text, images = await chat.send_message_multimodal_response(msg)
            if images and len(images) > 0:
                img_data = base64.b64decode(images[0]['data'])
                filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
                with open(filepath, "wb") as f:
                    f.write(img_data)
                results[slug] = {"path": f"/product-images/application/{slug}.png", "codes": item["codes"], "size": len(img_data)}
                print(f"    Saved: {filepath} ({len(img_data)} bytes)")
            else:
                print(f"    WARNING: No image returned. Text: {str(text)[:100]}")
        except Exception as e:
            print(f"    ERROR: {e}")
    return results

async def main():
    print("=" * 60)
    print("CALLEJON V3 — True Architectural Photography (No Beam Cones)")
    print("=" * 60)
    results = await generate_batch(PROMPTS)
    print(f"\nGenerated {len(results)} images")
    for slug, info in results.items():
        print(f"  {slug}: {info['size']} bytes -> {len(info['codes'])} products")
    return results

asyncio.run(main())
