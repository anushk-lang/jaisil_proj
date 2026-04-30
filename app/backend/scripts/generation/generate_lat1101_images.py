"""
Generate ultra-realistic application images for DUSTIN LAT1101
Similar quality to LA1163 images - showing the fixture creating the lighting effect
"""

import asyncio
import os
import base64
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

async def generate_lat1101_images():
    """Generate ultra-realistic application images for LAT1101"""
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        print("ERROR: EMERGENT_LLM_KEY not found in environment")
        return
    
    print("\n" + "="*70)
    print("GENERATING ULTRA-REALISTIC APPLICATION IMAGES FOR LAT1101")
    print("="*70 + "\n")
    
    # Image generation prompts - ultra-realistic scenes showing the fixture in use
    scenes = [
        {
            'name': 'pathway_lighting',
            'prompt': '''Create an ultra-realistic, professional architectural photography shot of a modern outdoor pathway at dusk. The path is lined with sleek, linear LED inground lights (30mm wide, ultra-slim profile) embedded flush with the ground, creating dramatic upward washes of warm white light that illuminate the pathway edges. The fixtures themselves are barely visible - just slim metallic strips at ground level - but their lighting effect is stunning and clearly visible. The scene shows a contemporary garden with manicured landscaping, stone pavers, and modern architectural elements. Shot with professional camera, shallow depth of field, golden hour lighting, magazine-quality composition. The fixtures create beautiful light pools and subtle grazing effects on the surrounding surfaces. Photo-realistic, 8K quality, architectural digest style.'''
        },
        {
            'name': 'building_facade',
            'prompt': '''Create an ultra-realistic photograph of a modern commercial building exterior at night. Ultra-slim linear inground lights (30mm width) are installed at the base of the facade, embedded perfectly flush with the ground. The fixtures are creating dramatic upward washes of light that graze the textured wall surface, revealing the architectural details. You can barely see the fixtures themselves - just thin metallic lines at ground level - but their lighting effect is spectacular and clearly visible, casting beautiful patterns up the wall. Professional architectural photography, shot with high-end camera, long exposure to capture the light trails, deep blacks and bright highlights, sharp focus on the lit wall texture. Show the fixture's beam angle creating wide 120-degree light coverage. Ultra high resolution, magazine cover quality.'''
        },
        {
            'name': 'plaza_rgb',
            'prompt': '''Create a stunning ultra-realistic photo of a modern urban plaza at night with embedded linear inground LED lights showing vibrant RGB color changing mode. The ultra-slim fixtures (30mm wide, 70mm tall) are installed flush with the ground in a geometric pattern, and they're creating mesmerizing washes of colorful light - shifting between red, green, blue, and purple hues. The fixtures themselves are barely visible - just sleek metallic strips - but their multi-color lighting effects are spectacular and clearly visible, illuminating the plaza floor and creating a dynamic atmosphere. Contemporary urban setting with people walking, modern architecture in background. Professional night photography, long exposure capturing the color transitions, cinematic lighting, ultra-sharp focus, 8K resolution. The wide 120° beam angle creates broad pools of colored light.'''
        },
        {
            'name': 'garden_steps',
            'prompt': '''Create a premium architectural photograph of modern outdoor steps/stairs at twilight, with ultra-slim linear inground lights (30mm wide profile) embedded at the edge of each step. The fixtures are installed perfectly flush with the stone, creating safety lighting that dramatically illuminates each step edge with warm white light. The fixtures themselves are minimally visible - just thin sleek metallic lines - but their lighting effect is prominent and beautiful, clearly showing the step edges and creating elegant light patterns. Luxury residential setting, natural stone materials, surrounding lush garden. Shot with professional camera, shallow depth of field, warm ambient dusk lighting, architectural photography style. Show multiple steps with the fixtures creating a rhythmic pattern of light. Photo-realistic, magazine quality, 8K resolution.'''
        }
    ]
    
    # Generate each scene
    for idx, scene in enumerate(scenes, 1):
        print(f"\nGenerating scene {idx}/4: {scene['name']}")
        print(f"Prompt: {scene['prompt'][:100]}...")
        
        try:
            # Create new chat session for each image
            chat = LlmChat(
                api_key=api_key,
                session_id=f"lat1101-image-gen-{idx}",
                system_message="You are an expert at generating ultra-realistic architectural photography."
            )
            
            # Configure for image generation
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
                modalities=["image", "text"]
            )
            
            # Generate image
            msg = UserMessage(text=scene['prompt'])
            text_response, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                print(f"✓ Generated {len(images)} image(s)")
                
                # Save the first image
                img = images[0]
                image_bytes = base64.b64decode(img['data'])
                
                output_path = f"/app/frontend/public/generated-applications/lat1101_{scene['name']}.jpg"
                with open(output_path, "wb") as f:
                    f.write(image_bytes)
                
                file_size_kb = len(image_bytes) / 1024
                print(f"✓ Saved: {output_path} ({file_size_kb:.1f} KB)")
                
                if text_response:
                    print(f"  AI note: {text_response[:100]}")
            else:
                print(f"✗ No images generated for {scene['name']}")
        
        except Exception as e:
            print(f"✗ Error generating {scene['name']}: {str(e)[:200]}")
            continue
    
    print("\n" + "="*70)
    print("IMAGE GENERATION COMPLETE")
    print("="*70 + "\n")

if __name__ == "__main__":
    asyncio.run(generate_lat1101_images())
