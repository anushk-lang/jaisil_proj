"""
Seed data for configurable product families.
Each family defines steps, options, constraints, and code generation templates.
"""

CONFIGURABLE_FAMILIES = [
    {
        "family_id": "linear-track-system",
        "name": "Linear Track System",
        "brand": "LUMISYS",
        "description": "Modular track lighting system with configurable length, mounting, and spotlight modules. Perfect for retail, gallery, and commercial applications.",
        "image": "https://images.unsplash.com/photo-1524484485831-a92ffc0de03f?w=600&q=80",
        "code_prefix": "LB-TRK",
        "steps": [
            {
                "step_id": "track_length",
                "name": "Track Length",
                "description": "Select the track rail length",
                "type": "single",
                "options": [
                    {"id": "1000", "label": "1000mm (1m)", "value": 1000, "color": None},
                    {"id": "1500", "label": "1500mm (1.5m)", "value": 1500, "color": None},
                    {"id": "2000", "label": "2000mm (2m)", "value": 2000, "color": None},
                    {"id": "3000", "label": "3000mm (3m)", "value": 3000, "color": None},
                ]
            },
            {
                "step_id": "mounting",
                "name": "Mounting Type",
                "description": "How the track will be installed",
                "type": "single",
                "options": [
                    {"id": "surface", "label": "Surface Mounted", "value": "surface", "color": None},
                    {"id": "recessed", "label": "Recessed", "value": "recessed", "color": None},
                    {"id": "suspended", "label": "Suspended (Pendant)", "value": "suspended", "color": None},
                ]
            },
            {
                "step_id": "finish",
                "name": "Track Finish",
                "description": "Select the track rail colour",
                "type": "color",
                "options": [
                    {"id": "BK", "label": "Black", "value": "black", "color": "#1a1a1a"},
                    {"id": "WH", "label": "White", "value": "white", "color": "#f5f5f5"},
                    {"id": "SV", "label": "Silver", "value": "silver", "color": "#c0c0c0"},
                    {"id": "GD", "label": "Gold", "value": "gold", "color": "#b8860b"},
                ]
            },
            {
                "step_id": "module",
                "name": "Spotlight Module",
                "description": "Select the spotlight type for the track",
                "type": "single",
                "options": [
                    {"id": "spot-20w", "label": "Spot 20W", "value": "spot-20w", "color": None},
                    {"id": "spot-30w", "label": "Spot 30W", "value": "spot-30w", "color": None},
                    {"id": "spot-50w", "label": "Spot 50W (Pro)", "value": "spot-50w", "color": None},
                    {"id": "linear-20w", "label": "Linear Module 20W", "value": "linear-20w", "color": None},
                ]
            },
            {
                "step_id": "cct",
                "name": "Colour Temperature",
                "description": "Select the light colour temperature",
                "type": "single",
                "options": [
                    {"id": "2700", "label": "2700K (Warm White)", "value": 2700, "color": "#ffcc66"},
                    {"id": "3000", "label": "3000K (Warm)", "value": 3000, "color": "#ffd699"},
                    {"id": "4000", "label": "4000K (Neutral)", "value": 4000, "color": "#fff2cc"},
                    {"id": "5000", "label": "5000K (Cool White)", "value": 5000, "color": "#e6f2ff"},
                ]
            },
            {
                "step_id": "beam",
                "name": "Beam Angle",
                "description": "Select the light beam spread",
                "type": "single",
                "options": [
                    {"id": "15", "label": "15 (Narrow Spot)", "value": 15, "color": None},
                    {"id": "24", "label": "24 (Spot)", "value": 24, "color": None},
                    {"id": "36", "label": "36 (Flood)", "value": 36, "color": None},
                    {"id": "60", "label": "60 (Wide Flood)", "value": 60, "color": None},
                ]
            },
        ],
        "constraints": [
            {
                "if_step": "module",
                "if_option": "linear-20w",
                "then_step": "beam",
                "disabled_options": ["15", "24"],
                "message": "Linear modules only support 36 and 60 beam angles"
            },
            {
                "if_step": "mounting",
                "if_option": "recessed",
                "then_step": "track_length",
                "disabled_options": ["3000"],
                "message": "Recessed mounting max length is 2000mm"
            }
        ],
        "bom_template": [
            {"item": "Track Rail {track_length}mm", "sku": "LB-TRK-RAIL-{track_length}-{finish}", "qty": 1},
            {"item": "Mounting Kit ({mounting})", "sku": "LB-TRK-MNT-{mounting}", "qty": 1},
            {"item": "{module} Module {cct}K", "sku": "LB-TRK-MOD-{module}-{cct}", "qty": 1},
            {"item": "End Caps ({finish})", "sku": "LB-TRK-END-{finish}", "qty": 2},
            {"item": "Power Feed", "sku": "LB-TRK-PWR", "qty": 1},
        ]
    },
    {
        "family_id": "led-profile-system",
        "name": "LED Profile System",
        "brand": "LUMIPRO",
        "description": "Aluminium extrusion profiles for linear LED lighting. Precision-engineered for architectural integration with various mounting options.",
        "image": "https://images.unsplash.com/photo-1558618666-fcd25c85f82e?w=600&q=80",
        "code_prefix": "LB-PRF",
        "steps": [
            {
                "step_id": "profile_type",
                "name": "Profile Type",
                "description": "Select the aluminium profile shape",
                "type": "single",
                "options": [
                    {"id": "slim-surface", "label": "Slim Surface (17x8mm)", "value": "slim-surface", "color": None},
                    {"id": "wide-surface", "label": "Wide Surface (30x10mm)", "value": "wide-surface", "color": None},
                    {"id": "recessed", "label": "Recessed (23x15mm)", "value": "recessed", "color": None},
                    {"id": "corner", "label": "Corner 45 (16x16mm)", "value": "corner", "color": None},
                    {"id": "pendant", "label": "Pendant Round (60mm)", "value": "pendant", "color": None},
                ]
            },
            {
                "step_id": "length",
                "name": "Profile Length",
                "description": "Select the profile length",
                "type": "single",
                "options": [
                    {"id": "500", "label": "500mm", "value": 500, "color": None},
                    {"id": "1000", "label": "1000mm (1m)", "value": 1000, "color": None},
                    {"id": "1500", "label": "1500mm (1.5m)", "value": 1500, "color": None},
                    {"id": "2000", "label": "2000mm (2m)", "value": 2000, "color": None},
                    {"id": "2500", "label": "2500mm (2.5m)", "value": 2500, "color": None},
                ]
            },
            {
                "step_id": "led_strip",
                "name": "LED Strip",
                "description": "Select the LED strip to install in the profile",
                "type": "single",
                "options": [
                    {"id": "cob-10w", "label": "COB Strip 10W/m (600lm/m)", "value": "cob-10w", "color": None},
                    {"id": "cob-14w", "label": "COB Strip 14W/m (1100lm/m)", "value": "cob-14w", "color": None},
                    {"id": "cob-20w", "label": "COB Strip 20W/m (1800lm/m)", "value": "cob-20w", "color": None},
                    {"id": "rgbw", "label": "RGBW Strip 19W/m", "value": "rgbw", "color": None},
                ]
            },
            {
                "step_id": "diffuser",
                "name": "Diffuser",
                "description": "Select the diffuser cover",
                "type": "single",
                "options": [
                    {"id": "opal", "label": "Opal (Frosted)", "value": "opal", "color": None},
                    {"id": "clear", "label": "Clear (Transparent)", "value": "clear", "color": None},
                    {"id": "micro-prism", "label": "Micro Prismatic (UGR<19)", "value": "micro-prism", "color": None},
                ]
            },
            {
                "step_id": "finish",
                "name": "Profile Finish",
                "description": "Select the anodised finish",
                "type": "color",
                "options": [
                    {"id": "SV", "label": "Silver Anodised", "value": "silver", "color": "#c0c0c0"},
                    {"id": "BK", "label": "Black Anodised", "value": "black", "color": "#1a1a1a"},
                    {"id": "WH", "label": "White", "value": "white", "color": "#f5f5f5"},
                ]
            },
            {
                "step_id": "cct",
                "name": "Colour Temperature",
                "description": "Select the LED colour temperature",
                "type": "single",
                "options": [
                    {"id": "2700", "label": "2700K (Warm White)", "value": 2700, "color": "#ffcc66"},
                    {"id": "3000", "label": "3000K (Warm)", "value": 3000, "color": "#ffd699"},
                    {"id": "4000", "label": "4000K (Neutral)", "value": 4000, "color": "#fff2cc"},
                    {"id": "6500", "label": "6500K (Daylight)", "value": 6500, "color": "#cce5ff"},
                ]
            },
        ],
        "constraints": [
            {
                "if_step": "led_strip",
                "if_option": "rgbw",
                "then_step": "cct",
                "disabled_options": ["2700", "3000", "4000", "6500"],
                "message": "RGBW strips have tuneable colour - CCT is set via controller"
            },
            {
                "if_step": "profile_type",
                "if_option": "slim-surface",
                "then_step": "led_strip",
                "disabled_options": ["cob-20w"],
                "message": "Slim profile cannot dissipate 20W/m - choose Wide or Recessed"
            },
            {
                "if_step": "profile_type",
                "if_option": "corner",
                "then_step": "diffuser",
                "disabled_options": ["micro-prism"],
                "message": "Micro prismatic diffuser not available for corner profiles"
            }
        ],
        "bom_template": [
            {"item": "{profile_type} Profile {length}mm", "sku": "LB-PRF-{profile_type}-{length}-{finish}", "qty": 1},
            {"item": "{led_strip} LED Strip {length}mm", "sku": "LB-LED-{led_strip}-{cct}", "qty": 1},
            {"item": "{diffuser} Diffuser {length}mm", "sku": "LB-DIF-{diffuser}-{length}", "qty": 1},
            {"item": "End Caps ({finish})", "sku": "LB-PRF-END-{profile_type}-{finish}", "qty": 2},
            {"item": "Mounting Clips", "sku": "LB-PRF-CLIP-{profile_type}", "qty": 4},
            {"item": "LED Driver (matched)", "sku": "LB-DRV-{led_strip}", "qty": 1},
        ]
    },
    {
        "family_id": "recessed-downlight",
        "name": "Recessed Downlight",
        "brand": "LUMIINDOOR",
        "description": "Precision-engineered recessed downlights for commercial and residential applications. Available in multiple sizes with adjustable and fixed options.",
        "image": "https://images.unsplash.com/photo-1565814329452-e1efa11c5b89?w=600&q=80",
        "code_prefix": "LB-DWN",
        "steps": [
            {
                "step_id": "size",
                "name": "Cutout Size",
                "description": "Select the ceiling cutout diameter",
                "type": "single",
                "options": [
                    {"id": "68", "label": "68mm (Compact)", "value": 68, "color": None},
                    {"id": "90", "label": "90mm (Standard)", "value": 90, "color": None},
                    {"id": "125", "label": "125mm (Medium)", "value": 125, "color": None},
                    {"id": "200", "label": "200mm (Large)", "value": 200, "color": None},
                ]
            },
            {
                "step_id": "wattage",
                "name": "Wattage",
                "description": "Select the power output",
                "type": "single",
                "options": [
                    {"id": "7w", "label": "7W (600lm)", "value": 7, "color": None},
                    {"id": "12w", "label": "12W (1100lm)", "value": 12, "color": None},
                    {"id": "18w", "label": "18W (1600lm)", "value": 18, "color": None},
                    {"id": "25w", "label": "25W (2400lm)", "value": 25, "color": None},
                ]
            },
            {
                "step_id": "cct",
                "name": "Colour Temperature",
                "description": "Select the light colour",
                "type": "single",
                "options": [
                    {"id": "2700", "label": "2700K (Warm White)", "value": 2700, "color": "#ffcc66"},
                    {"id": "3000", "label": "3000K (Warm)", "value": 3000, "color": "#ffd699"},
                    {"id": "4000", "label": "4000K (Neutral)", "value": 4000, "color": "#fff2cc"},
                    {"id": "tw", "label": "Tunable White (2700-6500K)", "value": "tw", "color": None},
                ]
            },
            {
                "step_id": "beam",
                "name": "Beam Angle",
                "description": "Select the light distribution",
                "type": "single",
                "options": [
                    {"id": "24", "label": "24 (Accent)", "value": 24, "color": None},
                    {"id": "36", "label": "36 (General)", "value": 36, "color": None},
                    {"id": "60", "label": "60 (Wide)", "value": 60, "color": None},
                    {"id": "90", "label": "90 (Very Wide)", "value": 90, "color": None},
                ]
            },
            {
                "step_id": "finish",
                "name": "Trim Finish",
                "description": "Select the visible trim colour",
                "type": "color",
                "options": [
                    {"id": "WH", "label": "White", "value": "white", "color": "#f5f5f5"},
                    {"id": "BK", "label": "Black", "value": "black", "color": "#1a1a1a"},
                    {"id": "SV", "label": "Silver", "value": "silver", "color": "#c0c0c0"},
                    {"id": "GD", "label": "Champagne Gold", "value": "gold", "color": "#c8a951"},
                ]
            },
            {
                "step_id": "dimming",
                "name": "Dimming",
                "description": "Select the dimming method",
                "type": "single",
                "options": [
                    {"id": "non-dim", "label": "Non-Dimmable", "value": "non-dim", "color": None},
                    {"id": "triac", "label": "TRIAC (Phase Cut)", "value": "triac", "color": None},
                    {"id": "dali", "label": "DALI-2", "value": "dali", "color": None},
                    {"id": "010v", "label": "0-10V", "value": "0-10v", "color": None},
                ]
            },
        ],
        "constraints": [
            {
                "if_step": "size",
                "if_option": "68",
                "then_step": "wattage",
                "disabled_options": ["18w", "25w"],
                "message": "68mm cutout supports max 12W"
            },
            {
                "if_step": "cct",
                "if_option": "tw",
                "then_step": "dimming",
                "disabled_options": ["non-dim", "triac"],
                "message": "Tunable White requires DALI or 0-10V for colour control"
            }
        ],
        "bom_template": [
            {"item": "Downlight {size}mm {wattage}W {finish}", "sku": "LB-DWN-{size}-{wattage}-{finish}", "qty": 1},
            {"item": "LED Engine {cct} {beam}", "sku": "LB-DWN-ENG-{cct}-{beam}", "qty": 1},
            {"item": "Driver ({dimming})", "sku": "LB-DRV-{dimming}-{wattage}", "qty": 1},
            {"item": "Spring Clips", "sku": "LB-DWN-CLIP-{size}", "qty": 2},
        ]
    },
    {
        "family_id": "architectural-spotlight",
        "name": "Architectural Spotlight",
        "brand": "LUMIARC",
        "description": "High-performance architectural spotlights for facade, landscape, and accent lighting. IP65 rated with precision optics.",
        "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=600&q=80",
        "code_prefix": "LB-ARC",
        "steps": [
            {
                "step_id": "wattage",
                "name": "Wattage",
                "description": "Select the power output",
                "type": "single",
                "options": [
                    {"id": "12w", "label": "12W (1200lm)", "value": 12, "color": None},
                    {"id": "24w", "label": "24W (2400lm)", "value": 24, "color": None},
                    {"id": "36w", "label": "36W (3600lm)", "value": 36, "color": None},
                ]
            },
            {
                "step_id": "beam",
                "name": "Beam Angle",
                "description": "Select optic type",
                "type": "single",
                "options": [
                    {"id": "8", "label": "8 (Narrow Spot)", "value": 8, "color": None},
                    {"id": "15", "label": "15 (Spot)", "value": 15, "color": None},
                    {"id": "25", "label": "25 (Medium)", "value": 25, "color": None},
                    {"id": "40", "label": "40 (Flood)", "value": 40, "color": None},
                    {"id": "elliptical", "label": "10x60 (Elliptical Wall Wash)", "value": "elliptical", "color": None},
                ]
            },
            {
                "step_id": "cct",
                "name": "Colour Temperature",
                "description": "Select the light colour",
                "type": "single",
                "options": [
                    {"id": "2700", "label": "2700K (Warm)", "value": 2700, "color": "#ffcc66"},
                    {"id": "3000", "label": "3000K", "value": 3000, "color": "#ffd699"},
                    {"id": "4000", "label": "4000K (Neutral)", "value": 4000, "color": "#fff2cc"},
                ]
            },
            {
                "step_id": "finish",
                "name": "Body Finish",
                "description": "Select the housing colour",
                "type": "color",
                "options": [
                    {"id": "BK", "label": "Black", "value": "black", "color": "#1a1a1a"},
                    {"id": "AN", "label": "Anthracite", "value": "anthracite", "color": "#383838"},
                    {"id": "SV", "label": "Silver", "value": "silver", "color": "#c0c0c0"},
                ]
            },
            {
                "step_id": "mounting",
                "name": "Mounting",
                "description": "Select how the spotlight is mounted",
                "type": "single",
                "options": [
                    {"id": "spike", "label": "Ground Spike", "value": "spike", "color": None},
                    {"id": "base", "label": "Surface Base", "value": "base", "color": None},
                    {"id": "bracket", "label": "Wall/Ceiling Bracket", "value": "bracket", "color": None},
                ]
            },
        ],
        "constraints": [
            {
                "if_step": "wattage",
                "if_option": "36w",
                "then_step": "beam",
                "disabled_options": ["8"],
                "message": "36W with 8 narrow spot creates excessive glare - use 15 or wider"
            }
        ],
        "bom_template": [
            {"item": "Spotlight Body {wattage}W {finish}", "sku": "LB-ARC-{wattage}-{finish}", "qty": 1},
            {"item": "Optic {beam}", "sku": "LB-ARC-OPT-{beam}", "qty": 1},
            {"item": "LED Module {cct}", "sku": "LB-ARC-LED-{wattage}-{cct}", "qty": 1},
            {"item": "Driver (IP67)", "sku": "LB-DRV-IP67-{wattage}", "qty": 1},
            {"item": "{mounting} Mount", "sku": "LB-ARC-MNT-{mounting}", "qty": 1},
        ]
    }
]
