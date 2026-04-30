"""
Converter Script: Transform flat products into parent+SKU structure
Converts 45,819 flat products into proper parent products with configurator and SKU arrays
"""
import os
import uuid
from pymongo import MongoClient
from datetime import datetime, timezone
from collections import defaultdict
import re

def extract_base_code(sku):
    """
    Extract base code from SKU
    Examples:
      LD160405S.13.216 -> LD160405S
      LB5400.C.865.WWH.110.DR -> LB5400
      LBMG333.W.830.WBK.24 -> LBMG333
    """
    # Split by dot and take first part
    return sku.split('.')[0] if '.' in sku else sku

def group_products_by_base(flat_products):
    """Group flat products by their base code"""
    groups = defaultdict(list)
    
    for product in flat_products:
        sku = product.get('sku') or product.get('base_code')
        if not sku:
            continue
            
        # Extract base code
        base = extract_base_code(sku)
        groups[base].append(product)
    
    return groups

def extract_configurator_options(products):
    """
    Extract configurator options from a group of products
    Returns: dict with options and their unique values
    """
    options = defaultdict(set)
    
    for product in products:
        # Color Temperature
        if product.get('color_temp'):
            options['color_temperature'].add(product['color_temp'])
        
        # CRI
        if product.get('cri'):
            options['cri'].add(str(product['cri']))
        
        # Beam Angle
        if product.get('beam_angle'):
            options['beam_angle'].add(str(product['beam_angle']))
        
        # Body Finish
        if product.get('body_finish'):
            options['body_finish'].add(product['body_finish'])
        
        # Dimension
        if product.get('dimension'):
            options['dimension'].add(product['dimension'])
        
        # Power/Wattage
        if product.get('power'):
            options['wattage'].add(product['power'])
    
    # Convert sets to sorted lists
    return {k: sorted(list(v)) for k, v in options.items() if v}

def create_sku_entry(product):
    """Create a SKU entry from a flat product"""
    sku_code = product.get('sku') or product.get('base_code') or f"UNKNOWN-{product.get('_id')}"
    
    return {
        "sku_code": sku_code,
        "color_temperature": product.get('color_temp'),
        "beam_angle": product.get('beam_angle'),
        "body_finish": product.get('body_finish'),
        "cri": product.get('cri'),
        "ip_rating": product.get('ip_rating'),
        "dimension": product.get('dimension'),
        "wattage": product.get('power'),
        "lumen_output": product.get('lumen_output'),
        "price": None
    }

def create_parent_product(base_code, products):
    """
    Create a parent product from a group of flat products
    """
    # Use the first product as the template
    template = products[0]
    
    # Extract base specifications (common across all variants)
    base_specs = {
        "category": template.get('category'),
        "series": template.get('series') or template.get('family'),
        "ip_rating": template.get('ip_rating'),
        "material": template.get('material'),
        "warranty": template.get('warranty')
    }
    
    # Remove None values
    base_specs = {k: v for k, v in base_specs.items() if v}
    
    # Extract configurator options
    options = extract_configurator_options(products)
    
    # Create configurator structure
    configurator = None
    if options:
        configurator = {
            "options": options,
            "option_labels": {
                "color_temperature": "Color Temperature",
                "cri": "CRI",
                "beam_angle": "Beam Angle",
                "body_finish": "Body Finish",
                "dimension": "Dimensions",
                "wattage": "Wattage"
            }
        }
    
    # Create SKU array
    skus = [create_sku_entry(p) for p in products]
    
    # Determine product name - use the shortest/cleanest name
    names = [p.get('name', '') for p in products if p.get('name')]
    # Pick the first name or the shortest
    product_name = min(names, key=len) if names else base_code
    
    # If name contains variant-specific details, try to generalize it
    # Remove specific wattage, CCT, finish from name
    product_name = re.sub(r'\b\d+W\b', '', product_name)  # Remove wattage
    product_name = re.sub(r'\b\d{4}K\b', '', product_name)  # Remove CCT
    product_name = re.sub(r'\b(WHITE|BLACK|GREY|GOLD|SILVER)\b', '', product_name, flags=re.IGNORECASE)
    product_name = ' '.join(product_name.split())  # Clean up whitespace
    
    # Extract CCT options for parent
    cct_options = list(set([p.get('color_temp') for p in products if p.get('color_temp')]))
    
    # Collect all unique images
    all_images = []
    primary_image = template.get('image_url') or template.get('primary_image')
    
    for p in products:
        if p.get('images'):
            all_images.extend(p['images'])
        elif p.get('image_url'):
            all_images.append(p['image_url'])
    
    # Deduplicate images
    unique_images = list(dict.fromkeys(all_images))
    
    # Create parent product document
    parent = {
        "product_id": str(uuid.uuid4()),
        "base_code": base_code,
        "name": product_name,
        "family": template.get('family') or template.get('series'),
        "category": template.get('category'),
        "category_slug": template.get('category_slug'),
        "collection_slug": template.get('collection_slug'),
        "primary_image": primary_image,
        "images": unique_images[:5] if unique_images else [],  # Limit to 5 images
        "description": template.get('description'),
        "skus": skus,
        "sku_count": len(skus),
        "configurator": configurator,
        "base_specifications": base_specs,
        "mounting_types": [template.get('mounting_type')] if template.get('mounting_type') else [],
        "mounting_type_slug": template.get('mounting_type_slug'),
        "application_slugs": template.get('application_slugs', []),
        "application": template.get('application'),
        "colors": list(options.get('body_finish', [])) if options else [],
        "cct_options": cct_options,
        "product_type": "parent",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "conversion_date": datetime.now(timezone.utc).isoformat(),
        "converted_from_flat": True,
        "source_product_ids": [p.get('product_id') for p in products if p.get('product_id')]
    }
    
    return parent

def convert_flat_products(db, batch_size=100, test_mode=False):
    """
    Main conversion function
    """
    print("=" * 70)
    print("FLAT PRODUCT TO PARENT CONVERTER")
    print("=" * 70)
    
    # Get all flat products
    query = {
        "configurator": {"$exists": False},
        "skus": {"$exists": False}
    }
    
    if test_mode:
        print("\n⚠️  TEST MODE: Processing only 500 products")
        flat_products = list(db.products.find(query).limit(500))
    else:
        total = db.products.count_documents(query)
        print(f"\nFound {total} flat products to convert")
        flat_products = list(db.products.find(query))
    
    print(f"Processing {len(flat_products)} products...")
    
    # Group by base code
    print("\n📦 Grouping products by base code...")
    groups = group_products_by_base(flat_products)
    print(f"Created {len(groups)} product groups")
    
    # Show sample groups
    print("\nSample groups:")
    for i, (base, products) in enumerate(list(groups.items())[:5], 1):
        print(f"  {i}. {base}: {len(products)} variants")
    
    # Convert each group to a parent product
    print("\n🔄 Converting groups to parent products...")
    parents_created = 0
    parents_updated = 0
    errors = 0
    
    for base_code, products in groups.items():
        try:
            # Check if parent already exists
            existing_parent = db.products.find_one({
                "base_code": base_code,
                "configurator": {"$exists": True}
            })
            
            if existing_parent:
                # Parent exists - merge the flat products into it
                # Add new SKUs to existing parent
                existing_skus = existing_parent.get('skus', [])
                new_skus = [create_sku_entry(p) for p in products]
                
                # Merge SKUs (avoid duplicates)
                # Handle both 'sku_code' and 'sku' fields for backward compatibility
                existing_sku_codes = {
                    s.get('sku_code') or s.get('sku') for s in existing_skus 
                    if s.get('sku_code') or s.get('sku')
                }
                for new_sku in new_skus:
                    if new_sku['sku_code'] not in existing_sku_codes:
                        existing_skus.append(new_sku)
                
                # Update parent
                db.products.update_one(
                    {"product_id": existing_parent['product_id']},
                    {
                        "$set": {
                            "skus": existing_skus,
                            "sku_count": len(existing_skus),
                            "updated_at": datetime.now(timezone.utc),
                            "merged_flat_products": True
                        }
                    }
                )
                parents_updated += 1
            else:
                # Create new parent
                parent = create_parent_product(base_code, products)
                db.products.insert_one(parent)
                parents_created += 1
            
            # Mark the flat products as converted (add flag, don't delete yet)
            flat_ids = [p['_id'] for p in products]
            db.products.update_many(
                {"_id": {"$in": flat_ids}},
                {
                    "$set": {
                        "converted_to_parent": True,
                        "parent_base_code": base_code,
                        "conversion_date": datetime.now(timezone.utc).isoformat()
                    }
                }
            )
            
            if (parents_created + parents_updated) % 100 == 0:
                print(f"  Progress: {parents_created} created, {parents_updated} updated...")
                
        except Exception as e:
            errors += 1
            print(f"  ✗ Error converting {base_code}: {type(e).__name__}: {str(e)}")
            if errors > 10:
                print("  ⚠️  Too many errors, stopping...")
                break
    
    print("\n" + "=" * 70)
    print("CONVERSION COMPLETE")
    print("=" * 70)
    print(f"✓ New parent products created: {parents_created}")
    print(f"✓ Existing parents updated: {parents_updated}")
    print(f"✗ Errors: {errors}")
    
    # Verification
    print("\n📊 VERIFICATION")
    new_parent_count = db.products.count_documents({
        "converted_from_flat": True
    })
    marked_flat_count = db.products.count_documents({
        "converted_to_parent": True
    })
    
    print(f"  New parents with conversion flag: {new_parent_count}")
    print(f"  Flat products marked as converted: {marked_flat_count}")
    
    return {
        "created": parents_created,
        "updated": parents_updated,
        "errors": errors
    }

def main():
    mongo_url = os.environ.get('MONGO_URL')
    client = MongoClient(mongo_url)
    db = client['lumibright_cms']
    
    # Ask for confirmation
    print("\n⚠️  This script will convert flat products into parent+SKU structure.")
    print("Flat products will be marked but NOT deleted (for safety).")
    print("\nOptions:")
    print("  1. Test mode (500 products)")
    print("  2. Full conversion (all flat products)")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        convert_flat_products(db, test_mode=True)
    elif choice == "2":
        confirm = input("Are you sure? Type 'YES' to proceed: ").strip()
        if confirm == "YES":
            convert_flat_products(db, test_mode=False)
        else:
            print("Cancelled.")
    else:
        print("Invalid choice.")
    
    client.close()

if __name__ == "__main__":
    main()
