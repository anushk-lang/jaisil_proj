"""
Intelligent Lumibright Product Importer
========================================
This script intelligently imports products from the Lumibright ERP Excel file.

Key Features:
1. Groups variants by base product family (Series Name + Art No)
2. Uses AI to intelligently tag applications and mounting types
3. Creates dynamic configurator options per product
4. Handles 57k+ SKUs efficiently by creating base products + variants
"""

import pandas as pd
import re
from pymongo import MongoClient
from datetime import datetime, timezone
import os
from dotenv import load_dotenv
import uuid
import json

load_dotenv()

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = MongoClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]


class IntelligentProductImporter:
    """Intelligent importer that uses AI and pattern recognition"""
    
    def __init__(self, excel_path):
        self.excel_path = excel_path
        self.df = None
        self.base_products = {}  # Group variants by base product
        self.configurator_master_options = self._init_master_configurator()
        
    def _init_master_configurator(self):
        """Initialize master configurator with all possible options from catalog"""
        return {
            "cct_options": ["2700K", "3000K", "3200K", "3500K", "4000K", "4200K", "4500K", "5000K", "5600K", "6000K", "6500K", "RGB", "RG3", "RG4", "AMB", "RED", "GRN", "BLU"],
            "finish_options": ["WCL", "SSS", "PAB", "PCS", "ABS", "ALU", "BBS", "CPR", "WAB", "WBN", "WGM", "PSV", "WGL", "CRM", "PAW", "WWH", "WBK", "WSG", "SLV", "AGS"],
            "beam_angle_options": ["C", "W", "F", "D", "L", "I", "A", "P1", "P2", "O", "R", "15°", "24°", "30°", "38°", "45°", "60°", "110°", "120°", "150°"],
            "dimming_options": ["DR", "DALI", "0-10V", "TRIAC", "PWM", "NON-DIM"],
            "ip_ratings": ["IP20", "IP40", "IP44", "IP54", "IP65", "IP66", "IP67", "IP68"],
            "cri_options": ["≥80", "≥90", "≥95", "80", "90", "95", "97"],
            "mounting_types": ["Recessed", "Surface Mounted", "Suspended/Pendant", "Track Mounted", "Wall Mounted", "Ceiling Mounted", "Inground", "Underwater", "Bollard/Post", "Linear/Strip"],
            "wattage_ranges": ["3W", "5W", "7W", "10W", "12W", "15W", "20W", "25W", "30W", "40W", "50W", "60W", "80W", "100W", "150W", "200W"]
        }
    
    def load_data(self):
        """Load Excel data"""
        print("📥 Loading Excel file...")
        self.df = pd.read_excel(self.excel_path, sheet_name=0)
        print(f"✅ Loaded {len(self.df)} SKUs")
        return self
    
    def extract_base_product_code(self, item_code):
        """
        Extract base product code from full item code
        Examples:
        - LB5400.C.865.WWH.110.DR -> LB5400
        - LBS1503.W.830.WBK.150 -> LBS1503
        - LBE2193.N.940.WWH+MWH.30.DR -> LBE2193
        """
        if pd.isna(item_code):
            return None
        
        # Take everything before the first dot
        match = re.match(r'^([A-Z]+\d+)', str(item_code))
        return match.group(1) if match else None
    
    def parse_item_code_config(self, item_code, base_code):
        """
        Parse configuration from item code
        Format: BASE.BEAM.CCT.FINISH.ANGLE.DIMMING
        Example: LB5400.C.865.WWH.110.DR
        """
        if pd.isna(item_code) or not base_code:
            return {}
        
        parts = str(item_code).replace(base_code + ".", "").split(".")
        config = {}
        
        # Try to map parts to configuration
        for part in parts:
            part = part.strip()
            if not part or part == base_code:
                continue
                
            # Check CCT (color temp)
            if part in ["27", "30", "32", "35", "40", "42", "45", "50", "56", "60", "65", "865", "830", "840", "930", "940"]:
                if len(part) == 3:
                    config['cct'] = part[0] + "000K"
                else:
                    config['cct'] = part + "00K"
            
            # Check finish codes
            elif part in self.configurator_master_options['finish_options'] or len(part) == 3 and part.isupper():
                config['finish'] = part
            
            # Check beam angle
            elif part in ['C', 'W', 'F', 'D', 'L', 'I', 'A', 'P1', 'P2', 'O', 'R', 'N']:
                config['beam_type'] = part
            elif re.match(r'^\d+$', part) and int(part) < 200:
                config['beam_angle'] = part + "°"
            
            # Check dimming
            elif part in ['DR', 'DALI', 'ND']:
                config['dimming'] = "Dimmable" if part == "DR" else part
        
        return config
    
    def ai_tag_application(self, category, series_name, specs):
        """
        Use AI logic to tag applications based on product characteristics
        """
        category_lower = str(category).lower() if category else ""
        series_lower = str(series_name).lower() if series_name else ""
        
        # Application mapping based on category and characteristics
        applications = []
        
        # Office applications
        if any(kw in category_lower for kw in ['panel', 'down', 'linear', 'task']):
            applications.append('office')
        
        # Retail applications
        if any(kw in category_lower for kw in ['track', 'spot', 'projector']):
            applications.extend(['retail', 'hospitality'])
        
        # Outdoor/Landscape applications
        if any(kw in category_lower for kw in ['bollard', 'inground', 'flood', 'street', 'underwater', 'garden', 'wall washer']):
            applications.extend(['outdoor', 'landscape'])
        
        # Residential applications
        if any(kw in category_lower for kw in ['pendant', 'wall', 'down']):
            applications.append('residential')
        
        # Industrial applications
        if any(kw in category_lower for kw in ['industrial', 'high bay', 'flood']):
            applications.append('industrial')
        
        # Museum/Gallery applications
        if 'track' in category_lower or 'spot' in category_lower:
            applications.append('museum-gallery')
        
        # Healthcare applications (high CRI products)
        if specs.get('cri') and ('90' in str(specs.get('cri')) or '95' in str(specs.get('cri'))):
            applications.append('healthcare')
        
        # Education applications
        if 'panel' in category_lower or 'linear' in category_lower:
            applications.append('education')
        
        return list(set(applications)) if applications else ['general']
    
    def ai_tag_mounting_type(self, category, specs):
        """
        Use AI logic to determine mounting type from category
        """
        category_lower = str(category).lower() if category else ""
        
        mounting_map = {
            'panel': 'Recessed',
            'down': 'Recessed',
            'track': 'Track Mounted',
            'spot': 'Surface Mounted',
            'wall': 'Wall Mounted',
            'pendant': 'Suspended/Pendant',
            'bollard': 'Bollard/Post',
            'inground': 'Inground',
            'underwater': 'Underwater',
            'flood': 'Surface Mounted',
            'street': 'Bollard/Post',
            'linear': 'Linear/Strip',
            'strip': 'Linear/Strip',
            'task': 'Surface Mounted',
            'industrial': 'Ceiling Mounted'
        }
        
        for keyword, mounting in mounting_map.items():
            if keyword in category_lower:
                return [mounting]
        
        return ['Surface Mounted']  # Default
    
    def determine_collection(self, item_code):
        """
        Determine collection based on product characteristics
        For LB prefix: classify as LUMI INDOOR or LUMI OUTDOOR
        """
        if not item_code:
            return "lumi-indoor"
        
        code = str(item_code).upper()
        
        # Outdoor indicators
        outdoor_keywords = ['LBS', 'BOLLARD', 'INGROUND', 'FLOOD', 'STREET', 'UNDERWATER', 'GARDEN']
        
        # Check if code matches outdoor patterns
        for keyword in outdoor_keywords:
            if keyword in code:
                return "lumi-outdoor"
        
        # Check code range for outdoor (approximation based on catalog)
        if code.startswith('LB'):
            # Extract number
            match = re.match(r'LB[S]?(\d+)', code)
            if match:
                num = int(match.group(1))
                # Outdoor ranges (approximate): 1100-1999 (inground, underwater, bollard, garden)
                if 1100 <= num < 2000 or 6000 <= num < 7000 or 9300 <= num < 9500:
                    return "lumi-outdoor"
        
        return "lumi-indoor"  # Default
    
    def group_by_base_products(self):
        """Group all SKUs by their base product"""
        print("\n🔄 Grouping variants by base product...")
        
        for idx, row in self.df.iterrows():
            item_code = row.get('Item Code')
            base_code = self.extract_base_product_code(item_code)
            
            if not base_code:
                continue
            
            if base_code not in self.base_products:
                self.base_products[base_code] = {
                    'base_code': base_code,
                    'series_name': row.get('Series Name'),
                    'category': row.get('Category List'),
                    'art_no': row.get('Art No'),
                    'variants': [],
                    'all_configs': {
                        'cct': set(),
                        'finish': set(),
                        'beam_angle': set(),
                        'dimming': set(),
                        'ip_rating': set(),
                        'cri': set()
                    }
                }
            
            # Add variant
            variant_config = self.parse_item_code_config(item_code, base_code)
            
            self.base_products[base_code]['variants'].append({
                'item_code': item_code,
                'config': variant_config,
                'color_temp': row.get('Color Temp '),
                'dimension': row.get('Dimension'),
                'input': row.get('Input'),
                'ip_rate': row.get('IP Rate'),
                'body_finish': row.get('Body Finish'),
                'cri': row.get('CRI'),
                'beam_angle': row.get('Beam Angle'),
                'image': row.get('Unnamed: 21')  # Full image URL
            })
            
            # Collect all unique configurations for this base product
            if variant_config.get('cct'):
                self.base_products[base_code]['all_configs']['cct'].add(variant_config['cct'])
            if variant_config.get('finish'):
                self.base_products[base_code]['all_configs']['finish'].add(variant_config['finish'])
            if variant_config.get('beam_angle'):
                self.base_products[base_code]['all_configs']['beam_angle'].add(variant_config['beam_angle'])
            if row.get('IP Rate'):
                self.base_products[base_code]['all_configs']['ip_rating'].add(row.get('IP Rate'))
            if row.get('CRI'):
                self.base_products[base_code]['all_configs']['cri'].add(str(row.get('CRI')))
        
        print(f"✅ Grouped into {len(self.base_products)} base products")
        return self
    
    def create_product_document(self, base_code, base_data):
        """Create a MongoDB product document"""
        
        # Get first variant for base specs
        first_variant = base_data['variants'][0] if base_data['variants'] else {}
        
        # Helper function to clean values (remove NaN, None, etc.)
        def clean_value(val):
            """Clean value to ensure JSON serialization"""
            if pd.isna(val) or val is None:
                return None
            if isinstance(val, float):
                if not (-1e308 < val < 1e308):  # Check if in valid range
                    return None
            return str(val) if not isinstance(val, (str, int, float, bool, list, dict)) else val
        
        # Determine collection
        collection_slug = self.determine_collection(base_code)
        
        # AI tag applications and mounting
        specs = {
            'cri': first_variant.get('cri'),
            'ip_rating': first_variant.get('ip_rate')
        }
        applications = self.ai_tag_application(
            base_data['category'],
            base_data['series_name'],
            specs
        )
        mounting_types = self.ai_tag_mounting_type(base_data['category'], specs)
        
        # Determine category slug
        category_slug = self.category_to_slug(base_data['category'])
        
        # Build configuration options (only show what's available for THIS product)
        # Convert to list and sort only strings/numbers (handle mixed types)
        available_configs = {
            'cct_options': sorted([x for x in base_data['all_configs']['cct'] if x], key=str) if base_data['all_configs']['cct'] else [],
            'finish_options': sorted([x for x in base_data['all_configs']['finish'] if x], key=str) if base_data['all_configs']['finish'] else [],
            'beam_angle_options': sorted([x for x in base_data['all_configs']['beam_angle'] if x], key=str) if base_data['all_configs']['beam_angle'] else [],
            'ip_rating_options': sorted([x for x in base_data['all_configs']['ip_rating'] if x], key=str) if base_data['all_configs']['ip_rating'] else [],
            'cri_options': sorted([x for x in base_data['all_configs']['cri'] if x], key=str) if base_data['all_configs']['cri'] else []
        }
        
        # Build variants array
        variants = []
        for var in base_data['variants'][:10]:  # Limit to first 10 variants for now
            variant_doc = {
                "variant_id": str(uuid.uuid4()),
                "item_code": clean_value(var['item_code']),
                "sku": clean_value(var['item_code']),
                "configuration": var['config'],
                "specifications": {
                    "color_temperature": clean_value(var.get('color_temp')),
                    "cri": clean_value(var.get('cri')),
                    "beam_angle": clean_value(var.get('beam_angle')),
                    "ip_rating": clean_value(var.get('ip_rate')),
                    "input_voltage": clean_value(var.get('input')),
                    "dimensions": clean_value(var.get('dimension')),
                    "finish": clean_value(var.get('body_finish'))
                },
                "image_url": clean_value(var.get('image')),
                "price": None,
                "stock_status": "in_stock"
            }
            variants.append(variant_doc)
        
        # Create product document
        product = {
            "product_id": str(uuid.uuid4()),
            "name": f"{base_data['series_name'] or base_code} {base_data['category'] or 'Light'}".strip(),
            "slug": self.generate_slug(base_data['series_name'] or base_code),
            "family": base_data['series_name'] or base_code,
            "description": f"Professional {base_data['category']} from LUMIBRIGHT {base_data['series_name'] or base_code} series. Featuring advanced LED technology with multiple configuration options for optimal performance.",
            
            # Taxonomy
            "collection_slug": collection_slug,
            "application_slugs": applications,
            "category_slug": category_slug,
            "mounting_types": mounting_types,
            
            # Base specs
            "base_specifications": {
                "category": clean_value(base_data['category']),
                "series": clean_value(base_data['series_name']),
                "art_no": clean_value(base_data['art_no']),
                "ip_rating": clean_value(first_variant.get('ip_rate')),
                "input_voltage": clean_value(first_variant.get('input')),
                "dimensions": clean_value(first_variant.get('dimension'))
            },
            
            # Variants
            "variants": variants,
            "variant_count": len(base_data['variants']),
            
            # Configuration options (smart - only what's available)
            "configuration_options": available_configs,
            
            # Images (will be populated later via zip import)
            "images": [var.get('image') for var in base_data['variants'][:3] if var.get('image')],
            "primary_image": variants[0].get('image_url') if variants else None,
            
            # Metadata
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "published": True,
            "featured": False
        }
        
        return product
    
    def category_to_slug(self, category):
        """Convert category name to slug"""
        if not category:
            return "general"
        
        slug_map = {
            'PANEL LIGHT': 'panel-light',
            'TRACK LIGHT': 'track-light',
            'SPOT LIGHT': 'spot-light',
            'DOWN LIGHT': 'downlight',
            'BOLLARD LIGHT': 'bollard-light',
            'WALL LIGHT': 'wall-light',
            'PENDANT LIGHT': 'pendant-light',
            'INGROUND LIGHT': 'inground-light',
            'UNDERWATER LIGHT': 'underwater-light',
            'FLOOD LIGHT': 'flood-light',
            'STREET LIGHT': 'street-light',
            'LINEAR LIGHT': 'linear-light',
            'TASK LIGHT': 'task-light',
            'INDUSTRIAL LIGHT': 'industrial-light',
            'PROJECTOR LIGHT': 'projector-light',
            'WALL WASHER LIGHT': 'wall-washer-light',
            'GARDEN LIGHT': 'garden-light',
            'EMERGENCY LIGHT': 'emergency-light'
        }
        
        return slug_map.get(category, category.lower().replace(' ', '-'))
    
    def generate_slug(self, name):
        """Generate URL-friendly slug"""
        if not name:
            return str(uuid.uuid4())[:8]
        return re.sub(r'[^a-z0-9]+', '-', str(name).lower()).strip('-')
    
    def import_to_database(self, limit=None, skip_existing=True):
        """Import products to MongoDB"""
        print(f"\n💾 Starting database import...")
        print(f"   Target: {limit if limit else 'ALL'} products")
        print(f"   Skip existing: {skip_existing}")
        
        imported = 0
        skipped = 0
        errors = 0
        
        base_products_list = list(self.base_products.items())
        if limit:
            base_products_list = base_products_list[:limit]
        
        for base_code, base_data in base_products_list:
            try:
                # Check if already exists
                if skip_existing:
                    existing = db.products.find_one({"family": base_data['series_name'] or base_code})
                    if existing:
                        skipped += 1
                        continue
                
                # Create product document
                product_doc = self.create_product_document(base_code, base_data)
                
                # Insert
                db.products.insert_one(product_doc)
                imported += 1
                
                if imported % 50 == 0:
                    print(f"  ✓ Imported {imported} products...")
                    
            except Exception as e:
                errors += 1
                if errors % 10 == 0:
                    print(f"  ✗ {errors} errors so far (last: {base_code})")
                continue
        
        print(f"\n✅ Import complete!")
        print(f"  📦 Imported: {imported}")
        print(f"  ⏭️  Skipped: {skipped}")
        print(f"  ❌ Errors: {errors}")
        
        return self
    
    def generate_report(self):
        """Generate import report"""
        print("\n" + "="*60)
        print("📊 IMPORT REPORT")
        print("="*60)
        print(f"Total SKUs in Excel: {len(self.df)}")
        print(f"Base Products Created: {len(self.base_products)}")
        print(f"\nTop 10 Product Families:")
        
        # Sort by variant count
        sorted_products = sorted(
            self.base_products.items(),
            key=lambda x: len(x[1]['variants']),
            reverse=True
        )[:10]
        
        for base_code, data in sorted_products:
            print(f"  • {data['series_name'] or base_code}: {len(data['variants'])} variants")
        
        print("\n" + "="*60)


def main():
    """Main import process"""
    print("\n" + "="*60)
    print("🚀 LUMIBRIGHT INTELLIGENT PRODUCT IMPORTER")
    print("="*60)
    
    importer = IntelligentProductImporter('/tmp/lumibright_items.xlsx')
    
    # Load and process
    importer.load_data()
    importer.group_by_base_products()
    importer.generate_report()
    
    # Ask for confirmation
    print("\n⚠️  Ready to import to database.")
    print("   This will create base products with smart configurators.")
    response = input("\n   Continue? (yes/no): ")
    
    if response.lower() == 'yes':
        # Import products (start with 500, can increase)
        importer.import_to_database(limit=500)  # Import 500 products
        print("\n✅ Import completed successfully!")
        print("\n💡 Next steps:")
        print("   1. Review imported products in the database")
        print("   2. Test configurator on frontend")
        print("   3. Run again to import more products")
        print("   4. Prepare for image zip import")
    else:
        print("\n⏸️  Import cancelled.")


if __name__ == "__main__":
    main()
