"""Generate remaining CALLEJON images (25W, 32W) — iGuzzini/Delta Light/XAL style."""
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
        "desc": "Ø100mm cut-out, 2255lm, 40° beam, 4000K",
        "codes": ["L01144","L01145","L01146","L01147","L01148","L01149","L01150","L01151","L01152","L01153","L01154","L01155","L01168","L01169","L01170","L01171"],
        "prompt": (
            "Wide-angle professional architectural interior photograph, Delta Light project reference style. "
            "A premium fashion retail showroom with 100mm ceiling recessed downlights. "
            "The 25W fixtures deliver 2255 lumens each with 40-degree wide beams of neutral 4000K light, "
            "providing bright, even general illumination across the merchandise floor. "
            "The wide beam angles overlap to create uniform, shadow-free lighting — perfect for retail color accuracy. "
            "Clean white ceiling with a grid of round apertures visible. "
            "Polished concrete floor, light oak display fixtures, clothing on minimal brass rails, mannequins. "
            "The space feels bright, airy, and inviting — a typical high-end retail environment. "
            "Full room visible from entrance perspective. Professional architectural photography, "
            "bright balanced exposure, wide-angle lens, contemporary retail aesthetic."
        )
    },
    {
        "slug": "callejon_32w_corporate_lobby",
        "power": "32W",
        "desc": "Ø128mm cut-out, 3187lm, 30° beam, 3000K",
        "codes": ["L01156","L01157","L01158","L01159","L01160","L01161","L01162","L01163"],
        "prompt": (
            "Wide-angle professional architectural interior photograph, XAL project reference style. "
            "A grand modern corporate reception lobby with high 6-meter ceiling. "
            "Large 128mm recessed downlights with 32W power delivering 3187 lumens each with 30-degree beams "
            "project strong, defined circles of warm 3000K light from the high ceiling down to the lobby floor. "
            "The powerful fixtures overcome the tall ceiling height — visible beam cones project through the volume of air. "
            "Large format stone floor tiles, a curved wooden reception desk, a living green wall feature. "
            "Floor-to-ceiling glass facade letting in natural daylight blending with the artificial downlighting. "
            "Bright, spacious, premium commercial interior. The fixture apertures in the ceiling are clean and minimal. "
            "Wide-angle shot from entrance showing the full double-height volume. "
            "Professional architectural photography, balanced daylight/artificial mix."
        )
    },
]

async def main():
    results = {}
    for item in PROMPTS:
        slug = item["slug"]
        print(f"\nGenerating: {slug} ({item['power']})...")
        try:
            chat = LlmChat(api_key=EMERGENT_KEY, session_id=f"cal-{uuid.uuid4().hex[:8]}",
                          system_message="Professional architectural photographer specializing in interior lighting design.")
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
