#!/bin/bash
# Download all catalogues PDFs and thumbnails from lumibright.co.uk

set -e

echo "=================================================="
echo "Downloading Catalogues from lumibright.co.uk"
echo "=================================================="

cd /app/frontend/public/catalogues

# Create directories
mkdir -p pdfs thumbnails

# Download PDFs
echo ""
echo "Downloading PDFs..."
cd pdfs

# Main Catalogues
curl -L -o "LUMIBRIGHT-PRO_INDOOR_CATALOGUE_25.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIBRIGHT-PRO_INDOOR_CATALOGUE_25.pdf" 2>&1 | grep -v "^  "
echo "✓ Indoor Catalogue 2025"

curl -L -o "LB_acoustics_1_low_.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LB_acoustics_1_low_.pdf" 2>&1 | grep -v "^  "
echo "✓ Acoustic Lighting"

curl -L -o "MODULAR.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/MODULAR.pdf" 2>&1 | grep -v "^  "
echo "✓ Modular System"

curl -L -o "lumiarc-lighting-concept-look-book.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumiarc-lighting-concept-look-book.pdf" 2>&1 | grep -v "^  "
echo "✓ LumiArc Concept"

curl -L -o "lumiville-landscape-lighting-catalogue-version-1.0.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumiville-landscape-lighting-catalogue-version-1.0.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumiville Landscape"

curl -L -o "curved-magento-modular-lighting-system.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/curved-magento-modular-lighting-system.pdf" 2>&1 | grep -v "^  "
echo "✓ Curved Magneto"

curl -L -o "lumideco-designer-collections.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumideco-designer-collections.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumideco Designer"

curl -L -o "Magnetic_Modular_Lighting_System.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/Magnetic_Modular_Lighting_System.pdf" 2>&1 | grep -v "^  "
echo "✓ Magnetic Modular"

curl -L -o "linear-is-the-new-light-espada-collections.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/linear-is-the-new-light-espada-collections.pdf" 2>&1 | grep -v "^  "
echo "✓ Espada Collections"

curl -L -o "seamless-led-ribbon-a-cob-flexible-technology-collection-2020.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/seamless-led-ribbon-a-cob-flexible-technology-collection-2020.pdf" 2>&1 | grep -v "^  "
echo "✓ COB Flexible"

curl -L -o "lumibright-indoor-designer-wall-lights-collection.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumibright-indoor-designer-wall-lights-collection.pdf" 2>&1 | grep -v "^  "
echo "✓ Indoor Wall Lights"

curl -L -o "LUMIBRIGHT-Proud-to-Introduce-LUMIVILLE-Collection.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIBRIGHT-Proud-to-Introduce-LUMIVILLE-Collection.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumiville Collection"

curl -L -o "LUMIDECO-Collections.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIDECO-Collections.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumideco Collections"

curl -L -o "LUMIFLEX-Catalogue-Vol-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIFLEX-Catalogue-Vol-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumiflex Vol 4.1"

curl -L -o "LUMIRETRO-Catalogue-Vol-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIRETRO-Catalogue-Vol-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumiretro Vol 4.1"

curl -L -o "lumibright-outdoor-catalogue-vol-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumibright-outdoor-catalogue-vol-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Outdoor Vol 4.1"

curl -L -o "LUMIPRO-Catalogue-Vol-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIPRO-Catalogue-Vol-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumipro Vol 4.1"

curl -L -o "REFLEXO-LUMIBRIGHT_1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/REFLEXO-LUMIBRIGHT_1.pdf" 2>&1 | grep -v "^  "
echo "✓ Reflexo"

curl -L -o "GIRO-MODULAR-COLLECTION-2020.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/GIRO-MODULAR-COLLECTION-2020.pdf" 2>&1 | grep -v "^  "
echo "✓ Giro Modular"

curl -L -o "lumibright-indoor-catalogue-vol-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumibright-indoor-catalogue-vol-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Indoor Vol 4.1"

# Quick Books
echo ""
echo "Downloading Quick Books..."

curl -L -o "Lumipro_QuickBook_-Trimless_Bendable_Aluminum_Profile.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/Lumipro_QuickBook_-Trimless_Bendable_Aluminum_Profile.pdf" 2>&1 | grep -v "^  "
echo "✓ Bendable Profile"

curl -L -o "LUMITRONIX-_QUICK_BOOK_V1.0_MODULES_DRIVERS.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMITRONIX-_QUICK_BOOK_V1.0_MODULES_DRIVERS.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumitronix Modules"

curl -L -o "magneto_-_all_in_one_r3_-_lowres.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/magneto_-_all_in_one_r3_-_lowres.pdf" 2>&1 | grep -v "^  "
echo "✓ Magneto All in One"

curl -L -o "lumibrick-quickbook-2020.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumibrick-quickbook-2020.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumibrick"

curl -L -o "LUMIBRIGHT-Outdoor-QuickBook-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIBRIGHT-Outdoor-QuickBook-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Outdoor Quickbook"

curl -L -o "LUMIBRIGHT-Indoor-QuickBook-Vol-4-2.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIBRIGHT-Indoor-QuickBook-Vol-4-2.pdf" 2>&1 | grep -v "^  "
echo "✓ Indoor Quickbook"

curl -L -o "LUMIRETRO-QuickBook-Vol-4.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIRETRO-QuickBook-Vol-4.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumiretro Quickbook"

curl -L -o "LUMIPRO-QuickBook-Vol-5.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMIPRO-QuickBook-Vol-5.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumipro Quickbook"

curl -L -o "lumisys-quickbook-vol-5.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumisys-quickbook-vol-5.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumisys"

curl -L -o "lumiflex-quickbook-vol-5.1.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/lumiflex-quickbook-vol-5.1.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumiflex Quickbook"

curl -L -o "LUMITRONIX.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LUMITRONIX.pdf" 2>&1 | grep -v "^  "
echo "✓ Lumitronix"

# Publications
echo ""
echo "Downloading Publications..."

curl -L -o "LB_Sky_Light.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/LB_Sky_Light.pdf" 2>&1 | grep -v "^  "
echo "✓ Skylight Series"

curl -L -o "verona_series.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/verona_series.pdf" 2>&1 | grep -v "^  "
echo "✓ Verona Series"

curl -L -o "Modular-System-for-Indoor-Architectural-Lighting.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/Modular-System-for-Indoor-Architectural-Lighting.pdf" 2>&1 | grep -v "^  "
echo "✓ Modular Brochure"

curl -L -o "uv-led-disinfection-lamp.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/uv-led-disinfection-lamp.pdf" 2>&1 | grep -v "^  "
echo "✓ UV LED"

curl -L -o "Grain_Series_New_Arrival.pdf" "https://lumibright.co.uk/media/catalogue/tmp/pdf/Grain_Series_New_Arrival.pdf" 2>&1 | grep -v "^  "
echo "✓ Grain Series"

# Download thumbnails
echo ""
echo "Downloading Thumbnails..."
cd ../thumbnails

curl -L -o "lbp.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lbp.jpg" 2>&1 | grep -v "^  "
curl -L -o "acoustic-p.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/acoustic-p.jpg" 2>&1 | grep -v "^  "
curl -L -o "modular-web.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/modular-web.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiarc-catelog.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiarc-catelog.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiville-landscape.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiville-landscape.jpg" 2>&1 | grep -v "^  "
curl -L -o "curved-magneto.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/curved-magneto.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumideco-designer.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumideco-designer.jpg" 2>&1 | grep -v "^  "
curl -L -o "magneto-modular.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/magneto-modular.jpg" 2>&1 | grep -v "^  "
curl -L -o "espada.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/espada.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiflex-cob.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiflex-cob.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiindoor.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiindoor.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiville.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiville.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumideco-2018.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumideco-2018.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiflex-vol4.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiflex-vol4.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiretro.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiretro.jpg" 2>&1 | grep -v "^  "
curl -L -o "outdoor-vol4.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/outdoor-vol4.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumipro-vol4.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumipro-vol4.jpg" 2>&1 | grep -v "^  "
curl -L -o "reflexo.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/reflexo.jpg" 2>&1 | grep -v "^  "
curl -L -o "giro-modular.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/giro-modular.jpg" 2>&1 | grep -v "^  "
curl -L -o "lb-indoor-vol4.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lb-indoor-vol4.jpg" 2>&1 | grep -v "^  "

# Quick book thumbnails
curl -L -o "bendable.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/BENDABLE.jpg" 2>&1 | grep -v "^  "
curl -L -o "module-drivers.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/module-drivers.jpg" 2>&1 | grep -v "^  "
curl -L -o "magneto-quickbook.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/magneto-quickbook.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumibrick.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumibrick.jpg" 2>&1 | grep -v "^  "
curl -L -o "outdoor-quickbook.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/outdoor-quickbook.jpg" 2>&1 | grep -v "^  "
curl -L -o "indoor-quickbook.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/indoor-quickbook.jpg" 2>&1 | grep -v "^  "
curl -L -o "retro-quickbook.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/retro-quickbook.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumipro-quickbook.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumipro-quickbook.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumisys.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumisys.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumiflex-quickbook.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumiflex-quickbook.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumitronix.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumitronix.jpg" 2>&1 | grep -v "^  "

# Publication thumbnails
curl -L -o "skylight.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/skylight.jpg" 2>&1 | grep -v "^  "
curl -L -o "verona-series.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/verona-series.jpg" 2>&1 | grep -v "^  "
curl -L -o "modular-brochure.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/modular-brochure.jpg" 2>&1 | grep -v "^  "
curl -L -o "lumihealth.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/lumihealth.jpg" 2>&1 | grep -v "^  "
curl -L -o "grain-series.jpg" "https://lumibright.co.uk/media/catalogue/tmp/image/grain-series.jpg" 2>&1 | grep -v "^  "

echo "✓ All thumbnails downloaded"

echo ""
echo "=================================================="
echo "Download Complete!"
echo "=================================================="
echo ""
echo "Downloaded:"
echo "  - 20 Catalogue PDFs"
echo "  - 11 Quick Book PDFs"
echo "  - 5 Publication PDFs"
echo "  - 36 Thumbnail images"
echo ""
