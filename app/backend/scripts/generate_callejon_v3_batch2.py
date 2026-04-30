"""CALLEJON V3 batch 2 (25W, 32W) — True architectural photography."""
import asyncio, os, base64, uuid
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from emergentintegrations.llm.chat import LlmChat, UserMessage

EMERGENT_KEY = os.environ.get('EMERGENT_LLM_KEY')
IMAGE_DIR = "/app/frontend/public/product-images/application"

PROMPTS = [
    {
        "slug": "callejon_25w_retail_showroom",
        "power": "25W",
        "codes": ["L01144","L01145","L01146","L01147","L01148","L01149","L01150","L01151","L01152","L01153","L01154","L01155","L01168","L01169","L01170","L01171"],
        "prompt": (
            "A real photograph of a high-end fashion retail store interior taken by a professional architectural photographer. "
            "Shot on a Canon EOS R5, 24mm tilt-shift lens, perfectly corrected verticals. "
            "The store is bright, airy, and evenly lit with natural-looking white light. "
            "Clothing on minimal wooden display tables and brass hanging rails, two mannequins in the center. "
            "The entire space feels uniformly bright — no harsh shadows, no dark corners. "
            "Polished concrete floor, white walls, light oak fixtures. "
            "The ceiling has a regular grid of recessed downlights that blend in seamlessly. "
            "No visible light beams or cones. The space simply feels bright and well-lit. "
            "4000K neutral daylight quality makes all fabric colors look true and vibrant. "
            "Glass storefront visible in the background letting in natural daylight. "
            "This looks like a COS or Arket store photographed for Dezeen or Wallpaper magazine."
        )
    },
    {
        "slug": "callejon_32w_corporate_lobby",
        "power": "32W",
        "codes": ["L01156","L01157","L01158","L01159","L01160","L01161","L01162","L01163"],
        "prompt": (
            "A real photograph of a modern corporate office building lobby with a double-height ceiling, "
            "taken by a professional architectural photographer. "
            "Shot on a Phase One IQ4, 28mm lens, f/11, tripod-mounted, perfectly straight verticals. "
            "A spacious reception area with large format stone floor tiles and a curved wooden reception desk. "
            "A dramatic living green plant wall behind the reception. "
            "Floor-to-ceiling glass windows on the left let in natural daylight. "
            "The high ceiling has large recessed downlights that provide bright, comfortable illumination throughout. "
            "The stone floor has soft, natural-looking warm light falling on it from above. "
            "No visible light beams, cones, or rays. The space simply feels well-lit and grand. "
            "A receptionist sits at the desk, a few people walk through the lobby. "
            "Warm 3000K light blends naturally with the cool daylight from the windows. "
            "This looks like a Foster + Partners or Gensler project photographed by Hufton+Crow."
        )
    },
]

async def main():
    results = {}
    for item in PROMPTS:
        slug = item["slug"]
        print(f"\nGenerating: {slug} ({item['power']})...")
        try:
            chat = LlmChat(api_key=EMERGENT_KEY, session_id=f"cal3b-{uuid.uuid4().hex[:8]}",
                          system_message="Generate photorealistic architectural photography. Never show visible light beams or rays. Light is felt through atmosphere and surface effects only.")
            chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])
            msg = UserMessage(text=item["prompt"])
            text, images = await chat.send_message_multimodal_response(msg)
            if images:
                img_data = base64.b64decode(images[0]['data'])
                filepath = os.path.join(IMAGE_DIR, f"{slug}.png")
                with open(filepath, "wb") as f:
                    f.write(img_data)
                results[slug] = f"/product-images/application/{slug}.png"
                print(f"  Saved ({len(img_data)} bytes)")
        except Exception as e:
            print(f"  ERROR: {e}")
    print(f"\nGenerated {len(results)} images")

asyncio.run(main())
