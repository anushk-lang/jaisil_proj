"""
Intelligent Image Mapper
Maps extracted PDF images to product families using page numbers and image analysis
"""
import json
import os
import re
from pathlib import Path

# Load extracted data
with open('/tmp/extracted/extracted_data.json', 'r') as f:
    extracted_data = json.load(f)

# Image directory
IMAGE_DIR = Path('/tmp/extracted/images')

# Product family to page mapping (from our analysis)
FAMILY_PAGE_MAP = {
    'CALLEJON': [40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51],  # Multiple pages
    'LAZIO': [80, 81],
    'MISENO': [90, 91, 92],
    'BRASOV': [36, 37],
    'ADARE': [13, 14],
    'ACOUSTIC': [145, 146],
    'CAIRO': [151],
    'ESSEN': [70, 71],
    'FILONE': [60],
    'IRIS': [106, 107],
    'TOLEDO': [125, 126],
    'VOLSCI': [134, 135, 136, 137],
    'WERDER': [138, 139],
    'TURIN': [127, 128],
    'SIENA': [116],
    'SPIGA': [118, 119],
    'VERONA': [131, 132],
    'ZIRI': [140, 141],
    'CLAVOS': [150],
    'GARNET': [61],
    'NAPLES': [101, 102],
    'RUSTAVI-ADT': [111, 112],
    'ARTITA': [17, 18],
    'ATRANI': [23, 24],
    'BEYNAC': [35],
    'AIKEN': [15, 16],
    'HAMES': [62, 63],
    'REGOLARE': [109],
    'SORIA': [117],
    'STELLO': [121, 122],
    'TIEF': [123, 124],
    'PANEL': [144],
    'ASTIN': [148, 149],
    'CORSO': [152, 153],
}

def get_image_size(image_path):
    """Get image file size in KB"""
    return os.path.getsize(image_path) / 1024

def map_images_to_families():
    """Create mapping of families to their catalog images"""
    
    family_images = {}
    
    for family, pages in FAMILY_PAGE_MAP.items():
        family_images[family] = []
        
        for page_num in pages:
            # Find all images for this page
            pattern = f"page_{page_num}_img_*"
            matching_images = list(IMAGE_DIR.glob(pattern))
            
            for img_path in matching_images:
                # Filter out very small images (likely icons/logos, not product photos)
                size_kb = get_image_size(img_path)
                
                # Only include images > 20KB (product renders are usually 50KB+)
                if size_kb > 20:
                    family_images[family].append({
                        'path': str(img_path),
                        'filename': img_path.name,
                        'page': page_num,
                        'size_kb': round(size_kb, 1)
                    })
        
        # Sort by size (larger images are usually main product renders)
        family_images[family].sort(key=lambda x: x['size_kb'], reverse=True)
    
    return family_images

def copy_images_to_frontend():
    """Copy high-quality product images to frontend public directory"""
    
    # Create directory for catalog images
    catalog_img_dir = Path('/app/frontend/public/catalog-images')
    catalog_img_dir.mkdir(exist_ok=True)
    
    family_images = map_images_to_families()
    
    copied_count = 0
    family_map = {}
    
    for family, images in family_images.items():
        if not images:
            continue
        
        # Take top 4-6 images per family
        top_images = images[:6]
        
        family_slug = family.lower().replace('-', '_').replace(' ', '_')
        family_map[family] = []
        
        for idx, img_info in enumerate(top_images):
            src_path = Path(img_info['path'])
            
            # Create descriptive filename
            ext = src_path.suffix
            dest_filename = f"{family_slug}_{idx+1}{ext}"
            dest_path = catalog_img_dir / dest_filename
            
            # Copy file
            import shutil
            shutil.copy2(src_path, dest_path)
            
            # Store relative URL
            family_map[family].append(f"/catalog-images/{dest_filename}")
            copied_count += 1
    
    # Save mapping
    with open('/tmp/family_image_mapping.json', 'w') as f:
        json.dump(family_map, f, indent=2)
    
    return family_map, copied_count

if __name__ == '__main__':
    print("=" * 70)
    print("🖼️  INTELLIGENT IMAGE MAPPER")
    print("=" * 70)
    
    # Step 1: Analyze and map
    print("\n📊 Step 1: Analyzing extracted images...")
    family_images = map_images_to_families()
    
    total_mapped = sum(len(imgs) for imgs in family_images.values())
    families_with_images = [f for f, imgs in family_images.items() if imgs]
    
    print(f"✅ Mapped {total_mapped} images across {len(families_with_images)} families\n")
    
    # Show sample mapping
    print("Sample mapping:")
    for family in list(families_with_images)[:8]:
        imgs = family_images[family]
        print(f"  {family}: {len(imgs)} images (sizes: {', '.join([str(img['size_kb']) for img in imgs[:3]])} KB)")
    
    # Step 2: Copy to frontend
    print("\n📁 Step 2: Copying images to frontend public directory...")
    family_map, copied_count = copy_images_to_frontend()
    
    print(f"✅ Copied {copied_count} high-quality images to /app/frontend/public/catalog-images/")
    
    # Step 3: Show mapping for seed script
    print("\n📝 Step 3: Image mapping saved to /tmp/family_image_mapping.json")
    print("\n🎯 Usage in seed script:")
    print("   Load mapping: json.load(open('/tmp/family_image_mapping.json'))")
    print("   Use: images=image_map.get(family, [fallback])")
    
    print("\n✅ Image mapping complete!")
    print(f"\nFamilies with catalog images: {len(family_map)}")
    print(f"Total images ready: {copied_count}")
