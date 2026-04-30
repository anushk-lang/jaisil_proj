"""
Generate Pole Mounted with VISIBLE FIXTURE - focus on the light head
"""
import asyncio
import os
from dotenv import load_dotenv
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

load_dotenv()

async def generate_pole_with_fixture():
    api_key = os.getenv("EMERGENT_LLM_KEY")
    
    # Focus on FIXTURE HEAD, not full pole - similar to successful wall mounted composition
    prompt = 'Technical illustration close-up view: Large cylindrical LED area light fixture with prominent housing and lens mounted on short section of pole, fixture is the main focus taking up 60% of frame, dramatic warm white downward light beam with strong golden glow, minimalist line drawing style on pure white background, angled side view showing complete fixture head details, visible mounting bracket arm connecting fixture to pole, warm radiant glow emanating from lens creating wide cone of light, ensure fixture is large prominent and clearly detailed, architectural diagram style, similar composition to wall-mounted fixture but on pole'
    
    print("Generating Pole Mounted with FIXTURE FOCUS...")
    
    image_gen = OpenAIImageGeneration(api_key=api_key)
    images = await image_gen.generate_images(
        prompt=prompt,
        model="gpt-image-1",
        number_of_images=1
    )
    
    if images:
        output_path = '/app/frontend/public/images/mounting-types/mounting-pole-mounted.png'
        with open(output_path, 'wb') as f:
            f.write(images[0])
        print(f"✓ SAVED: {output_path}")
        return True
    return False

asyncio.run(generate_pole_with_fixture())
