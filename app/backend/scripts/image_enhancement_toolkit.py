"""
LumiBright Image Enhancement Toolkit
=====================================
Professional image processing tools for product catalog images.

Created: March 2026
Purpose: Extract, upscale, and enhance product images from PDF catalog
         and external sources for high-quality web display.

USAGE:
    python image_enhancement_toolkit.py --input /path/to/image.jpg --output /path/output/ --method enhanced

METHODS AVAILABLE:
    1. lanczos_4x: Traditional 4x upscaling with Lanczos interpolation
    2. enhanced: Lanczos + sharpening + contrast + unsharp mask (RECOMMENDED)
    3. opencv: OpenCV-based upscaling with edge enhancement
    4. ai_replicate: AI super-resolution via Replicate API (requires REPLICATE_API_TOKEN)
    5. ai_fal: AI super-resolution via fal.ai (requires FAL_KEY)
"""

import os
import sys
from PIL import Image, ImageEnhance, ImageFilter
import argparse
from pathlib import Path


def upscale_lanczos_4x(input_path, output_path, scale=4):
    """
    Basic 4x upscaling using Lanczos interpolation.
    Fast, no dependencies beyond PIL.
    
    Args:
        input_path: Path to source image
        output_path: Path for output image
        scale: Upscaling factor (default: 4)
    """
    img = Image.open(input_path)
    new_size = (img.size[0] * scale, img.size[1] * scale)
    upscaled = img.resize(new_size, Image.LANCZOS)
    upscaled.save(output_path, 'JPEG', quality=95, optimize=True)
    
    return upscaled.size


def upscale_enhanced(input_path, output_path, scale=4):
    """
    RECOMMENDED: Enhanced upscaling with multiple quality improvements.
    
    Steps:
    1. Lanczos 4x upscale
    2. Sharpness enhancement (1.8x)
    3. Contrast boost (1.1x)
    4. Unsharp mask for edge definition
    
    Best for: Product photography from compressed PDFs (325x325px sources)
    """
    img = Image.open(input_path)
    orig_size = img.size
    
    # 4x upscale with Lanczos
    new_size = (img.size[0] * scale, img.size[1] * scale)
    upscaled = img.resize(new_size, Image.LANCZOS)
    
    # Apply enhancements
    enhancer = ImageEnhance.Sharpness(upscaled)
    upscaled = enhancer.enhance(1.8)
    
    enhancer = ImageEnhance.Contrast(upscaled)
    upscaled = enhancer.enhance(1.1)
    
    # Unsharp mask for crisp edges
    upscaled = upscaled.filter(ImageFilter.UnsharpMask(radius=1, percent=120, threshold=3))
    
    # Save with maximum quality
    upscaled.save(output_path, 'JPEG', quality=98, optimize=True)
    
    print(f"  Enhanced: {orig_size[0]}x{orig_size[1]} → {new_size[0]}x{new_size[1]}")
    return upscaled.size


def upscale_opencv(input_path, output_path, scale=4):
    """
    OpenCV-based upscaling with edge enhancement and denoising.
    Requires: opencv-contrib-python
    
    Good for: Technical drawings, diagrams with text
    """
    try:
        import cv2
        import numpy as np
    except ImportError:
        print("❌ OpenCV not installed. Run: pip install opencv-contrib-python")
        return None
    
    img_pil = Image.open(input_path)
    img = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    
    # Upscale
    height, width = img.shape[:2]
    new_size = (width * scale, height * scale)
    upscaled = cv2.resize(img, new_size, interpolation=cv2.INTER_LANCZOS4)
    
    # Edge enhancement
    kernel = np.array([[-1,-1,-1], [-1, 9,-1], [-1,-1,-1]])
    sharpened = cv2.filter2D(upscaled, -1, kernel * 0.5)
    
    # Light denoising
    final = cv2.fastNlMeansDenoisingColored(sharpened, None, 10, 10, 7, 21)
    
    # Save
    final_pil = Image.fromarray(cv2.cvtColor(final, cv2.COLOR_BGR2RGB))
    final_pil.save(output_path, quality=95, optimize=True)
    
    return final_pil.size


def upscale_ai_replicate(input_path, output_path, api_token=None):
    """
    AI Super-Resolution using Replicate's Real-ESRGAN.
    
    Requires:
        pip install replicate
        REPLICATE_API_TOKEN environment variable or pass api_token parameter
    
    Cost: ~$0.0008 per image
    Best for: Maximum quality, removes compression artifacts
    """
    try:
        import replicate
        import urllib.request
    except ImportError:
        print("❌ Replicate not installed. Run: pip install replicate")
        return None
    
    if api_token:
        os.environ["REPLICATE_API_TOKEN"] = api_token
    
    if not os.environ.get("REPLICATE_API_TOKEN"):
        print("❌ REPLICATE_API_TOKEN not set")
        return None
    
    try:
        # Run Real-ESRGAN
        output = replicate.run(
            "nightmareai/real-esrgan:42fed1c4974146d4d2414e2be2c5277c7fcf05fcc3a73abf41610695738c1d7b",
            input={
                "image": open(input_path, "rb"),
                "scale": 4,
                "face_enhance": False
            }
        )
        
        # Download result
        urllib.request.urlretrieve(output, output_path)
        
        img = Image.open(output_path)
        print(f"  AI Upscaled: {img.size[0]}x{img.size[1]}px")
        return img.size
        
    except Exception as e:
        print(f"❌ Replicate error: {str(e)}")
        return None


def upscale_ai_fal(input_path, output_path, api_key=None):
    """
    AI Super-Resolution using fal.ai ESRGAN.
    
    Requires:
        pip install fal-client
        FAL_KEY environment variable or pass api_key parameter
    
    Cost: Similar to Replicate (~$0.001 per image)
    """
    try:
        import fal_client
        import urllib.request
    except ImportError:
        print("❌ fal-client not installed. Run: pip install fal-client")
        return None
    
    if api_key:
        os.environ["FAL_KEY"] = api_key
    
    if not os.environ.get("FAL_KEY"):
        print("❌ FAL_KEY not set")
        return None
    
    try:
        # Upload image
        image_url = fal_client.upload_file(input_path)
        
        # Run ESRGAN
        result = fal_client.subscribe(
            "fal-ai/esrgan",
            arguments={
                "image_url": image_url,
                "scale": 4
            }
        )
        
        # Download result
        output_url = result['image']['url']
        urllib.request.urlretrieve(output_url, output_path)
        
        img = Image.open(output_path)
        print(f"  AI Upscaled: {img.size[0]}x{img.size[1]}px")
        return img.size
        
    except Exception as e:
        print(f"❌ fal.ai error: {str(e)}")
        return None


def extract_product_images_from_pdf(pdf_path, product_name, page_num, output_dir, min_size=200):
    """
    Extract product images from a specific PDF page.
    
    Args:
        pdf_path: Path to PDF catalog
        product_name: Product family name (e.g., "CALLEJON")
        page_num: Page number (0-indexed)
        output_dir: Where to save extracted images
        min_size: Minimum width/height to consider (default: 200px)
    
    Returns:
        List of extracted image paths
    """
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("❌ PyMuPDF not installed. Run: pip install PyMuPDF")
        return []
    
    os.makedirs(output_dir, exist_ok=True)
    
    doc = fitz.open(pdf_path)
    page = doc[page_num]
    images = page.get_images()
    
    extracted = []
    
    for img_idx, img in enumerate(images):
        xref = img[0]
        try:
            base_image = doc.extract_image(xref)
            image_bytes = base_image['image']
            ext = base_image['ext']
            width = base_image['width']
            height = base_image['height']
            
            # Only save reasonably sized product images
            if width >= min_size and height >= min_size and len(image_bytes) > 3000:
                output_path = os.path.join(output_dir, f'{product_name.lower()}_original_{len(extracted) + 1}.{ext}')
                with open(output_path, 'wb') as f:
                    f.write(image_bytes)
                
                extracted.append(output_path)
                print(f"  ✓ Extracted: {width}x{height}px → {output_path}")
        except:
            pass
    
    doc.close()
    return extracted


def batch_process_images(input_dir, output_dir, method='enhanced', scale=4):
    """
    Process all images in a directory.
    
    Args:
        input_dir: Directory containing source images
        output_dir: Directory for processed images
        method: 'lanczos_4x', 'enhanced', 'opencv', 'ai_replicate', 'ai_fal'
        scale: Upscaling factor (default: 4)
    """
    os.makedirs(output_dir, exist_ok=True)
    
    methods = {
        'lanczos_4x': upscale_lanczos_4x,
        'enhanced': upscale_enhanced,
        'opencv': upscale_opencv,
        'ai_replicate': upscale_ai_replicate,
        'ai_fal': upscale_ai_fal,
    }
    
    if method not in methods:
        print(f"❌ Unknown method: {method}")
        print(f"   Available: {', '.join(methods.keys())}")
        return []
    
    upscale_func = methods[method]
    processed = []
    
    for filename in os.listdir(input_dir):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            input_path = os.path.join(input_dir, filename)
            output_filename = f"enhanced_{filename.replace('.png', '.jpg')}"
            output_path = os.path.join(output_dir, output_filename)
            
            print(f"\nProcessing: {filename}")
            
            try:
                if method in ['ai_replicate', 'ai_fal']:
                    result = upscale_func(input_path, output_path)
                else:
                    result = upscale_func(input_path, output_path, scale)
                
                if result:
                    processed.append(output_path)
                    print(f"  ✅ Saved: {output_path}")
            except Exception as e:
                print(f"  ❌ Failed: {str(e)}")
    
    return processed


def create_comparison_image(original_path, upscaled_path, output_path):
    """
    Create side-by-side comparison image.
    Useful for quality assessment.
    """
    from PIL import ImageDraw
    
    orig = Image.open(original_path)
    upscaled = Image.open(upscaled_path)
    
    # Resize upscaled to match original for fair comparison
    upscaled_resized = upscaled.resize(orig.size, Image.LANCZOS)
    
    # Create comparison
    comparison = Image.new('RGB', (orig.size[0] * 2 + 60, orig.size[1] + 60), 'white')
    comparison.paste(orig, (20, 40))
    comparison.paste(upscaled_resized, (orig.size[0] + 40, 40))
    
    # Add labels
    draw = ImageDraw.Draw(comparison)
    draw.text((20, 10), f"ORIGINAL ({orig.size[0]}x{orig.size[1]})", fill='black')
    draw.text((orig.size[0] + 40, 10), f"UPSCALED ({upscaled.size[0]}x{upscaled.size[1]})", fill='black')
    
    comparison.save(output_path, quality=90)
    return output_path


# ============================================================================
# MAIN CLI
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description='LumiBright Image Enhancement Toolkit')
    parser.add_argument('--input', required=True, help='Input image or directory')
    parser.add_argument('--output', required=True, help='Output directory')
    parser.add_argument('--method', default='enhanced', 
                        choices=['lanczos_4x', 'enhanced', 'opencv', 'ai_replicate', 'ai_fal'],
                        help='Enhancement method')
    parser.add_argument('--scale', type=int, default=4, help='Upscaling factor (default: 4)')
    parser.add_argument('--pdf-extract', help='Extract from PDF: format: path/to/file.pdf:page_number:product_name')
    
    args = parser.parse_args()
    
    print("="*70)
    print("🎨 LUMIBRIGHT IMAGE ENHANCEMENT TOOLKIT")
    print("="*70)
    print(f"\nMethod: {args.method}")
    print(f"Scale: {args.scale}x")
    print()
    
    # PDF extraction mode
    if args.pdf_extract:
        parts = args.pdf_extract.split(':')
        if len(parts) != 3:
            print("❌ PDF extract format: path/to/file.pdf:page_number:product_name")
            return
        
        pdf_path, page_num, product_name = parts
        page_num = int(page_num) - 1  # Convert to 0-indexed
        
        print(f"📄 Extracting from PDF: {pdf_path}")
        print(f"   Page: {page_num + 1}")
        print(f"   Product: {product_name}\n")
        
        temp_dir = f'/tmp/pdf_extract_{product_name}'
        extracted = extract_product_images_from_pdf(pdf_path, product_name, page_num, temp_dir)
        
        if not extracted:
            print(f"\n❌ No images found for {product_name} on page {page_num + 1}")
            return
        
        print(f"\n✅ Extracted {len(extracted)} images")
        args.input = temp_dir
    
    # Process images
    input_path = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if input_path.is_file():
        # Single file
        output_path = output_dir / f"enhanced_{input_path.name.replace('.png', '.jpg')}"
        
        if args.method == 'enhanced':
            upscale_enhanced(str(input_path), str(output_path), args.scale)
        elif args.method == 'lanczos_4x':
            upscale_lanczos_4x(str(input_path), str(output_path), args.scale)
        elif args.method == 'opencv':
            upscale_opencv(str(input_path), str(output_path), args.scale)
        elif args.method == 'ai_replicate':
            upscale_ai_replicate(str(input_path), str(output_path))
        elif args.method == 'ai_fal':
            upscale_ai_fal(str(input_path), str(output_path))
        
        print(f"\n✅ Processed: {output_path}")
    
    elif input_path.is_dir():
        # Batch process directory
        processed = batch_process_images(str(input_path), str(output_dir), args.method, args.scale)
        print(f"\n✅ Processed {len(processed)} images")
        print(f"   Output directory: {output_dir}")
    
    else:
        print(f"❌ Input not found: {input_path}")


if __name__ == '__main__':
    if len(sys.argv) > 1:
        main()
    else:
        print(__doc__)
        print("\nEXAMPLES:")
        print()
        print("  # Extract and enhance from PDF:")
        print("  python image_enhancement_toolkit.py \\")
        print("    --pdf-extract '/app/catalog.pdf:40:CALLEJON' \\")
        print("    --output /app/frontend/public/catalog-images/CALLEJON \\")
        print("    --method enhanced")
        print()
        print("  # Enhance existing images:")
        print("  python image_enhancement_toolkit.py \\")
        print("    --input /tmp/product_photos/ \\")
        print("    --output /app/frontend/public/catalog-images/ \\")
        print("    --method enhanced")
        print()
        print("  # AI upscaling (requires API key):")
        print("  export REPLICATE_API_TOKEN='your_token'")
        print("  python image_enhancement_toolkit.py \\")
        print("    --input photo.jpg \\")
        print("    --output /app/frontend/public/ \\")
        print("    --method ai_replicate")
