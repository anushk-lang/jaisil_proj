"""
Systems API Implementation
Provides family-based system data for the configurator
"""

from fastapi import APIRouter, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from typing import List, Optional, Dict, Any
import os
from systems_models import (
    FamilyMetadata,
    FamilyCount,
    FamilyListResponse,
    ComponentOption,
    SystemComponent,
    FamilySystemDetail
)
from models import serialize_doc

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]

# Create router
systems_router = APIRouter(prefix="/systems", tags=["systems"])



# System type → family classification
# All families in lumi-sys are classified into one of: magnetic, modular, profile
SYSTEM_TYPE_MAP = {
    # --- Magnetic (22 families) ---
    'OMNIA': 'magnetic', 'ILUME-DIM': 'magnetic', 'CURVED MAGNETO': 'magnetic',
    'SLIMPSY': 'magnetic', 'TAZYIN': 'magnetic', 'ECOMAX': 'magnetic',
    'MAGNETIC': 'magnetic', 'MAGNETO': 'magnetic', 'MAGNETO COMBO': 'magnetic',
    'BLEED': 'magnetic', 'NARROW': 'magnetic',
    'BASEUS': 'magnetic', 'MARHET-48V': 'magnetic', 'ARRAY': 'magnetic',
    'ARRAY-DIM': 'magnetic', 'WISMAR': 'magnetic', 'LITHGOW': 'magnetic',
    'LARKHALL': 'magnetic', 'SILGO': 'magnetic',
    'SLOTT': 'magnetic', 'IPSWICH': 'magnetic', 'HYBEC': 'magnetic',
    'LOOP': 'magnetic',
    # --- Modular (4 families) ---
    'MODULAR-EVO': 'modular', 'BRAID': 'modular', 'ELEMENT': 'modular', 'BISTRO': 'modular',
    # --- Profile (5 families) ---
    'LUMISYS': 'profile', 'LINEAR LIGHT': 'profile', 'LINEAR TRUNKING': 'profile',
    'HILINK': 'profile', 'TRACK ACCESSORIES': 'profile',
}

def _get_system_type(family_name: str) -> str:
    return SYSTEM_TYPE_MAP.get(family_name, 'magnetic')


@systems_router.get("/families", response_model=FamilyListResponse)
async def get_system_families(
    category: str = "MAGNETIC LIGHT",
    system_type: Optional[str] = None,
    search: Optional[str] = None
):
    """
    Get all system families — supports both legacy category filter and new system_type filter.
    system_type: magnetic | modular | profile (queries lumi-sys collection by classification)
    category: legacy filter by product category field
    """

    if system_type:
        # New: query all families in lumi-sys, then filter by system_type mapping
        target_families = [fam for fam, st in SYSTEM_TYPE_MAP.items() if st == system_type]
        base_query = {
            'collection_slug': 'lumi-sys',
            'family': {'$in': target_families} if target_families else {'$ne': None, '$exists': True},
        }
    else:
        # Legacy: query by category field
        base_query = {
            '$or': [
                {'category': category},
                {'system_name': {'$exists': True, '$ne': None}}
            ],
            'family': {'$ne': None, '$exists': True}
        }
    
    if search:
        base_query['$and'] = [{'$or': [
            {'family': {'$regex': search, '$options': 'i'}},
            {'name': {'$regex': search, '$options': 'i'}}
        ]}]
    
    # Aggregate by family
    pipeline = [
        {'$match': base_query},
        {'$group': {
            '_id': '$family',
            'total_count': {'$sum': 1},
            
            # Count by product type
            'fixtures': {
                '$sum': {
                    '$cond': [
                        {'$eq': ['$product_type', 'luminaire']},
                        1,
                        0
                    ]
                }
            },
            'variants': {
                '$sum': {
                    '$cond': [
                        {'$eq': ['$product_type', 'variant']},
                        1,
                        0
                    ]
                }
            },
            'configurable_parents': {
                '$sum': {
                    '$cond': [
                        {'$eq': ['$product_type', 'configurable_parent']},
                        1,
                        0
                    ]
                }
            },
            
            # Count tracks/connectors/drivers using component_type field (set by migration) with keyword fallback
            'tracks': {
                '$sum': {
                    '$cond': [
                        {'$eq': ['$component_type', 'track']},
                        1,
                        0
                    ]
                }
            },
            'connectors': {
                '$sum': {
                    '$cond': [
                        {
                            '$in': ['$component_type', ['connector', 'end_cap', 'track_connector']]
                        },
                        1,
                        0
                    ]
                }
            },
            'drivers_count': {
                '$sum': {
                    '$cond': [
                        {'$eq': ['$component_type', 'driver']},
                        1,
                        0
                    ]
                }
            },
            'accessories': {
                '$sum': {
                    '$cond': [
                        {
                            '$regexMatch': {
                                'input': {'$ifNull': ['$category', '']},
                                'regex': 'ACCESSOR',
                                'options': 'i'
                            }
                        },
                        1,
                        0
                    ]
                }
            },
            
            # Collect metadata
            'mounting_types': {'$addToSet': '$mounting_types'},
            'applications': {'$addToSet': '$application_slugs'},
            'cct_options': {'$addToSet': '$cct_options'},
            'sample_image': {'$first': '$primary_image'},
            'category': {'$first': '$category'},
            'application_images': {'$first': '$application_images'}
        }},
        {'$sort': {'total_count': -1}}
    ]
    
    families_agg = await db.products.aggregate(pipeline).to_list(100)
    
    # Format response
    families = []
    for fam in families_agg:
        # Flatten nested arrays
        mounting_types = []
        for mt_array in fam.get('mounting_types', []):
            if mt_array:
                mounting_types.extend(mt_array if isinstance(mt_array, list) else [mt_array])
        mounting_types = list(set([mt for mt in mounting_types if mt]))[:5]
        
        applications = []
        for app_array in fam.get('applications', []):
            if app_array:
                applications.extend(app_array if isinstance(app_array, list) else [app_array])
        applications = list(set([app for app in applications if app]))[:5]
        
        cct_options = []
        for cct_array in fam.get('cct_options', []):
            if cct_array:
                cct_options.extend(cct_array if isinstance(cct_array, list) else [cct_array])
        cct_options = list(set([cct for cct in cct_options if cct]))[:5]
        
        families.append(FamilyMetadata(
            family_name=fam['_id'],
            category=fam.get('category', category),
            counts=FamilyCount(
                fixtures=fam.get('fixtures', 0),
                tracks=fam.get('tracks', 0),
                connectors=fam.get('connectors', 0),
                drivers=fam.get('drivers_count', 0),
                accessories=fam.get('accessories', 0),
                variants=fam.get('variants', 0),
                configurable_parents=fam.get('configurable_parents', 0)
            ),
            mounting_types=mounting_types,
            control_protocols=[],
            cct_options=cct_options,
            applications=applications,
            hero_image=fam.get('sample_image'),
            application_images=fam.get('application_images') or [],
            description=None
        ))
    
    return FamilyListResponse(
        families=families,
        total=len(families),
        category_filter=system_type or category
    )


def _deduplicate_by_base_code(options: list, global_variant_counts: dict = None) -> list:
    """Group options by base_code and return one representative per product line."""
    from collections import defaultdict
    groups = defaultdict(list)
    for opt in options:
        groups[opt.base_code].append(opt)
    
    deduplicated = []
    for base_code, group in groups.items():
        # Pick the best representative: prefer descriptive name, has image, has power
        def score(o):
            s = 0
            name = o.name or ''
            if 'SERIES' in name.upper() or 'LUMIBRIGHT' in name.upper():
                s += 10  # descriptive name
            if o.image:
                s += 5
            if o.specs.get('power'):
                s += 3
            if o.specs.get('lumen_output'):
                s += 4  # prefer variants with lumen data
            if o.specs.get('dimension'):
                s += 2
            if o.specs.get('beam_angle'):
                s += 1
            # Penalize SKU-style names (e.g., "LBTMG07.N.940.PAB.24")
            if '.' in name and len(name.split('.')) > 2:
                s -= 8
            return s
        
        best = max(group, key=score)
        # Add variant info to specs
        variant_powers = set()
        variant_beams = set()
        for o in group:
            if o.specs.get('power'):
                variant_powers.add(o.specs['power'])
            if o.specs.get('beam_angle'):
                variant_beams.add(o.specs['beam_angle'])
            # Merge lumen data from variants if best doesn't have it
            if not best.specs.get('lumen_output') and o.specs.get('lumen_output'):
                best.specs['lumen_output'] = o.specs['lumen_output']
            # Merge power from variants if best doesn't have it
            if not best.specs.get('power') and o.specs.get('power'):
                best.specs['power'] = o.specs['power']
            # Merge beam angle from variants if best doesn't have it
            if not best.specs.get('beam_angle') and o.specs.get('beam_angle'):
                best.specs['beam_angle'] = o.specs['beam_angle']
        
        # Use global variant count if available (counts ALL products with this base_code in the family)
        if global_variant_counts and base_code in global_variant_counts:
            best.specs['variant_count'] = global_variant_counts[base_code]
        else:
            best.specs['variant_count'] = len(group)
        best.specs['available_powers'] = sorted(variant_powers)
        best.specs['available_beams'] = sorted(variant_beams)
        deduplicated.append(best)
    
    return deduplicated


@systems_router.get("/families/{family_name}", response_model=FamilySystemDetail)
async def get_family_system_detail(
    family_name: str,
    category: str = "MAGNETIC LIGHT"
):
    """
    Get complete system detail for a specific family
    Returns all component types organized for configurator
    """
    
    # Handle case-insensitive family names and slug conversion (hyphens -> spaces)
    family_name_upper = family_name.replace('-', ' ').upper()
    
    # Fetch ALL products in this family (across all categories - tracks, lights, accessories, drivers)
    family_products = await db.products.find({
        'family': family_name_upper
    }, {'_id': 0}).to_list(1000)
    
    # If not found with space, try with original hyphen
    if not family_products:
        family_products = await db.products.find({
            'family': family_name.upper()
        }, {'_id': 0}).to_list(1000)
    
    if not family_products:
        raise HTTPException(404, f"Family '{family_name}' not found")
    
    # Use the actual family name from database (proper casing)
    actual_family_name = family_products[0].get('family', family_name_upper)
    
    # Organize by component type using the explicit component_type field first, then fallback to heuristics
    fixtures = []
    tracks = []
    connectors = []
    accessories = []
    drivers = []
    
    for product in family_products:
        comp_type = product.get('component_type', '')
        product_type = product.get('product_type', 'simple')
        category_name = (product.get('category') or '').upper()
        sub_cat = (product.get('sub_category') or '').upper()
        name = (product.get('name') or '').upper()
        
        # Get image safely
        product_image = (
            product.get('display_image') or 
            product.get('primary_image') or
            (product.get('images', [None]) or [None])[0]
        )
        
        # Build specs dict
        specs = {
            'cct_options': product.get('cct_options') or [],
            'power': product.get('power'),
            'lumen_output': product.get('lumen_output'),
            'ip_rating': product.get('ip_rating'),
            'dimension': product.get('dimension'),
            'beam_angle': product.get('beam_angle'),
            'body_finish_options': product.get('body_finish_options') or [],
            'mounting_type': product.get('mounting_type'),
            'mounting_types': product.get('mounting_types') or [],
            'sub_category': product.get('sub_category'),
            'component_type': comp_type,
            'material': product.get('material'),
        }
        
        option = ComponentOption(
            product_id=product['product_id'],
            base_code=product.get('base_code', product['product_id'][:8]),
            name=product.get('name', 'Unnamed'),
            product_type=product_type,
            image=product_image,
            specs=specs,
            configurator_options=(product.get('configurator') or {}).get('options', {}),
            is_available=True
        )
        
        # Categorize: check component_type FIRST, then fall back to product_type/heuristics
        if comp_type == 'track':
            tracks.append(option)
        elif comp_type in ('connector', 'end_cap', 'track_connector'):
            connectors.append(option)
        elif comp_type == 'driver':
            drivers.append(option)
        elif comp_type in ('feeder', 'suspension_kit', 'accessory'):
            accessories.append(option)
        elif comp_type in ('linear_light', 'spot_light', 'pendant_light'):
            fixtures.append(option)
        elif product_type == 'luminaire' and 'LIGHT' in category_name:
            fixtures.append(option)
        elif 'LIGHT' in sub_cat and 'ACCESSOR' not in sub_cat:
            fixtures.append(option)
        elif product_type == 'track' or ('TRACK' in sub_cat and 'CONNECTOR' not in sub_cat):
            tracks.append(option)
        elif product_type == 'driver' or 'DRIVER' in category_name or 'DRIVER' in name:
            drivers.append(option)
        elif 'CONNECTOR' in name or 'END CAP' in sub_cat:
            connectors.append(option)
        elif 'ACCESSOR' in category_name:
            accessories.append(option)
        elif product_type == 'luminaire':
            fixtures.append(option)
        else:
            accessories.append(option)
    
    # Calculate global variant counts per base_code from ALL family products
    from collections import Counter
    global_variant_counts = Counter(p.get('base_code', '') for p in family_products if p.get('base_code'))
    
    # Deduplicate all component lists
    fixtures = _deduplicate_by_base_code(fixtures, global_variant_counts)
    tracks = _deduplicate_by_base_code(tracks, global_variant_counts)
    connectors = _deduplicate_by_base_code(connectors, global_variant_counts)
    drivers = _deduplicate_by_base_code(drivers, global_variant_counts)
    accessories = _deduplicate_by_base_code(accessories, global_variant_counts)
    
    # Only fetch external drivers for families with zero native drivers
    # Limit to a reasonable number and mark as external
    if not drivers:
        driver_query = {
            '$or': [
                {'category': {'$regex': 'LED DRIVER', '$options': 'i'}},
                {'name': {'$regex': 'DRIVER', '$options': 'i'}}
            ]
        }
        driver_products = await db.products.find(driver_query, {'_id': 0}).limit(18).to_list(18)
        
        for driver in driver_products:
            driver_image = (
                driver.get('display_image') or 
                driver.get('primary_image') or
                (driver.get('images', [None]) or [None])[0]
            )
            drivers.append(ComponentOption(
                product_id=driver['product_id'],
                base_code=driver.get('base_code', driver['product_id'][:8]),
                name=driver.get('name', 'Unnamed Driver'),
                product_type='driver',
                image=driver_image,
                specs={
                    'power': driver.get('power'),
                    'voltage': driver.get('voltage'),
                    'dimming': driver.get('dimming_protocol')
                },
                compatibility_notes="Compatible driver - verify specifications"
            ))
        # Deduplicate external drivers too and limit to top 6
        drivers = _deduplicate_by_base_code(drivers)
        drivers = drivers[:6]
    
    # Collect application images from family products
    app_images = set()
    for p in family_products:
        for img in (p.get('application_images') or []):
            if img:
                app_images.add(img)
    
    # Build metadata
    metadata = FamilyMetadata(
        family_name=actual_family_name,
        category=category,
        counts=FamilyCount(
            fixtures=len(fixtures),
            tracks=len(tracks),
            connectors=len(connectors),
            drivers=len(drivers),
            accessories=len(accessories),
            variants=sum(1 for p in family_products if p.get('product_type') == 'variant'),
            configurable_parents=sum(1 for p in family_products if p.get('product_type') == 'configurable_parent')
        ),
        mounting_types=list(set([
            mt for p in family_products 
            for mt in (p.get('mounting_types') or []) 
            if mt
        ]))[:10],
        cct_options=list(set([
            cct for p in family_products 
            for cct in (p.get('cct_options') or []) 
            if cct
        ]))[:10],
        applications=list(set([
            app for p in family_products 
            for app in (p.get('application_slugs') or []) 
            if app
        ]))[:10],
        hero_image=family_products[0].get('primary_image') if family_products else None,
        application_images=sorted(list(app_images))
    )
    
    # Build component sections
    components = [
        SystemComponent(
            component_type='fixtures',
            title='Fixtures & Luminaires',
            description='Select your primary lighting fixtures',
            options=fixtures,
            selection_rules={'required': True, 'min': 1}
        ),
        SystemComponent(
            component_type='tracks',
            title='Tracks & Mounting',
            description='Choose track system and mounting method',
            options=tracks,
            selection_rules={'required': True, 'min': 1}
        ),
        SystemComponent(
            component_type='drivers',
            title='Drivers & Power',
            description='Select compatible LED drivers (primarily Lumitronix)',
            options=drivers,
            selection_rules={'required': True, 'depends_on': 'total_wattage'}
        ),
        SystemComponent(
            component_type='connectors',
            title='Connectors & Integration',
            description='Track connectors, joiners, and end caps',
            options=connectors,
            selection_rules={'required': False}
        ),
        SystemComponent(
            component_type='accessories',
            title='Accessories & Add-ons',
            description='Compatible accessories for this family',
            options=accessories,
            selection_rules={'required': False}
        )
    ]
    
    # Build presets for this family
    presets = _get_family_presets(actual_family_name)
    
    return FamilySystemDetail(
        family_name=actual_family_name,
        category=category,
        metadata=metadata,
        components=components,
        presets=presets
    )


def _get_family_presets(family_name: str) -> list:
    """Return pre-built configuration templates for a given family."""
    presets = {
        'ILUME-DIM': [
            {
                'id': 'ilume-office-linear',
                'name': '3m Office Linear',
                'description': 'Clean recessed linear track for modern offices. Balanced mix of spotlights and linear modules.',
                'tags': ['office', 'recessed', '3m'],
                'config': {
                    'mountingType': 'recessed',
                    'layout': 'linear',
                    'dimensions': {'length': 3},
                    'bodyFinish': 'black',
                    'dimmingProtocol': 'dali',
                    'fixtures': [
                        {'sku': 'LBTMG30', 'quantity': 2},
                        {'sku': 'LBTMG07', 'quantity': 2},
                    ],
                },
            },
            {
                'id': 'ilume-retail-lshape',
                'name': 'L-Shape Retail Accent',
                'description': 'Surface-mounted L-shape for retail displays. Spot-heavy layout for product highlighting.',
                'tags': ['retail', 'surface', 'l-shape'],
                'config': {
                    'mountingType': 'surface',
                    'layout': 'l-shape',
                    'dimensions': {'arm1': 4, 'arm2': 3},
                    'bodyFinish': 'black',
                    'dimmingProtocol': 'dali',
                    'fixtures': [
                        {'sku': 'LBTMG07', 'quantity': 4},
                        {'sku': 'LBTMG33', 'quantity': 2},
                    ],
                },
            },
            {
                'id': 'ilume-gallery-5m',
                'name': '5m Gallery Linear',
                'description': 'Long recessed track for galleries and corridors. Even illumination with accent spots.',
                'tags': ['gallery', 'recessed', '5m'],
                'config': {
                    'mountingType': 'recessed',
                    'layout': 'linear',
                    'dimensions': {'length': 5},
                    'bodyFinish': 'white',
                    'dimmingProtocol': 'dali',
                    'fixtures': [
                        {'sku': 'LBTMG30', 'quantity': 3},
                        {'sku': 'LBTMG07', 'quantity': 3},
                    ],
                },
            },
        ],
        'OMNIA': [
            {
                'id': 'omnia-office-linear',
                'name': '3m Office Linear',
                'description': 'Recessed magnetic track for modern workspaces. Clean, minimal illumination.',
                'tags': ['office', 'recessed', '3m'],
                'config': {
                    'mountingType': 'recessed',
                    'layout': 'linear',
                    'dimensions': {'length': 3},
                    'bodyFinish': 'black',
                    'dimmingProtocol': 'dali',
                    'fixtures': [
                        {'sku': 'LBMG330', 'quantity': 3},
                    ],
                },
            },
            {
                'id': 'omnia-retail-lshape',
                'name': 'L-Shape Retail Display',
                'description': 'Surface-mounted L-shape for retail and showroom accent lighting.',
                'tags': ['retail', 'surface', 'l-shape'],
                'config': {
                    'mountingType': 'surface',
                    'layout': 'l-shape',
                    'dimensions': {'arm1': 3, 'arm2': 2},
                    'bodyFinish': 'black',
                    'dimmingProtocol': 'dali',
                    'fixtures': [
                        {'sku': 'LBMG329', 'quantity': 3},
                        {'sku': 'LBMG335', 'quantity': 2},
                    ],
                },
            },
            {
                'id': 'omnia-showroom-rect',
                'name': 'Rectangle Showroom',
                'description': 'Full perimeter recessed track for showrooms. Even coverage with magnetic inset modules.',
                'tags': ['showroom', 'recessed', 'rectangle'],
                'config': {
                    'mountingType': 'recessed',
                    'layout': 'rectangle',
                    'dimensions': {'length': 4, 'width': 3},
                    'bodyFinish': 'black',
                    'dimmingProtocol': 'dali',
                    'fixtures': [
                        {'sku': 'LBMG330', 'quantity': 4},
                        {'sku': 'LBMG324', 'quantity': 4},
                    ],
                },
            },
        ],
        'BRAID': [
            {
                'id': 'braid-pendant-cluster',
                'name': 'Pendant Cluster — Dining',
                'description': 'A cluster of braided cable pendants over a dining area. Mix pendant heights for dynamic visual interest.',
                'tags': ['dining', 'pendant', 'cluster'],
                'config': {
                    'mountingType': 'recessed-canopy',
                    'layout': 'cluster',
                    'bodyFinish': 'black',
                    'fixtures': [
                        {'sku': 'LDMB100', 'quantity': 3},
                        {'sku': 'LDMB111', 'quantity': 2},
                    ],
                },
            },
            {
                'id': 'braid-hospitality-lobby',
                'name': 'Hospitality Lobby Feature',
                'description': 'Surface-mounted canopy with braided cables and mixed pendants for hotel lobbies and reception areas.',
                'tags': ['hospitality', 'lobby', 'feature'],
                'config': {
                    'mountingType': 'surface-canopy',
                    'layout': 'linear',
                    'bodyFinish': 'copper',
                    'fixtures': [
                        {'sku': 'LDMB107', 'quantity': 4},
                        {'sku': 'LDMB125', 'quantity': 2},
                    ],
                },
            },
        ],
        'BISTRO': [
            {
                'id': 'bistro-dining-trio',
                'name': 'Dining Pendant Trio',
                'description': 'Three BISTRO pendants at staggered heights over a dining table. Classic bistro ambiance.',
                'tags': ['dining', 'pendant', 'trio'],
                'config': {
                    'mountingType': 'ceiling',
                    'layout': 'linear',
                    'bodyFinish': 'copper',
                    'fixtures': [
                        {'sku': 'LDA50-80', 'quantity': 2},
                        {'sku': 'LDC2-100', 'quantity': 1},
                    ],
                },
            },
            {
                'id': 'bistro-bar-linear',
                'name': 'Bar Counter Linear',
                'description': 'Linear arrangement of BISTRO spot and linear modules for bar counter illumination.',
                'tags': ['bar', 'counter', 'linear'],
                'config': {
                    'mountingType': 'ceiling',
                    'layout': 'linear',
                    'bodyFinish': 'black',
                    'fixtures': [
                        {'sku': 'LDL46-300', 'quantity': 2},
                        {'sku': 'LDA30-A80', 'quantity': 3},
                    ],
                },
            },
        ],
    }
    return presets.get(family_name.upper(), [])


@systems_router.post("/configure/validate")
async def validate_configuration(items: List[Dict[str, Any]]):
    """
    Validate a system configuration
    Check compatibility, calculate totals, return warnings
    """
    # TODO: Implement validation logic
    # - Check wattage totals vs driver capacity
    # - Verify track compatibility
    # - Check connector requirements
    
    return {
        'valid': True,
        'warnings': [],
        'errors': [],
        'totals': {
            'wattage': 0,
            'length': 0,
            'driver_capacity': 0
        }
    }


@systems_router.get("/drivers/compatible")
async def get_compatible_drivers(
    total_wattage: float,
    dimming_protocol: Optional[str] = None,
    voltage: Optional[str] = None
):
    """
    Get compatible drivers based on system requirements
    Smart matching + manual tagging support
    """
    
    # Query drivers
    query = {
        '$or': [
            {'category': {'$regex': 'LED DRIVER', '$options': 'i'}},
            {'family': 'LUMITRONIX'}
        ]
    }
    
    # Add dimming filter if specified
    if dimming_protocol:
        query['$or'].append({
            'name': {'$regex': dimming_protocol, '$options': 'i'}
        })
    
    drivers = await db.products.find(query, {'_id': 0}).limit(100).to_list(100)
    
    # Filter by wattage capacity (if power field is parseable)
    compatible_drivers = []
    for driver in drivers:
        power_str = driver.get('power', '')
        
        # Try to parse wattage capacity
        # Format examples: "100W", "150W Max", "200W"
        try:
            capacity = float(''.join(filter(str.isdigit, power_str.split('W')[0])))
            
            # Driver should handle at least 120% of system wattage (20% headroom)
            if capacity >= total_wattage * 1.2:
                compatible_drivers.append({
                    **serialize_doc(driver),
                    'capacity': capacity,
                    'headroom_percentage': ((capacity - total_wattage) / total_wattage * 100)
                })
        except:
            # If can't parse, include with manual tagging note
            compatible_drivers.append({
                **serialize_doc(driver),
                'capacity': None,
                'manual_tagging_required': True,
                'note': 'Backend team to verify compatibility'
            })
    
    # Sort by best headroom (20-50% ideal)
    compatible_drivers.sort(
        key=lambda d: abs((d.get('headroom_percentage', 30) - 35)),
        reverse=False
    )
    
    return {
        'drivers': compatible_drivers[:20],
        'total_wattage': total_wattage,
        'recommended_capacity': total_wattage * 1.3,
        'note': 'Drivers shown are auto-matched. Backend team can tag additional compatible drivers.'
    }



# ============= SAVE & SHARE CONFIGURATIONS =============

from datetime import datetime, timezone
import uuid
import string
import random

def generate_share_code(length=8):
    """Generate a short, readable share code"""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=length))


@systems_router.post("/configurations")
async def save_configuration(config: dict):
    """Save a system configuration and return a shareable link"""
    share_code = generate_share_code()
    
    doc = {
        "config_id": str(uuid.uuid4()),
        "share_code": share_code,
        "family": config.get("family"),
        "mounting_type": config.get("mountingType"),
        "layout": config.get("layout"),
        "body_finish": config.get("bodyFinish"),
        "fixtures": config.get("fixtures", []),
        "tracks": config.get("tracks", []),
        "drivers": config.get("drivers", []),
        "connectors": config.get("connectors", []),
        "accessories": config.get("accessories", []),
        "metadata": config.get("metadata", {}),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "views": 0,
    }
    
    await db.saved_configurations.insert_one(doc)
    
    return {
        "config_id": doc["config_id"],
        "share_code": share_code,
    }


@systems_router.get("/configurations/{share_code}")
async def get_configuration(share_code: str):
    """Retrieve a saved configuration by share code"""
    doc = await db.saved_configurations.find_one(
        {"share_code": share_code},
        {"_id": 0}
    )
    if not doc:
        raise HTTPException(404, "Configuration not found")
    
    # Increment view count
    await db.saved_configurations.update_one(
        {"share_code": share_code},
        {"$inc": {"views": 1}}
    )
    
    return doc


@systems_router.post("/ai-suggest")
async def ai_configurator_suggestion(body: Dict[str, Any]):
    """AI-powered suggestion for configurator decisions. Returns structured recommendations."""
    import uuid
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        api_key = os.environ.get("EMERGENT_LLM_KEY")
        if not api_key:
            return {"suggestion": "AI suggestions unavailable. Configure your system manually.", "products": []}
        
        context = body.get("context", "")
        question = body.get("question", "")
        structured = body.get("structured", False)
        family_name = body.get("family", "")
        
        # Dynamically build product list from the actual family
        product_list = ""
        if family_name:
            family_products = await db.products.find(
                {'family': family_name.upper(), '$or': [
                    {'product_type': 'luminaire'},
                    {'component_type': {'$in': ['spot_light', 'linear_light']}},
                ]},
                {'_id': 0, 'base_code': 1, 'name': 1, 'power': 1, 'power_numeric': 1, 'beam_angle': 1, 'component_type': 1}
            ).to_list(200)
            if family_products:
                # Deduplicate by base_code
                seen = set()
                lines = []
                for p in family_products:
                    bc = p.get('base_code', '?')
                    if bc in seen:
                        continue
                    seen.add(bc)
                    power = p.get('power') or (f"{p.get('power_numeric')}W" if p.get('power_numeric') else 'N/A')
                    ct = p.get('component_type', '')
                    name = (p.get('name') or '').replace(f'{family_name.upper()} ', '')
                    prefix = 'SPOT' if ct == 'spot_light' else ('LINEAR' if ct == 'linear_light' else '')
                    lines.append(f"{bc} ({power}) [{prefix}] - {name}")
                product_list = "\n".join(lines)
        
        if not product_list:
            product_list = """SPOTLIGHTS: LBTMG07 (12W Ø45), LBTMG12 (12W Ø65), LBTMG15 (12W Ø65), LBTMG08 (18W Ø65), LBTMG33 (18W Ø65)
LINEAR MODULES: LBTMG30 (24W L600), LBTMG31 (12W L292), LBTMG10 (12W L246), LBTMG14 (18W L387)"""
        
        system_msg = f"""You are a professional lighting design consultant for Lumibright's {family_name or 'ILUME-DIM'} 48V magnetic track lighting system. 
You help architects and lighting designers make optimal product selections.

AVAILABLE PRODUCTS (use exact SKU codes when recommending):
{product_list}

RULES:
- 1 spotlight per 0.8-1.2m track for general illumination; 1 per 0.5m for accent/retail
- Linear modules: max 2 per 1m section for continuous illumination
- Always factor 20-30% driver headroom
- For mixed layouts: 60% spots + 30% linear + 10% accent is a good ratio"""

        if structured:
            system_msg += """

IMPORTANT: Return a JSON object with this EXACT format:
{"text": "Brief explanation", "products": [{"sku": "LBTMG07", "quantity": 3, "reason": "Accent spots for reception wall"}]}
Return ONLY the JSON, no markdown, no code fences."""
        else:
            system_msg += "\nBe concise (2-3 sentences max)."
        
        chat = LlmChat(
            api_key=api_key,
            session_id=f"configurator-{uuid.uuid4().hex[:8]}",
            system_message=system_msg
        ).with_model("openai", "gpt-4o-mini")
        
        msg = UserMessage(text=f"Context: {context}\n\nQuestion: {question}")
        response = await chat.send_message(msg)
        
        if structured:
            import json as json_module
            try:
                clean = response.strip()
                if clean.startswith("```"):
                    clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
                parsed = json_module.loads(clean)
                return {"suggestion": parsed.get("text", response), "products": parsed.get("products", [])}
            except:
                return {"suggestion": response, "products": []}
        
        return {"suggestion": response, "products": []}
    except Exception:
        return {"suggestion": "Configure based on your project requirements. Tip: Allow 20-30% driver headroom.", "products": []}


@systems_router.post("/analyze-ceiling-plan")
async def analyze_ceiling_plan(body: Dict[str, Any]):
    """Analyze an uploaded ceiling plan image using AI vision to detect track layout."""
    import uuid
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
        api_key = os.environ.get("EMERGENT_LLM_KEY")
        if not api_key:
            return {"error": "AI vision unavailable"}
        
        image_base64 = body.get("image_base64", "")
        if not image_base64:
            return {"error": "No image provided"}
        
        system_msg = """You are an expert lighting layout analyzer. When given a ceiling plan or floor plan image, 
you must detect potential track lighting layout and return a JSON response with:
- "layout": one of "linear", "l-shape", "u-shape", "rectangle", "custom"
- "dimensions": estimated dimensions in meters (e.g., {"arm1": 4.5, "arm2": 3.0} for l-shape, {"length": 5, "width": 3} for rectangle)
- "confidence": 0-100 (how confident you are)
- "description": brief description of what you see
- "suggestion": a recommendation for the lighting layout

If you cannot detect a clear layout, default to "linear" with reasonable estimates.
ONLY return valid JSON. No markdown, no explanation outside the JSON."""

        chat = LlmChat(
            api_key=api_key,
            session_id=f"ceiling-{uuid.uuid4().hex[:8]}",
            system_message=system_msg
        ).with_model("openai", "gpt-4o-mini")
        
        image = ImageContent(image_base64=image_base64)
        msg = UserMessage(
            text="Analyze this ceiling/floor plan image. Detect the room shape, estimate dimensions, and suggest the best magnetic track lighting layout. Return ONLY valid JSON.",
            file_contents=[image]
        )
        response = await chat.send_message(msg)
        
        # Parse JSON from response
        import json
        try:
            # Clean response - strip markdown code fences if present
            cleaned = response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                cleaned = cleaned.strip()
            result = json.loads(cleaned)
            return result
        except json.JSONDecodeError:
            return {
                "layout": "linear",
                "dimensions": {"length": 3},
                "confidence": 30,
                "description": "Could not parse layout precisely.",
                "suggestion": response[:200]
            }
    except Exception as e:
        return {
            "layout": "linear",
            "dimensions": {"length": 3},
            "confidence": 0,
            "description": f"Analysis failed: {str(e)[:100]}",
            "suggestion": "Please enter dimensions manually."
        }



# ============= SYSTEM CONFIGURATION PDF EXPORT =============

from io import BytesIO
from fastapi.responses import Response
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors as rl_colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER


@systems_router.post("/export-pdf")
async def export_system_pdf(data: Dict[str, Any]):
    """Generate a professional PDF spec sheet for a configured lighting system."""
    try:
        family = data.get("family", "System")
        mounting = (data.get("mountingType") or "N/A").capitalize()
        layout = (data.get("layout") or "N/A").capitalize()
        finish = (data.get("bodyFinish") or "N/A").capitalize()
        dimming = (data.get("dimmingProtocol") or "DALI").upper()
        metadata = data.get("metadata", {})
        total_wattage = metadata.get("total_wattage", 0)
        total_length = metadata.get("total_length", 0)

        fixtures = data.get("fixtures", [])
        tracks = data.get("tracks", [])
        drivers = data.get("drivers", [])
        connectors = data.get("connectors", [])
        accessories = data.get("accessories", [])

        # Colours
        dark_grey = rl_colors.HexColor('#3A3A3A')
        accent = rl_colors.HexColor('#C4A265')
        light_grey = rl_colors.HexColor('#F8F8F8')
        border_grey = rl_colors.HexColor('#DDDDDD')

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer, pagesize=A4,
            rightMargin=0.4 * inch, leftMargin=0.4 * inch,
            topMargin=0.3 * inch, bottomMargin=0.5 * inch,
        )
        elements = []

        # ── HEADER ──
        elements.append(Paragraph(
            '<font name="Helvetica" size="22" color="#0A0A0A">LUMI</font>'
            '<font name="Helvetica-Bold" size="22" color="#0A0A0A">BRIGHT</font>',
            ParagraphStyle('Logo', alignment=TA_LEFT, spaceAfter=0, leading=22),
        ))
        elements.append(Spacer(1, 0.06 * inch))
        elements.append(Paragraph(
            '<font name="Helvetica" size="8" color="#666666">ARCHITECTURAL LIGHTING SOLUTIONS</font>',
            ParagraphStyle('Tagline', alignment=TA_LEFT, spaceAfter=0),
        ))
        elements.append(Spacer(1, 0.12 * inch))
        sep = Table([['']], colWidths=[7.2 * inch])
        sep.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 0.5, border_grey)]))
        elements.append(sep)
        elements.append(Spacer(1, 0.15 * inch))

        # ── TITLE ──
        elements.append(Paragraph(
            f'<font name="Helvetica-Bold" size="16" color="#1A1A1A">{family}</font>',
            ParagraphStyle('Title', spaceAfter=2),
        ))
        elements.append(Paragraph(
            '<font name="Helvetica" size="9" color="#666666">System Configuration Specification</font>',
            ParagraphStyle('Subtitle', spaceAfter=10),
        ))
        elements.append(Spacer(1, 0.08 * inch))

        # ── CONFIGURATION SUMMARY TABLE ──
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="11">SYSTEM SUMMARY</font>',
            ParagraphStyle('SectionHead', spaceAfter=6, textColor=dark_grey),
        ))

        dims = data.get("dimensions", {})
        if layout.lower() == 'linear':
            dim_str = f'{dims.get("length", 0)}m'
        elif layout.lower() in ('l-shape',):
            dim_str = f'{dims.get("arm1", 0)}m x {dims.get("arm2", 0)}m'
        elif layout.lower() in ('u-shape',):
            dim_str = f'{dims.get("arm1", 0)}m x {dims.get("arm2", 0)}m x {dims.get("arm3", 0)}m'
        elif layout.lower() == 'rectangle':
            dim_str = f'{dims.get("length", 0)}m x {dims.get("width", 0)}m'
        else:
            dim_str = str(dims)

        summary_data = [
            ['Parameter', 'Value'],
            ['System Family', family],
            ['Mounting Type', mounting],
            ['Track Layout', layout],
            ['Dimensions', dim_str],
            ['Body Finish', finish],
            ['Dimming Protocol', dimming],
            ['Total Track Length', f'{total_length:.1f} m'],
            ['Total System Power', f'{total_wattage:.1f} W'],
        ]

        summary_table = Table(summary_data, colWidths=[2.4 * inch, 4.8 * inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [rl_colors.white, light_grey]),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.25 * inch))

        # ── SYSTEM LAYOUT VISUALIZATION ──
        canvas_image_b64 = data.get("canvas_image")
        if canvas_image_b64:
            try:
                import base64
                # Strip data URI prefix if present
                if ',' in canvas_image_b64:
                    canvas_image_b64 = canvas_image_b64.split(',', 1)[1]
                img_bytes = base64.b64decode(canvas_image_b64)
                img_buf = BytesIO(img_bytes)

                elements.append(Paragraph(
                    '<font name="Helvetica-Bold" size="11">SYSTEM LAYOUT</font>',
                    ParagraphStyle('LayoutHead', spaceAfter=6, textColor=dark_grey),
                ))
                # Fit image within page width (7.2 inches) maintaining aspect ratio
                from reportlab.lib.utils import ImageReader
                ir = ImageReader(img_buf)
                iw, ih = ir.getSize()
                max_w = 7.0 * inch
                max_h = 3.2 * inch
                ratio = min(max_w / iw, max_h / ih)
                img_w = iw * ratio
                img_h = ih * ratio

                img_buf.seek(0)
                layout_img = RLImage(img_buf, width=img_w, height=img_h)

                # Wrap in a table for border/background
                img_table = Table([[layout_img]], colWidths=[7.2 * inch])
                img_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BACKGROUND', (0, 0), (-1, -1), rl_colors.HexColor('#141416')),
                    ('BOX', (0, 0), (-1, -1), 0.5, border_grey),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ]))
                elements.append(img_table)
                elements.append(Spacer(1, 0.25 * inch))
            except Exception as img_err:
                import logging
                logging.getLogger(__name__).warning(f"Could not embed canvas image: {img_err}")

        # ── BILL OF MATERIALS ──
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="11">BILL OF MATERIALS</font>',
            ParagraphStyle('SectionHead2', spaceAfter=6, textColor=dark_grey),
        ))

        bom_sections = [
            ('LIGHT MODULES', fixtures),
            ('TRACKS & MOUNTING', tracks),
            ('DRIVERS & POWER', drivers),
            ('CONNECTORS', connectors),
            ('ACCESSORIES', accessories),
        ]

        bom_header = ['SKU', 'Description', 'Specs', 'Qty']
        bom_data = [bom_header]
        total_items = 0

        for section_label, items in bom_sections:
            if not items:
                continue
            # Section header row
            bom_data.append([section_label, '', '', ''])
            for item in items:
                qty = item.get('quantity', 1)
                total_items += qty
                specs_parts = []
                item_specs = item.get('specs', {})
                if item_specs.get('power'):
                    specs_parts.append(str(item_specs['power']))
                if item_specs.get('lumen_output'):
                    specs_parts.append(f'{item_specs["lumen_output"]}lm')
                if item_specs.get('cct_options'):
                    ccts = item_specs['cct_options']
                    if isinstance(ccts, list) and ccts:
                        specs_parts.append(ccts[0])
                specs_str = ' | '.join(specs_parts) if specs_parts else ''
                name = (item.get('name') or item.get('base_code', ''))[:55]
                bom_data.append([
                    item.get('base_code', ''),
                    name,
                    specs_str,
                    f'x{qty}',
                ])

        # Totals row
        bom_data.append([
            'TOTAL',
            f'{total_length:.1f}m track, {len(fixtures)} fixtures, {dimming} control',
            f'{total_wattage:.0f}W',
            f'{total_items} pcs',
        ])

        col_widths = [1.2 * inch, 3.4 * inch, 1.4 * inch, 0.7 * inch]
        bom_table = Table(bom_data, colWidths=col_widths, repeatRows=1)

        # Build style commands
        style_cmds = [
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), dark_grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), rl_colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 7),
            ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, border_grey),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('FONTNAME', (0, 1), (0, -1), 'Courier'),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            # Totals row (last)
            ('BACKGROUND', (0, -1), (-1, -1), dark_grey),
            ('TEXTCOLOR', (0, -1), (-1, -1), rl_colors.white),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ]

        # Style section header rows (accent background)
        row_idx = 1
        for section_label, items in bom_sections:
            if not items:
                continue
            style_cmds.append(('BACKGROUND', (0, row_idx), (-1, row_idx), accent))
            style_cmds.append(('TEXTCOLOR', (0, row_idx), (-1, row_idx), rl_colors.white))
            style_cmds.append(('FONTNAME', (0, row_idx), (-1, row_idx), 'Helvetica-Bold'))
            style_cmds.append(('FONTSIZE', (0, row_idx), (-1, row_idx), 7))
            style_cmds.append(('SPAN', (0, row_idx), (-1, row_idx)))
            row_idx += 1 + len(items)

        bom_table.setStyle(TableStyle(style_cmds))
        elements.append(bom_table)
        elements.append(Spacer(1, 0.25 * inch))

        # ── NOTES ──
        elements.append(Paragraph(
            '<font name="Helvetica-Bold" size="9">NOTES</font>',
            ParagraphStyle('NotesHead', spaceAfter=4, textColor=dark_grey),
        ))
        notes = [
            'All quantities are based on the configured layout. Verify on-site before ordering.',
            'Driver selection includes 20-30% headroom above total system wattage.',
            'End caps, connectors, and feeders are auto-calculated based on layout geometry.',
            'Specifications subject to change. Contact technical team for project-specific guidance.',
        ]
        for note in notes:
            elements.append(Paragraph(
                f'<font name="Helvetica" size="7" color="#666666">- {note}</font>',
                ParagraphStyle('NoteItem', spaceAfter=2, leftIndent=6, leading=9),
            ))
        elements.append(Spacer(1, 0.2 * inch))

        # ── FOOTER ──
        footer_sep = Table([['']], colWidths=[7.2 * inch])
        footer_sep.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 0.5, border_grey)]))
        elements.append(footer_sep)
        elements.append(Spacer(1, 0.05 * inch))

        gen_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        elements.append(Paragraph(
            f'<font name="Helvetica" size="7" color="#999999">'
            f'<font name="Helvetica" size="7">LUMI</font><font name="Helvetica-Bold" size="7">BRIGHT</font>'
            f' | www.lumibright.co.uk | {family} System Specification | Generated: {gen_date}'
            f'<br/>This specification is auto-generated from the Systems Configurator. '
            f'For project-specific requirements, please consult our technical team.</font>',
            ParagraphStyle('Footer', alignment=TA_CENTER, leading=8),
        ))

        doc.build(elements)
        buffer.seek(0)

        safe_family = family.replace(' ', '_').replace('/', '-')
        filename = f'LUMIBRIGHT_{safe_family}_System_Spec_{gen_date}.pdf'

        return Response(
            content=buffer.getvalue(),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate system PDF: {str(e)}")
