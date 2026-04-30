"""
Generate hero video using OpenAI Sora 2 API directly
"""
import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def generate_video_with_sora():
    """Generate video using OpenAI Sora 2 API"""
    
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        print("❌ ERROR: No OPENAI_API_KEY found in .env")
        return None
    
    print("🎬 Generating LUMIBRIGHT hero video with Sora 2...")
    
    prompt = """Cinematic slow motion shot of a modern architectural space with dramatic LED lighting. 
    Sleek minimalist interior with linear LED profiles illuminating white walls. 
    Soft ambient light transitions from warm to cool tones. 
    Professional commercial lighting installation with clean geometric lines. 
    High-end architectural photography style, smooth camera movement."""
    
    print(f"📝 Prompt: {prompt.strip()}")
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        # Step 1: Create video generation request
        print("\n⏳ Step 1: Initiating video generation...")
        
        video = client.videos.create(
            model="sora-2",
            prompt=prompt.strip(),
            seconds="12",
            size="1280x720"
        )
        
        video_id = video.id
        print(f"✅ Video generation started (ID: {video_id})")
        print(f"   Initial status: {video.status}")
        
        # Step 2: Poll for completion
        print("\n⏳ Step 2: Waiting for video to complete...")
        
        max_wait = 300  # 5 minutes
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            time.sleep(5)
            
            # Retrieve video status
            video = client.videos.retrieve(video_id)
            
            status = video.status
            progress = getattr(video, 'progress', 0) or 0
            elapsed = int(time.time() - start_time)
            
            # Progress bar
            bar_length = 30
            filled_length = int((progress / 100) * bar_length)
            bar = '=' * filled_length + '-' * (bar_length - filled_length)
            
            print(f"   [{bar}] {progress:.1f}% - {status} ({elapsed}s)", end='\r')
            
            if status == 'completed':
                print(f"\n\n✅ Video generation completed!")
                
                # Step 3: Download video content
                print("\n⏳ Step 3: Downloading video...")
                
                content = client.videos.download_content(video_id)
                video_bytes = content.read()
                
                output_path = '/app/frontend/public/hero-video.mp4'
                with open(output_path, 'wb') as f:
                    f.write(video_bytes)
                
                file_size = len(video_bytes) / (1024 * 1024)
                print(f"✅ Video saved: {output_path}")
                print(f"📦 Size: {file_size:.2f} MB")
                return output_path
            
            elif status == 'failed':
                print(f"\n\n❌ Video generation failed")
                return None
        
        print("\n\n❌ Timeout waiting for video (5 minutes)")
        return None
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    result = generate_video_with_sora()
    if result:
        print(f"\n🎉 SUCCESS! Video ready at: {result}")
        print("💡 Homepage will automatically use /hero-video.mp4")
    else:
        print("\n❌ Video generation failed. Check errors above.")
