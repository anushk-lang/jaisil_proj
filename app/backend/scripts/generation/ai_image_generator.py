from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv
import os
import base64
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

router = APIRouter()

@router.post("/generate-hero-video-frame")
async def generate_hero_video_frame():
    """Generate a cinematic hero image for video placeholder using OpenAI"""
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        prompt = """Cinematic wide-angle shot of a modern architectural space illuminated by professional LED lighting systems. 
        Show sleek linear LED profiles mounted on walls and ceiling, creating dramatic ambient lighting. 
        Contemporary minimalist interior with clean lines, high contrast lighting, professional architectural photography style.
        Ultra-realistic, 8K quality, dramatic shadows and highlights."""
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
            return {"image_base64": image_base64, "success": True}
        else:
            raise HTTPException(status_code=500, detail="No image was generated")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")


@router.post("/generate-product-image")
async def generate_product_image(product_type: str, description: str = ""):
    """Generate product images using OpenAI"""
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        
        image_gen = OpenAIImageGeneration(api_key=api_key)
        
        prompt = f"""Professional product photography of a {product_type} LED lighting fixture. 
        {description}
        Clean white background, studio lighting, high-end commercial photography, 
        sharp details, professional grade, 8K quality, showing the fixture from a 3/4 angle."""
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
            return {"image_base64": image_base64, "success": True}
        else:
            raise HTTPException(status_code=500, detail="No image was generated")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")
