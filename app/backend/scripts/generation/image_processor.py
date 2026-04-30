"""
Professional E-Commerce Image Processing Pipeline
- AI background removal
- Smart cropping to product bounds
- Uniform sizing with 85% product fill ratio
- Color grading for visual consistency
- Resolution enhancement
"""

import io
import requests
import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter
from rembg import remove
from typing import Tuple, Optional


class ProductImageProcessor:
    """Process product images for professional e-commerce display"""
    
    def __init__(
        self,
        target_size: Tuple[int, int] = (1200, 1200),
        product_fill_ratio: float = 0.85,
        background_color: Tuple[int, int, int] = (255, 255, 255)
    ):
        """
        Initialize processor with target specifications
        
        Args:
            target_size: Final output dimensions (width, height)
            product_fill_ratio: How much of frame product should occupy (0.85 = 85%)
            background_color: RGB background color
        """
        self.target_size = target_size
        self.product_fill_ratio = product_fill_ratio
        self.background_color = background_color
        
    def download_image(self, url: str) -> Optional[Image.Image]:
        """Download image from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return Image.open(io.BytesIO(response.content))
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            return None
    
    def remove_background(self, img: Image.Image) -> Image.Image:
        """Remove background using AI (rembg)"""
        # Ensure RGB/RGBA mode
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGBA')
        
        # Remove background
        img_no_bg = remove(img)
        return img_no_bg
    
    def get_product_bounds(self, img: Image.Image) -> Tuple[int, int, int, int]:
        """
        Find tight bounding box around non-transparent pixels
        Returns: (left, top, right, bottom)
        """
        # Convert to numpy array
        img_array = np.array(img)
        
        # Get alpha channel (transparency)
        if img_array.shape[2] == 4:  # RGBA
            alpha = img_array[:, :, 3]
        else:
            # If no alpha, use luminosity threshold
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            _, alpha = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
        
        # Find non-zero pixels (product pixels)
        rows = np.any(alpha > 10, axis=1)
        cols = np.any(alpha > 10, axis=0)
        
        if not rows.any() or not cols.any():
            # If no product detected, return full image bounds
            return (0, 0, img.width, img.height)
        
        top, bottom = np.where(rows)[0][[0, -1]]
        left, right = np.where(cols)[0][[0, -1]]
        
        # Add small margin (2% of detected size)
        margin_x = int((right - left) * 0.02)
        margin_y = int((bottom - top) * 0.02)
        
        left = max(0, left - margin_x)
        right = min(img.width, right + margin_x)
        top = max(0, top - margin_y)
        bottom = min(img.height, bottom + margin_y)
        
        return (left, top, right, bottom)
    
    def apply_color_grading(self, img: Image.Image) -> Image.Image:
        """
        Apply consistent color grading for catalog uniformity
        - Normalize brightness
        - Enhance contrast slightly
        - Neutral color temperature
        - Slight sharpening
        """
        # Convert to RGB if RGBA
        if img.mode == 'RGBA':
            # Create white background
            background = Image.new('RGB', img.size, self.background_color)
            background.paste(img, mask=img.split()[3])  # Use alpha as mask
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # 1. Normalize brightness (target mid-tone around 128)
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.1)  # Slightly brighter
        
        # 2. Enhance contrast for product clarity
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.15)  # 15% more contrast
        
        # 3. Color balance correction using OpenCV
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) for consistency
        lab = cv2.cvtColor(img_cv, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        lab = cv2.merge([l, a, b])
        img_cv = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        # Convert back to PIL
        img = Image.fromarray(cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB))
        
        # 4. Subtle sharpening for product clarity
        img = img.filter(ImageFilter.UnsharpMask(radius=1, percent=120, threshold=3))
        
        return img
    
    def center_and_pad(
        self,
        img: Image.Image,
        bounds: Tuple[int, int, int, int]
    ) -> Image.Image:
        """
        Crop to product bounds, center in target canvas with uniform sizing
        Product fills 85% of canvas (professional e-commerce standard)
        """
        left, top, right, bottom = bounds
        
        # Crop to product bounds
        product_img = img.crop((left, top, right, bottom))
        
        # Calculate dimensions for 85% fill
        max_product_width = int(self.target_size[0] * self.product_fill_ratio)
        max_product_height = int(self.target_size[1] * self.product_fill_ratio)
        
        # Resize maintaining aspect ratio to fit within 85% bounds
        product_img.thumbnail((max_product_width, max_product_height), Image.Resampling.LANCZOS)
        
        # Create final canvas with white background
        final_img = Image.new('RGB', self.target_size, self.background_color)
        
        # Center the product
        paste_x = (self.target_size[0] - product_img.width) // 2
        paste_y = (self.target_size[1] - product_img.height) // 2
        
        # Paste with alpha if available
        if product_img.mode == 'RGBA':
            final_img.paste(product_img, (paste_x, paste_y), product_img.split()[3])
        else:
            final_img.paste(product_img, (paste_x, paste_y))
        
        return final_img
    
    def enhance_resolution(self, img: Image.Image) -> Image.Image:
        """Upscale if image is too small for target size"""
        if img.width < self.target_size[0] or img.height < self.target_size[1]:
            # Calculate upscale factor
            scale_factor = max(
                self.target_size[0] / img.width,
                self.target_size[1] / img.height
            )
            
            # Only upscale up to 2x to avoid quality loss
            if scale_factor > 2:
                scale_factor = 2
            
            new_size = (
                int(img.width * scale_factor),
                int(img.height * scale_factor)
            )
            
            # Use LANCZOS for high-quality upscaling
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        return img
    
    def process_image(
        self,
        input_source: str,
        output_path: Optional[str] = None,
        skip_bg_removal: bool = False
    ) -> Tuple[Image.Image, dict]:
        """
        Complete processing pipeline
        
        Args:
            input_source: URL or file path
            output_path: Where to save processed image (optional)
            skip_bg_removal: Skip background removal step
            
        Returns:
            (processed_image, metadata_dict)
        """
        metadata = {
            'original_size': None,
            'cropped_bounds': None,
            'final_size': self.target_size,
            'background_removed': not skip_bg_removal
        }
        
        # Step 1: Load image
        if input_source.startswith('http'):
            img = self.download_image(input_source)
        else:
            img = Image.open(input_source)
        
        if img is None:
            raise ValueError(f"Failed to load image from {input_source}")
        
        metadata['original_size'] = img.size
        
        # Step 2: Enhance resolution if needed
        img = self.enhance_resolution(img)
        
        # Step 3: Remove background (optional)
        if not skip_bg_removal:
            img = self.remove_background(img)
        
        # Step 4: Find product bounds
        bounds = self.get_product_bounds(img)
        metadata['cropped_bounds'] = bounds
        
        # Step 5: Center and pad to target size
        img = self.center_and_pad(img, bounds)
        
        # Step 6: Apply color grading for consistency
        img = self.apply_color_grading(img)
        
        # Step 7: Save if output path provided
        if output_path:
            img.save(output_path, 'PNG', quality=95, optimize=True)
            metadata['output_path'] = output_path
        
        return img, metadata


def process_single_image_demo(image_url: str, output_path: str = "/tmp/processed_demo.png"):
    """Demo function to test on a single image"""
    processor = ProductImageProcessor(
        target_size=(1200, 1200),
        product_fill_ratio=0.85,
        background_color=(255, 255, 255)
    )
    
    print(f"Processing: {image_url}")
    processed_img, metadata = processor.process_image(image_url, output_path)
    
    print(f"✓ Processed successfully!")
    print(f"  Original size: {metadata['original_size']}")
    print(f"  Cropped bounds: {metadata['cropped_bounds']}")
    print(f"  Final size: {metadata['final_size']}")
    print(f"  Saved to: {output_path}")
    
    return processed_img, metadata


if __name__ == "__main__":
    # Test with a sample image
    test_url = "https://example.com/product.jpg"
    process_single_image_demo(test_url)
