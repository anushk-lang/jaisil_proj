"""
Extract individual product images from ESPADA catalogue spec pages.
Each page typically shows a product photo alongside specs.
"""
import fitz
import os

PDF_PATH = "/tmp/espada_catalogue.pdf"
IMG_DIR = "/app/frontend/public/families/espada"

# Map sub-types to best representative pages (0-indexed)
PRODUCT_IMAGE_PAGES = {
    "panel-light": [2, 3, 4, 5, 8, 10],      # Pages 3-11: panel products
    "micro-downlight": [15, 16],                # Pages 16-17: micro/mini spots
    "linear-module": [17, 18, 19, 20, 21, 22], # Pages 18-23: linear modules
    "square-spot": [25, 26, 27, 28],            # Pages 26-29: square spots
    "round-spot": [30, 31],                      # Pages 31-32: round spots
    "trimless-recessed": [32, 33, 34, 35, 36],  # Pages 33-37: trimless
    "magnetic-spot": [40, 42, 44, 46, 48],       # Pages 41-49: magnetic
    "linear-system": [55, 56, 57, 58, 60, 62],  # Pages 56-63: linear systems
    "spot-module": [66, 67, 68, 69],             # Pages 67-70: spot modules
    "linear-profile": [70, 71, 72],              # Pages 71-73: linear profiles
    "micro-linear": [73, 74, 75],                # Pages 74-76: micro linear
}

def extract_product_images():
    os.makedirs(IMG_DIR, exist_ok=True)
    doc = fitz.open(PDF_PATH)
    
    for sub_type, pages in PRODUCT_IMAGE_PAGES.items():
        # Use first page as the representative image for the sub-type
        best_page = pages[0]
        if best_page < len(doc):
            page = doc[best_page]
            mat = fitz.Matrix(2.0, 2.0)
            pix = page.get_pixmap(matrix=mat)
            path = f"{IMG_DIR}/{sub_type}.jpg"
            pix.save(path)
            print(f"  {sub_type}: page {best_page+1} -> {path} ({pix.width}x{pix.height})")
        
        # Also save alternate images
        for i, pg in enumerate(pages[1:3], 1):  # Max 2 alternates
            if pg < len(doc):
                page = doc[pg]
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                path = f"{IMG_DIR}/{sub_type}-{i}.jpg"
                pix.save(path)
    
    doc.close()
    print(f"\nTotal images: {len(os.listdir(IMG_DIR))}")

if __name__ == "__main__":
    print("Extracting ESPADA product images...")
    extract_product_images()
