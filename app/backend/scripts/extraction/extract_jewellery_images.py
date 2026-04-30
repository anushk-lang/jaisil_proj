"""
Extract application images from Jewellery Lights PDF and set up the application.
Pages to extract:
- Page 1: Hero image (jewellery store interior)
- Page 3: Showcase zone image
- Page 4: Ambient/general zone image
- Page 10: Cabinet/display zone
- Page 17: Pole lights in display cases
- Page 27: Window display zone
- Page 35: Spot lighting zone
- Page 41: Linear counter zone
- Pages 45-67: Project highlights
"""
import fitz  # PyMuPDF
import os
import requests

PDF_URL = "https://customer-assets.emergentagent.com/job_b7e16339-4cdc-442f-ac42-6b3d3b9d1dd2/artifacts/ah1phg2a_LB%20-%20Jewellery%20lights.pdf"
OUTPUT_DIR = "/app/frontend/public/applications/jewellery-display"

# Target pages for zone images (0-indexed)
ZONE_PAGES = {
    "hero": 0,       # Page 1 - Main hero
    "showcase": 2,   # Page 3 - Showcase/cabinet displays
    "ambient": 3,    # Page 4 - General ambient
    "cabinet": 9,    # Page 10 - Illuminated shelves
    "accent": 13,    # Page 14 - Close-up jewellery
    "counter": 16,   # Page 17 - Pole lights in cases
    "spotlights": 26, # Page 27 - Luxury store interior
    "linear": 40,    # Page 41 - Linear counter
}

# Project highlight pages (0-indexed)
PROJECT_PAGES = {
    "project-gold-store": 44,    # Page 45
    "project-diamond": 45,       # Page 46
    "project-malabar-1": 54,     # Page 55
    "project-cartier": 56,       # Page 57
    "project-chanel": 57,        # Page 58 (Chanel)
    "project-dior": 58,          # Page 59
    "project-lv": 59,            # Page 60
    "project-bulgari": 66,       # Page 67
    "project-tag": 50,           # Page 51
}

def extract_images():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(f"{OUTPUT_DIR}/projects", exist_ok=True)
    
    # Download PDF
    print("Downloading PDF...")
    resp = requests.get(PDF_URL)
    pdf_path = "/tmp/jewellery_lights.pdf"
    with open(pdf_path, "wb") as f:
        f.write(resp.content)
    print(f"Downloaded {len(resp.content)} bytes")
    
    doc = fitz.open(pdf_path)
    print(f"PDF has {len(doc)} pages")
    
    # Extract zone images (full page renders at high quality)
    for name, page_idx in ZONE_PAGES.items():
        if page_idx < len(doc):
            page = doc[page_idx]
            # Render at 2x for quality
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            output_path = f"{OUTPUT_DIR}/{name}.jpg"
            pix.save(output_path)
            print(f"  Extracted zone image: {name} (page {page_idx+1}) -> {output_path} ({pix.width}x{pix.height})")
    
    # Extract project highlight images
    for name, page_idx in PROJECT_PAGES.items():
        if page_idx < len(doc):
            page = doc[page_idx]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            output_path = f"{OUTPUT_DIR}/projects/{name}.jpg"
            pix.save(output_path)
            print(f"  Extracted project image: {name} (page {page_idx+1}) -> {output_path}")
    
    doc.close()
    print("\nDone! All images extracted.")

if __name__ == "__main__":
    extract_images()
