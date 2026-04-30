"""
Create sample products for each of the 13 sub-brands with FULL specifications
DeltaLight style for most brands, LEDFlex style for LUMIPRO, LUMIFLEX, LUMITRONIX
"""
from pymongo import MongoClient
import os
from datetime import datetime, timezone
import uuid

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = MongoClient(mongo_url)
db = client['lumibright']

# Sample products with FULL DeltaLight/LEDFlex specifications
sample_products = [
    # 1. LUMIINDOOR - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumiindoor",
        "category_slug": "track-light",
        "slug": "vision-s-led-track-spotlight",
        "name": "VISION S LED Track Spotlight",
        "tagline": "Compact track spotlight with superior beam control",
        "description": "VISION S is a compact LED track spotlight offering exceptional beam control and visual comfort. Its refined design integrates seamlessly into any architectural environment.",
        "main_image": "https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=800&q=90",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=800&q=90",
            "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?w=800&q=90"
        ],
        "specs": {
            # Electricals
            "light_source": "LED",
            "power": "8W / 12W",
            "voltage": "220-240V",
            "dimming_method": "Phase-cut / DALI / Casambi",
            "class": "Class II",
            "power_supply_included": True,
            
            # Design
            "location": "Indoor",
            "fixation": "Track",
            "installation": "Surface mounted",
            "shape": "Cylindrical",
            "finishing_colour": "Black / White / Silver",
            "ip_rating": "IP20",
            "ik_rating": "IK02",
            "adjustability": "360° rotation, 90° tilt",
            "weight": "0.35 kg",
            
            # Light Engine
            "cri": 90,
            "cct": "2700K / 3000K / 4000K",
            "led_lm": "255 lm / 650 lm",
            "efficacy": "85 lm/W",
            "beam_angle": "24° / 36°",
            "light_distribution": "Narrow spot / Medium flood",
            "ugr": "<19",
            
            # Physical
            "dimensions": "Ø55 × H120mm",
            "material": "Aluminium die-cast",
            "diffuser": "PMMA lens",
            
            # Certifications
            "certificates": ["CE", "ENEC", "RoHS"],
            "warranty": "5 years",
            "lifespan": "50,000 hours L80B10"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/vision-s-datasheet.pdf",
            "ies_files": ["/downloads/vision-s-24deg.ies", "/downloads/vision-s-36deg.ies"],
            "ldt_files": ["/downloads/vision-s-24deg.ldt"],
            "3d_models": {
                "revit": "/downloads/vision-s.rvt",
                "sketchup": "/downloads/vision-s.skp",
                "3ds_max": "/downloads/vision-s.3ds"
            },
            "dwg_files": "/downloads/vision-s-technical.dwg",
            "installation_manual": "/downloads/vision-s-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 2. LUMIOUTDOOR - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumioutdoor",
        "category_slug": "bollard-light",
        "slug": "montur-s-bollard",
        "name": "MONTUR S Outdoor Bollard",
        "tagline": "Elegant bollard light for pathways and landscapes",
        "description": "MONTUR S combines robust construction with refined aesthetics. IP65-rated for demanding outdoor environments, delivering consistent illumination for pathways, gardens, and architectural landscapes.",
        "main_image": "https://images.unsplash.com/photo-1600607687644-c7171b42498b?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1600607687644-c7171b42498b?w=800&q=90",
            "https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED",
            "power": "6W / 12W",
            "voltage": "220-240V",
            "dimming_method": "DALI / 1-10V",
            "class": "Class I",
            "power_supply_included": True,
            "location": "Outdoor",
            "fixation": "Ground mounted",
            "installation": "Embedded base",
            "shape": "Cylindrical",
            "finishing_colour": "Anthracite / Cor-Ten steel",
            "ip_rating": "IP65",
            "ik_rating": "IK08",
            "adjustability": "Fixed",
            "weight": "4.2 kg",
            "cri": 80,
            "cct": "3000K / 4000K",
            "led_lm": "360 lm / 720 lm",
            "efficacy": "90 lm/W",
            "beam_angle": "120°",
            "light_distribution": "Symmetric wide flood",
            "dimensions": "Ø120 × H900mm",
            "material": "Marine-grade aluminium",
            "diffuser": "Opal polycarbonate",
            "certificates": ["CE", "ENEC", "IP65 tested"],
            "warranty": "5 years",
            "lifespan": "50,000 hours L80B10"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/montur-s-datasheet.pdf",
            "ies_files": ["/downloads/montur-s.ies"],
            "ldt_files": ["/downloads/montur-s.ldt"],
            "3d_models": {"revit": "/downloads/montur-s.rvt"},
            "dwg_files": "/downloads/montur-s-technical.dwg",
            "installation_manual": "/downloads/montur-s-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 3. LUMIPRO - LEDFlex style (Linear profile system)
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumipro",
        "category_slug": "flex-profiles",
        "slug": "pro-profile-1009",
        "name": "PRO PROFILE 1009",
        "tagline": "Flexible aluminium profile for seamless linear lighting",
        "description": "PRO PROFILE 1009 is a premium anodised aluminium profile designed for flexible LED strip integration. Featuring a 16.9mm max flex width, this profile enables curved installations while maintaining continuous illumination.",
        "main_image": "https://images.unsplash.com/photo-1552096924-926d79970d00?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1552096924-926d79970d00?w=800&q=90",
            "https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=800&q=90"
        ],
        "specs": {
            # LEDFlex-specific specs
            "profile_type": "Flexible",
            "dimensions": "19.7 × 20.2mm",
            "max_flex_width": "16.9mm",
            "led_pitch_for_diffusion": "80 LED/m",
            "cutting_interval": "50mm",
            "max_power_length": "6000mm",
            "material": "Anodised grey aluminium",
            "finish_options": ["Grey anodised", "Black powder coat", "White powder coat"],
            "diffuser": "Opal PMMA / Clear PMMA",
            "mounting": "Surface / Recessed",
            "compatible_led_strips": "12mm width max",
            "voltage": "24V DC",
            "beam_angle": "120°",
            "ip_rating": "IP20 (IP65 with end caps)",
            "length_options": ["1000mm", "2000mm", "3000mm", "Custom"],
            "weight_per_meter": "0.28 kg/m",
            "accessories": ["End caps", "Mounting clips", "Corner connectors", "Suspension cables"],
            "certificates": ["CE", "RoHS"],
            "warranty": "5 years"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/pro-profile-1009-datasheet.pdf",
            "technical_drawing": "/downloads/pro-profile-1009-drawing.pdf",
            "3d_models": {"step": "/downloads/pro-profile-1009.step"},
            "dwg_files": "/downloads/pro-profile-1009.dwg",
            "installation_guide": "/downloads/pro-profile-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 4. LUMIRETRO - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumiretro",
        "category_slug": "edison-bulbs",
        "slug": "vintage-edison-e27-st64",
        "name": "Vintage Edison E27 ST64",
        "tagline": "Authentic vintage filament LED bulb",
        "description": "ST64 Edison bulb combines nostalgic aesthetics with modern LED efficiency. Warm amber glow with visible LED filament creates authentic vintage atmosphere.",
        "main_image": "https://images.unsplash.com/photo-1694827892696-98df1d73b707?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1694827892696-98df1d73b707?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED Filament",
            "power": "4W / 6W",
            "voltage": "220-240V",
            "dimming_method": "Dimmable (phase-cut)",
            "base": "E27",
            "shape": "ST64 (Squirrel Cage)",
            "finishing_colour": "Amber glass",
            "cri": 80,
            "cct": "2200K Extra Warm",
            "led_lm": "320 lm",
            "efficacy": "80 lm/W",
            "beam_angle": "360°",
            "dimensions": "Ø64 × H140mm",
            "material": "Hand-blown glass",
            "certificates": ["CE", "ERP"],
            "warranty": "2 years",
            "lifespan": "15,000 hours"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/edison-st64-datasheet.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 5. LUMIFLEX - LEDFlex style (LED Strip)
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumiflex",
        "category_slug": "cob-led-strips",
        "slug": "cob-24v-high-density",
        "name": "COB 24V High Density LED Strip",
        "tagline": "Continuous dot-free illumination with 480 LED/m",
        "description": "High-density COB LED strip featuring 480 LEDs per meter for seamless, continuous illumination. Perfect for cove lighting, under-cabinet, and architectural accent applications.",
        "main_image": "https://images.unsplash.com/photo-1733913106110-3f9832a788a0?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1733913106110-3f9832a788a0?w=800&q=90"
        ],
        "specs": {
            "type": "COB LED Strip",
            "voltage": "24V DC",
            "power_consumption": "14.4W/m",
            "led_density": "480 LED/m",
            "led_pitch": "No visible dots (COB)",
            "cutting_interval": "50mm",
            "max_run_length": "7000mm",
            "beam_angle": "120°",
            "cri": 90,
            "cct": "2700K / 3000K / 4000K / 6500K",
            "led_lm": "1200 lm/m",
            "efficacy": "83 lm/W",
            "ip_rating": "IP20 / IP65 (silicone coating)",
            "width": "8mm",
            "pcb_colour": "White",
            "adhesive": "3M backing",
            "dimming": "PWM / 0-10V / DALI compatible",
            "certificates": ["CE", "RoHS", "LM-80"],
            "warranty": "3 years",
            "lifespan": "50,000 hours L80B10"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/cob-24v-datasheet.pdf",
            "ies_files": ["/downloads/cob-strip.ies"],
            "installation_guide": "/downloads/cob-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 6. LUMITRONIX - LEDFlex style (LED Driver)
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumitronix",
        "category_slug": "led-drivers",
        "slug": "constant-voltage-driver-24v-100w",
        "name": "Constant Voltage Driver 24V 100W",
        "tagline": "Ultra-compact DALI dimmable LED driver",
        "description": "Professional-grade constant voltage driver with DALI interface, suitable for 24V LED strips and modules. Flicker-free dimming from 1-100%.",
        "main_image": "https://images.unsplash.com/photo-1672689956124-18666b4cdae4?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1672689956124-18666b4cdae4?w=800&q=90"
        ],
        "specs": {
            "type": "Constant Voltage LED Driver",
            "output_voltage": "24V DC",
            "output_power": "100W",
            "input_voltage": "220-240V AC 50/60Hz",
            "dimming_protocol": "DALI / Push-dim / 1-10V",
            "dimming_range": "1-100% flicker-free",
            "power_factor": ">0.95",
            "efficiency": "91%",
            "thd": "<10%",
            "protection": "Short circuit / Overload / Over-temperature",
            "class": "Class II",
            "ip_rating": "IP20",
            "dimensions": "185 × 60 × 30mm",
            "weight": "0.32 kg",
            "operating_temp": "-20°C to +50°C",
            "mounting": "Screw terminals",
            "certificates": ["CE", "ENEC", "ERP", "RCM"],
            "warranty": "5 years",
            "mtbf": "100,000 hours"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/cv-driver-24v-datasheet.pdf",
            "wiring_diagram": "/downloads/cv-driver-wiring.pdf",
            "dali_configuration": "/downloads/dali-setup.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 7. LUMIDECO - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumideco",
        "category_slug": "chandeliers",
        "slug": "crystal-cascade-chandelier",
        "name": "Crystal Cascade Chandelier",
        "tagline": "Statement chandelier with precision-cut crystal elements",
        "description": "Elegant multi-tier chandelier featuring hand-cut crystal pendants. Dimmable LED light source creates captivating refractions.",
        "main_image": "https://images.unsplash.com/photo-1769018508631-fe4ebf3fba3a?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1769018508631-fe4ebf3fba3a?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED G9",
            "power": "40W (8 × 5W bulbs)",
            "voltage": "220-240V",
            "dimming_method": "Triac dimmable",
            "finishing_colour": "Chrome / Gold / Matt black",
            "ip_rating": "IP20",
            "cri": 90,
            "cct": "3000K Warm white",
            "led_lm": "3200 lm total",
            "dimensions": "Ø650 × H800mm",
            "material": "Stainless steel frame, K9 crystal",
            "cable_length": "1500mm adjustable",
            "weight": "12 kg",
            "certificates": ["CE", "RoHS"],
            "warranty": "3 years"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/crystal-cascade-datasheet.pdf",
            "assembly_guide": "/downloads/crystal-cascade-assembly.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 8. LUMIARC - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumiarc",
        "category_slug": "facade-lighting",
        "slug": "linear-wall-washer-rgb",
        "name": "LINEAR Wall Washer RGB-W",
        "tagline": "Architectural-grade RGBW wall washer for dynamic facade lighting",
        "description": "High-power linear wall washer with independent RGBW control. DMX/RDM compatible for sophisticated architectural color-changing installations.",
        "main_image": "https://images.unsplash.com/photo-1758653754125-8bb6ab702e9e?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1758653754125-8bb6ab702e9e?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED RGBW",
            "power": "36W per meter",
            "voltage": "24V DC",
            "control": "DMX512 / RDM / Art-Net",
            "dimming_method": "16-bit dimming per channel",
            "location": "Outdoor",
            "fixation": "Wall mounted",
            "installation": "Surface with brackets",
            "shape": "Linear",
            "finishing_colour": "Anodised aluminium",
            "ip_rating": "IP66",
            "ik_rating": "IK08",
            "beam_angle": "15° / 30° / 60°",
            "light_distribution": "Asymmetric wall wash",
            "dimensions": "1000mm × 50mm × 60mm",
            "material": "Marine-grade extruded aluminium",
            "lens": "Tempered glass",
            "certificates": ["CE", "IP66 tested", "RoHS"],
            "warranty": "5 years",
            "lifespan": "50,000 hours L80B10"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/linear-washer-datasheet.pdf",
            "ies_files": ["/downloads/linear-washer-15deg.ies", "/downloads/linear-washer-30deg.ies"],
            "dmx_protocol": "/downloads/dmx-addressing.pdf",
            "installation_manual": "/downloads/linear-washer-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 9. LUMISYS - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumisys",
        "category_slug": "track-systems",
        "slug": "mini-track-system-48v",
        "name": "MINI Track System 48V",
        "tagline": "Low-voltage recessed track system for architectural lighting",
        "description": "Discreet 48V DC track system with magnetic connection. Ultra-low profile integrates seamlessly into ceiling architecture.",
        "main_image": "https://images.unsplash.com/photo-1762928289094-197055a5d5c3?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1762928289094-197055a5d5c3?w=800&q=90"
        ],
        "specs": {
            "voltage": "48V DC",
            "max_load": "200W per track",
            "connection": "Magnetic with safety lock",
            "track_width": "18mm",
            "track_depth": "12mm",
            "installation": "Recessed",
            "finishing_colour": "White / Black / Silver",
            "material": "Extruded aluminium",
            "length_options": ["1000mm", "2000mm", "3000mm"],
            "accessories": ["Corner connectors", "End caps", "Suspension cables", "Power feed"],
            "ip_rating": "IP20",
            "certificates": ["CE", "ENEC"],
            "warranty": "5 years"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/mini-track-datasheet.pdf",
            "installation_guide": "/downloads/mini-track-install.pdf",
            "dwg_files": "/downloads/mini-track.dwg"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 10. LUMIVILLE - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumiville",
        "category_slug": "landscape-lighting",
        "slug": "garden-spike-spotlight",
        "name": "GARDEN Spike Spotlight",
        "tagline": "Adjustable landscape spotlight for feature lighting",
        "description": "Premium spike-mounted spotlight for highlighting trees, sculptures, and architectural features. Full 360° rotation with locking mechanism.",
        "main_image": "https://images.unsplash.com/photo-1757840595760-1672370b35e5?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1757840595760-1672370b35e5?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED",
            "power": "9W / 15W",
            "voltage": "12V DC",
            "dimming_method": "External dimmer",
            "location": "Outdoor",
            "fixation": "Ground spike",
            "installation": "Spike mount",
            "finishing_colour": "Bronze / Anthracite",
            "ip_rating": "IP67",
            "ik_rating": "IK08",
            "adjustability": "360° rotation, 180° tilt",
            "cri": 90,
            "cct": "2700K / 3000K",
            "led_lm": "450 lm / 850 lm",
            "beam_angle": "10° / 25° / 40°",
            "dimensions": "Ø80 × H180mm + 200mm spike",
            "material": "Die-cast aluminium",
            "lens": "Tempered glass",
            "cable": "2m with waterproof connector",
            "certificates": ["CE", "IP67 tested"],
            "warranty": "5 years",
            "lifespan": "50,000 hours"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/garden-spike-datasheet.pdf",
            "ies_files": ["/downloads/garden-spike-10deg.ies"],
            "installation_manual": "/downloads/garden-spike-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 11. LUMIBRICK - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumibrick",
        "category_slug": "brick-lights",
        "slug": "brick-light-recessed-square",
        "name": "BRICK Light Recessed Square",
        "tagline": "Integrated brick light for pathways and walls",
        "description": "Discreet recessed LED light designed for integration into brickwork. Asymmetric optics for wall grazing or path illumination.",
        "main_image": "https://images.unsplash.com/photo-1697604758898-b6b21266de5e?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1697604758898-b6b21266de5e?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED",
            "power": "3W",
            "voltage": "12V DC / 24V DC",
            "dimming_method": "External PWM dimmer",
            "location": "Outdoor",
            "installation": "Recessed in brick/wall",
            "shape": "Square",
            "finishing_colour": "Stainless steel / Anthracite",
            "ip_rating": "IP67",
            "ik_rating": "IK08",
            "cri": 80,
            "cct": "3000K",
            "led_lm": "110 lm",
            "beam_angle": "Asymmetric 120°",
            "light_distribution": "Wall grazing",
            "dimensions": "90 × 90 × 65mm",
            "cutout": "Standard brick size (220mm)",
            "material": "Stainless steel 316",
            "lens": "Frosted tempered glass",
            "certificates": ["CE", "IP67 tested"],
            "warranty": "5 years",
            "lifespan": "50,000 hours"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/brick-light-datasheet.pdf",
            "installation_guide": "/downloads/brick-light-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 12. LUMISOLAR - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lumisolar",
        "category_slug": "solar-bollards",
        "slug": "solar-bollard-premium",
        "name": "SOLAR Bollard Premium",
        "tagline": "Self-sufficient solar bollard with dusk-to-dawn sensor",
        "description": "Premium solar-powered bollard with high-efficiency monocrystalline panel and intelligent power management. Zero wiring required.",
        "main_image": "https://images.unsplash.com/photo-1766839500277-b6c3a43c14e5?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1766839500277-b6c3a43c14e5?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED",
            "power": "8W LED",
            "solar_panel": "20W monocrystalline",
            "battery": "LiFePO4 3.2V 12Ah",
            "charging_time": "6-8 hours full sun",
            "runtime": "12+ hours",
            "sensor": "Dusk-to-dawn + PIR motion (optional)",
            "location": "Outdoor",
            "fixation": "Ground mounted",
            "installation": "Embedded foundation",
            "finishing_colour": "Anthracite / Dark grey",
            "ip_rating": "IP65",
            "ik_rating": "IK08",
            "cri": 70,
            "cct": "4000K Natural white",
            "led_lm": "600 lm",
            "beam_angle": "360°",
            "dimensions": "Ø150 × H1000mm",
            "material": "Die-cast aluminium + polycarbonate",
            "certificates": ["CE", "RoHS", "IP65 tested"],
            "warranty": "3 years",
            "lifespan": "50,000 hours LED / 5 years battery"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/solar-bollard-datasheet.pdf",
            "installation_guide": "/downloads/solar-bollard-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    },
    
    # 13. LB PRO - DeltaLight style
    {
        "product_id": str(uuid.uuid4())[:16],
        "brand_slug": "lbpro",
        "category_slug": "architectural-downlights",
        "slug": "pro-downlight-trimless",
        "name": "PRO Downlight Trimless",
        "tagline": "Fully trimless recessed downlight for seamless ceiling integration",
        "description": "Professional architectural downlight with invisible trim integration. Plaster-in frame creates flush ceiling finish. Ideal for high-end residential and commercial projects.",
        "main_image": "https://images.unsplash.com/photo-1770992161088-7ad66282c9af?w=800&q=90",
        "gallery_images": [
            "https://images.unsplash.com/photo-1770992161088-7ad66282c9af?w=800&q=90"
        ],
        "specs": {
            "light_source": "LED COB",
            "power": "10W / 15W / 20W",
            "voltage": "220-240V",
            "dimming_method": "DALI / Phase-cut / Casambi Bluetooth",
            "class": "Class II",
            "power_supply_included": True,
            "location": "Indoor",
            "fixation": "Ceiling",
            "installation": "Recessed trimless",
            "shape": "Round",
            "finishing_colour": "White plaster-in frame",
            "ip_rating": "IP20 / IP44 (bathroom version)",
            "fire_rating": "F60 / F90",
            "min_recessed_depth": "100mm",
            "adjustability": "Fixed / 20° tilt option",
            "cri": 95,
            "cct": "2700K / 3000K / 4000K / Tunable white",
            "led_lm": "850 lm / 1350 lm / 1800 lm",
            "efficacy": "95 lm/W",
            "beam_angle": "24° / 36° / 60°",
            "ugr": "<16",
            "dimensions": "Ø90mm aperture, Ø120mm cutout",
            "material": "Aluminium housing",
            "reflector": "High-purity aluminium 95%",
            "certificates": ["CE", "ENEC", "RoHS", "F60/F90 fire rated"],
            "warranty": "5 years",
            "lifespan": "50,000 hours L90B10"
        },
        "downloads": {
            "datasheet_pdf": "/downloads/pro-downlight-datasheet.pdf",
            "ies_files": ["/downloads/pro-downlight-24deg.ies", "/downloads/pro-downlight-36deg.ies"],
            "ldt_files": ["/downloads/pro-downlight-24deg.ldt"],
            "3d_models": {"revit": "/downloads/pro-downlight.rvt"},
            "dwg_files": "/downloads/pro-downlight-technical.dwg",
            "installation_manual": "/downloads/pro-downlight-install.pdf"
        },
        "created_at": datetime.now(timezone.utc)
    }
]

# Insert sample products
result = db.products.insert_many(sample_products)
print(f"✅ Inserted {len(result.inserted_ids)} sample products")

# Verify
for brand_slug in ["lumiindoor", "lumioutdoor", "lumipro", "lumiretro", "lumiflex", "lumitronix", "lumideco", "lumiarc", "lumisys", "lumiville", "lumibrick", "lumisolar", "lbpro"]:
    count = db.products.count_documents({"brand_slug": brand_slug})
    if count > 0:
        product = db.products.find_one({"brand_slug": brand_slug}, {"name": 1, "_id": 0})
        print(f"   - {brand_slug.upper()}: {product['name']}")

client.close()
print("\n✅ Sample products creation complete!")
