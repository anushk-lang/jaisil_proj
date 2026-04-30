"""
Intelligent Accessory Recommendation Engine
Uses multiple signals to match accessories to products
"""

def get_compatible_accessories(product, all_accessories):
    """
    Intelligently match accessories to a product using multiple matching strategies
    
    Returns: List of compatible accessory products
    """
    compatible = []
    
    # Extract product details
    product_category = (product.get('category') or '').upper()
    product_series = product.get('series')
    product_base_code = product.get('base_code')
    product_sku = product.get('sku')
    product_mounting = product.get('mounting_type_slug')
    product_name = (product.get('name') or '').upper()
    product_desc = (product.get('description') or '').upper()
    
    # STRATEGY 1: Series Match (Highest Priority)
    # Accessories designed for specific series
    if product_series:
        series_matches = [
            acc for acc in all_accessories
            if acc.get('series') == product_series
        ]
        compatible.extend(series_matches)
    
    # STRATEGY 2: Base Code Match
    # Accessories that explicitly reference the product base code
    if product_base_code:
        for acc in all_accessories:
            acc_name = (acc.get('name') or '').upper()
            acc_desc = (acc.get('description') or '').upper()
            acc_sku = acc.get('sku') or ''
            
            # Check if accessory mentions this product's base code
            if (product_base_code in acc_name or 
                product_base_code in acc_desc or
                product_base_code in acc_sku):
                if acc not in compatible:
                    compatible.append(acc)
    
    # STRATEGY 3: Category-Based Smart Matching
    category_rules = {
        # Track/Spot Lights → Track Accessories, Reflectors, Lenses
        ('SPOT LIGHT', 'TRACK LIGHT', 'MAGNETIC LIGHT'): [
            'TRACK ACCESSORIES', 'REFLECTOR', 'LENS', 'ADAPTER', 'TRACK'
        ],
        
        # Downlights → Trim Rings, Emergency Kits, Drivers
        ('DOWN LIGHT', 'RECESSED', 'CEILING RECESSED'): [
            'TRIM', 'RING', 'EMERGENCY', 'DRIVER', 'HOUSING'
        ],
        
        # LED Strips/Modules → Profiles, Drivers, Connectors
        ('LED STRIP', 'LED MODULE', 'MODULAR', 'LINEAR'): [
            'PROFILE', 'ALUMINIUM PROFILE', 'DRIVER', 'CONNECTOR', 'END CAP', 'DIFFUSER'
        ],
        
        # Suspended/Pendant → Suspension Kits, Cables
        ('SUSPENDED', 'PENDANT'): [
            'SUSPENSION', 'CABLE', 'WIRE', 'CANOPY'
        ],
        
        # Wall Lights → Mounting Hardware
        ('WALL LIGHT', 'WALL WASHER'): [
            'MOUNTING', 'BRACKET', 'PLATE'
        ]
    }
    
    # Apply category rules
    for categories, accessory_keywords in category_rules.items():
        if any(cat in product_category for cat in categories):
            for acc in all_accessories:
                if acc in compatible:
                    continue  # Already added
                
                acc_name = (acc.get('name') or '').upper()
                acc_category = (acc.get('category') or '').upper()
                
                # Check if accessory matches any keyword
                if any(keyword in acc_name or keyword in acc_category 
                       for keyword in accessory_keywords):
                    compatible.append(acc)
    
    # STRATEGY 4: Universal Accessories (for certain product types)
    # These are accessories that work with multiple products
    universal_keywords = ['UNIVERSAL', 'COMPATIBLE', 'GENERAL PURPOSE']
    
    # Only add universal accessories if we haven't found specific matches
    if len(compatible) < 3:
        for acc in all_accessories:
            if acc in compatible:
                continue
            
            acc_name = (acc.get('name') or '').upper()
            acc_desc = (acc.get('description') or '').upper()
            
            if any(keyword in acc_name or keyword in acc_desc 
                   for keyword in universal_keywords):
                compatible.append(acc)
                if len(compatible) >= 6:
                    break
    
    # STRATEGY 5: Driver Matching (for products without built-in drivers)
    # Look for "external driver" or "driver required" in product description
    if any(keyword in product_desc for keyword in ['EXTERNAL DRIVER', 'DRIVER REQUIRED', 'REQUIRES DRIVER']):
        driver_accessories = [
            acc for acc in all_accessories
            if 'DRIVER' in (acc.get('category') or '').upper() or
               'DRIVER' in (acc.get('name') or '').upper()
        ]
        for driver in driver_accessories[:3]:  # Add up to 3 drivers
            if driver not in compatible:
                compatible.append(driver)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_compatible = []
    for acc in compatible:
        acc_id = acc.get('_id')
        if acc_id not in seen:
            seen.add(acc_id)
            unique_compatible.append(acc)
    
    return unique_compatible[:6]  # Return max 6 accessories


def should_show_accessories(product):
    """
    Determine if a product should show accessories section
    
    Returns: Boolean
    """
    product_category = (product.get('category') or '').upper()
    product_mounting = product.get('mounting_type_slug')
    
    # Categories that typically DON'T need accessories
    no_accessory_categories = [
        'BOLLARD LIGHT',  # Complete fixtures
        'GARDEN LIGHT',  # Complete fixtures
        'INGROUND LIGHT',  # Complete fixtures
        'UNDERWATER LIGHT',  # Complete fixtures
        'FLOOD LIGHT',  # Usually complete
        'PROJECTOR LIGHT',  # Usually complete
        'INDUSTRIAL LIGHT',  # Usually complete
    ]
    
    # Check if product is in "no accessories" category
    if any(cat in product_category for cat in no_accessory_categories):
        # Unless it's modular or requires assembly
        if 'MODULAR' not in product_category and 'ASSEMBLY' not in product_category:
            return False
    
    # Products that ALWAYS show accessories
    always_show_categories = [
        'SPOT LIGHT',
        'TRACK LIGHT',
        'MAGNETIC LIGHT',
        'LED STRIP',
        'LED MODULE',
        'MODULAR',
        'LINEAR',
        'DOWN LIGHT',
        'RECESSED'
    ]
    
    if any(cat in product_category for cat in always_show_categories):
        return True
    
    # By default, show accessories for most indoor products
    if product_mounting in ['track-spot', 'recessed-downlight', 'magnetic-track', 'linear-system']:
        return True
    
    return False
