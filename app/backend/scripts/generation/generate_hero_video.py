"""
Generate hero video using OpenAI Sora for LUMIBRIGHT website
"""
import sys
import os
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(''))

from emergentintegrations.llm.openai.video_generation import OpenAIVideoGeneration

# Load environment variables
load_dotenv()

def generate_lumibright_hero_video():
    """Generate professional hero video for LUMIBRIGHT lighting website"""
    
    # Prompt for architectural LED lighting hero video
    prompt = """
    Cinematic slow motion shot of a modern architectural space with dramatic LED lighting. 
    Sleek minimalist interior with linear LED profiles illuminating white walls. 
    Soft ambient light transitions from warm to cool tones. 
    Professional commercial lighting installation with clean geometric lines. 
    High-end architectural photography style, smooth camera movement.
    """
    
    print("🎬 Generating LUMIBRIGHT hero video with Sora 2...")
    print(f"📝 Prompt: {prompt.strip()}")
    
    try:
        # Use user's OpenAI API key
        api_key = os.environ.get('OPENAI_API_KEY')
        
        if not api_key:
            print("❌ ERROR: No API key found. Please set EMERGENT_LLM_KEY or OPENAI_API_KEY in .env")
            return None
        
        # Create video generator instance
        video_gen = OpenAIVideoGeneration(api_key=api_key)
        
        # Generate video - standard HD widescreen, 12 seconds
        print("⏳ Generating video (this may take 3-5 minutes)...")
        video_bytes = video_gen.text_to_video(
            prompt=prompt.strip(),
            model="sora-2",  # Use standard Sora 2 model
            size="1280x720",  # Standard HD (720p)
            duration=12,  # 12 seconds (maximum)
            max_wait_time=900  # 15 minute timeout for longer video
        )
        
        if video_bytes:
            # Save to frontend public directory
            output_path = '/app/frontend/public/hero-video.mp4'
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            video_gen.save_video(video_bytes, output_path)
            print(f"✅ Video saved successfully: {output_path}")
            print(f"📦 Video size: {len(video_bytes) / (1024*1024):.2f} MB")
            return output_path
        else:
            print("❌ Video generation failed - no video bytes returned")
            return None
            
    except Exception as e:
        print(f"❌ ERROR during video generation: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    result = generate_lumibright_hero_video()
    if result:
        print(f"\n🎉 SUCCESS! Hero video ready at: {result}")
        print("💡 Update your Home.js to use: /hero-video.mp4")
    else:
        print("\n❌ Video generation failed. Check errors above.")
