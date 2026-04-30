#!/bin/bash
# Create placeholder thumbnail images for catalogues

cd /app/frontend/public/catalogues/thumbnails

# Create a function to generate SVG placeholder
create_thumbnail() {
    local filename=$1
    local title=$2
    local subtitle=$3
    
    cat > "$filename" << 'SVGEOF'
<svg width="600" height="800" xmlns="http://www.w3.org/2000/svg">
  <!-- Warm gradient background matching design system -->
  <defs>
    <linearGradient id="warmGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:hsl(184, 64%, 96%);stop-opacity:1" />
      <stop offset="55%" style="stop-color:hsl(40, 33%, 98%);stop-opacity:1" />
      <stop offset="100%" style="stop-color:hsl(34, 100%, 96%);stop-opacity:1" />
    </linearGradient>
    
    <!-- Subtle dot pattern -->
    <pattern id="dots" x="0" y="0" width="48" height="48" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="hsl(var(--foreground))" opacity="0.05"/>
    </pattern>
  </defs>
  
  <!-- Background -->
  <rect width="600" height="800" fill="url(#warmGrad)"/>
  <rect width="600" height="800" fill="url(#dots)"/>
  
  <!-- Brass accent bar -->
  <rect x="0" y="0" width="600" height="4" fill="hsl(36, 100%, 50%)" opacity="0.3"/>
  
  <!-- Content -->
  <g transform="translate(300, 400)">
    <!-- Icon -->
    <path d="M-30,-60 L30,-60 L30,60 L-30,60 Z" fill="none" stroke="hsl(36, 100%, 50%)" stroke-width="2"/>
    <path d="M-20,-50 L20,-50 M-20,-30 L20,-30 M-20,-10 L20,-10 M-20,10 L20,10 M-20,30 L20,30 M-20,50 L20,50" stroke="hsl(36, 100%, 50%)" stroke-width="1" opacity="0.3"/>
    
    <!-- Title placeholder -->
    <text x="0" y="120" text-anchor="middle" font-family="system-ui" font-size="32" font-weight="300" fill="hsl(0, 0%, 20%)" letter-spacing="2">TITLE_PLACEHOLDER</text>
    <text x="0" y="160" text-anchor="middle" font-family="system-ui" font-size="18" fill="hsl(0, 0%, 50%)" letter-spacing="1">SUBTITLE_PLACEHOLDER</text>
  </g>
  
  <!-- Bottom accent -->
  <rect x="0" y="796" width="600" height="4" fill="hsl(36, 100%, 50%)" opacity="0.3"/>
</svg>
SVGEOF

    # Replace placeholders
    sed -i "s/TITLE_PLACEHOLDER/$title/g" "$filename"
    sed -i "s/SUBTITLE_PLACEHOLDER/$subtitle/g" "$filename"
}

# Create thumbnails for all catalogues
create_thumbnail "lbp.jpg" "INDOOR 2025" "Catalogue"
create_thumbnail "acoustic-p.jpg" "ACOUSTIC" "Collection"
create_thumbnail "modular-web.jpg" "MODULAR" "System"
create_thumbnail "lumiarc-catelog.jpg" "LUMIARC" "Concept"
create_thumbnail "lumiville-landscape.jpg" "LUMIVILLE" "Landscape"
create_thumbnail "curved-magneto.jpg" "MAGNETO" "Curved"
create_thumbnail "lumideco-designer.jpg" "LUMIDECO" "Designer"
create_thumbnail "magneto-modular.jpg" "MAGNETO" "Modular"
create_thumbnail "espada.jpg" "ESPADA" "Linear"
create_thumbnail "lumiflex-cob.jpg" "COB FLEX" "Seamless"

echo "✓ Created 10 placeholder thumbnails"
