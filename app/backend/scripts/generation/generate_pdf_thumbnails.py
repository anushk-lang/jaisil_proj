#!/usr/bin/env python3
"""
Generate thumbnail images from PDF first pages
"""

import os
import sys
from pdf2image import convert_from_path
from PIL import Image

pdf_dir = "/app/frontend/public/catalogues/pdfs"
thumb_dir = "/app/frontend/public/catalogues/thumbnails"

# Ensure thumbnail directory exists
os.makedirs(thumb_dir, exist_ok=True)

# Get all PDF files
pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

print(f"Found {len(pdf_files)} PDF files")

for pdf_file in pdf_files:
    pdf_path = os.path.join(pdf_dir, pdf_file)
    thumb_name = pdf_file.replace('.pdf', '.jpg')
    thumb_path = os.path.join(thumb_dir, thumb_name)
    
    # Skip if thumbnail already exists
    if os.path.exists(thumb_path):
        print(f"✓ {thumb_name} already exists")
        continue
    
    try:
        print(f"Generating {thumb_name}...")
        
        # Convert first page only
        images = convert_from_path(pdf_path, first_page=1, last_page=1, dpi=150)
        
        if images:
            # Get first page
            img = images[0]
            
            # Resize to standard thumbnail size (300x400)
            img.thumbnail((300, 400), Image.Resampling.LANCZOS)
            
            # Save as JPEG
            img.save(thumb_path, 'JPEG', quality=85, optimize=True)
            
            print(f"✓ Generated {thumb_name}")
        
    except Exception as e:
        print(f"✗ Failed to generate {thumb_name}: {str(e)}")

print("\nDone! Generated thumbnails from PDFs")
