"""
PDF Catalogue Extractor for Lumibright Products
Extracts product details, images, and order code logic from PDF catalogue
"""

import fitz  # PyMuPDF
import re
import json
from pathlib import Path

def extract_text_and_images(pdf_path, output_dir="/tmp/extracted"):
    """Extract all text and images from PDF"""
    doc = fitz.open(pdf_path)
    
    Path(output_dir).mkdir(exist_ok=True)
    Path(f"{output_dir}/images").mkdir(exist_ok=True)
    
    extracted_data = {
        "pages": [],
        "images": [],
        "products": []
    }
    
    print(f"📄 Processing {len(doc)} pages...")
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Extract text
        text = page.get_text()
        
        # Extract images
        image_list = page.get_images()
        page_images = []
        
        for img_index, img in enumerate(image_list):
            xref = img[0]
            try:
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                # Save image
                image_filename = f"page_{page_num+1}_img_{img_index+1}.{image_ext}"
                image_path = f"{output_dir}/images/{image_filename}"
                
                with open(image_path, "wb") as img_file:
                    img_file.write(image_bytes)
                
                page_images.append({
                    "filename": image_filename,
                    "path": image_path,
                    "size": len(image_bytes)
                })
            except Exception as e:
                print(f"⚠️  Could not extract image {img_index} from page {page_num+1}: {e}")
        
        # Parse product information from text
        products_on_page = parse_product_info(text)
        
        extracted_data["pages"].append({
            "page_number": page_num + 1,
            "text": text,
            "images": page_images,
            "products": products_on_page
        })
        
        extracted_data["images"].extend(page_images)
        extracted_data["products"].extend(products_on_page)
        
        if page_num % 10 == 0:
            print(f"  Processed {page_num+1}/{len(doc)} pages...")
    
    doc.close()
    
    # Save extracted data
    with open(f"{output_dir}/extracted_data.json", "w") as f:
        json.dump(extracted_data, f, indent=2)
    
    print(f"\n✅ Extraction complete!")
    print(f"   - Total pages: {len(doc)}")
    print(f"   - Total images: {len(extracted_data['images'])}")
    print(f"   - Products found: {len(extracted_data['products'])}")
    print(f"   - Output: {output_dir}")
    
    return extracted_data


def parse_product_info(text):
    """
    Parse product information from page text
    Looking for: Product names, SKUs, specifications, order code patterns
    """
    products = []
    
    # Pattern to find product codes (typical format: XXXX-YYY-ZZZ)
    code_pattern = r'\b[A-Z]{2,6}[-\s][A-Z0-9]{2,6}[-\s][A-Z0-9]{2,6}\b'
    
    # Pattern to find specifications
    spec_patterns = {
        'power': r'(\d+W)',
        'cct': r'(2700K|3000K|4000K|5000K|6000K|6500K)',
        'cri': r'CRI[:\s]*>?(\d+)',
        'ip_rating': r'IP(\d{2})',
        'beam_angle': r'(\d+)°',
        'dimensions': r'(Ø\d+[xX×]\d+(?:mm)?|[\d\.]+mm)',
        'lumen': r'(\d+)\s*lm',
    }
    
    # Look for product family names (usually in caps at start of line)
    family_pattern = r'^([A-Z]{3,15})\s+(?:SERIES|RANGE)?'
    
    found_codes = re.findall(code_pattern, text)
    
    # Extract specs
    specs = {}
    for key, pattern in spec_patterns.items():
        matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
        if matches:
            specs[key] = matches
    
    if found_codes or specs:
        products.append({
            "codes_found": found_codes,
            "specifications": specs,
            "raw_text_snippet": text[:500] if text else ""
        })
    
    return products


def analyze_order_code_structure(extracted_data):
    """
    Analyze the order code structure to understand the formula
    Example: LAZIO-12W-3000K-WH-24 = Family + Power + CCT + Color + BeamAngle
    """
    print("\n🔍 Analyzing Order Code Structure...")
    
    all_codes = []
    for page in extracted_data["pages"]:
        for product in page["products"]:
            all_codes.extend(product.get("codes_found", []))
    
    print(f"\nFound {len(all_codes)} potential product codes:")
    for i, code in enumerate(all_codes[:20]):  # Show first 20
        print(f"  {i+1}. {code}")
    
    # Analyze patterns
    if all_codes:
        print("\n📋 Code Structure Analysis:")
        print("  Typical format appears to be: [FAMILY]-[SPEC1]-[SPEC2]-...")
        print("  Components likely include: Power, CCT, Color, Beam Angle, Mounting")
    
    return all_codes


if __name__ == "__main__":
    pdf_path = "/tmp/lumibright_catalogue.pdf"
    
    print("=" * 60)
    print("🔧 LUMIBRIGHT PDF Catalogue Extractor")
    print("=" * 60)
    
    if not Path(pdf_path).exists():
        print(f"❌ PDF not found at {pdf_path}")
        exit(1)
    
    # Extract everything
    data = extract_text_and_images(pdf_path)
    
    # Analyze order codes
    codes = analyze_order_code_structure(data)
    
    print("\n" + "=" * 60)
    print("✅ Extraction complete! Check /tmp/extracted/ for results")
    print("=" * 60)
