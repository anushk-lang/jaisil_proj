"""
CORRECT Lumibright Product Importer
====================================
This creates ONE product per base code (e.g., LB5400) with a configurator
that generates the final order code based on user selections.

Example:
- Base Product: LB5400 (Track Light)
- User selects: CCT=3000K, Finish=WWH, Beam=C, Dimming=DR
- Generated Order Code: LB5400.C.830.WWH.110.DR
"""

import pandas as pd
import re
from pymongo import MongoClient
from datetime import datetime, timezone
import os
from dotenv import load_dotenv
import uuid
import json
import math

load_dotenv()

mongo_url = os.environ['MONGO_URL']
client = MongoClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]


class CorrectProductImporter:
    """Import products with proper configurator structure"""
    
    def __init__(self, excel_path):
        self.excel_path = excel_path
        self.df = None
        self.products_by_base = {}
        
    def load_data(self):
        """Load Excel data"""
        print("📥 Loading Excel file...")
        self.df = pd.read_excel(self.excel_path, sheet_name=0)
        print(f"✅ Loaded {len(self.df)} SKUs")
        return self
    
    def extract_base_code(self, item_code):
        """Extract base code: LB5400.C.865.WWH.110.DR -> LB5400"""
        if pd.isna(item_code):
            return None
        match = re.match(r'^([A-Z]+\d+)', str(item_code))
        return match.group(1) if match else None
    
    def parse_order_code_structure(self, item_code, base_code):
        """
        Parse order code segments:
        Format: BASE.BEAM.CCT.FINISH.ANGLE.DIMMING
        
        Example: LB5400.C.865.WWH.110.DR
        - BASE: LB5400
        - BEAM: C (Concentrated)
        - CCT: 865 (6500K)
        - FINISH: WWH (White)
        - ANGLE: 110 (110°)
        - DIMMING: DR (Dimmable)
        """
        if pd.isna(item_code) or not base_code:
            return {}
        
        # Remove base code and split
        remaining = str(item_code).replace(base_code + ".", "").split(".")
        
        config = {
            'segments': remaining,
            'parsed': {}
        }
        
        for segment in remaining:
            segment = segment.strip()
            if not segment or segment == base_code:
                continue
            
            # CCT detection (color temperature)
            if re.match(r'^\d{2,3}$', segment):
                if segment in ['27', '30', '32', '35', '40', '42', '45', '50', '56', '60', '65']:
                    config['parsed']['cct'] = segment + "00K"
                elif len(segment) == 3 and segment[0] in ['2', '3', '4', '5', '6', '8', '9']:
                    # 830 = 3000K, 840 = 4000K, 930 = 3000K CRI90
                    config['parsed']['cct'] = segment
            
            # Finish codes (3-letter uppercase)
            elif len(segment) == 3 and segment.isupper():
                config['parsed']['finish'] = segment
            
            # Beam type (single letter or 2 chars)
            elif len(segment) <= 2 and segment.isalpha():
                config['parsed']['beam_type'] = segment
            
            # Angle (numeric < 200)
            elif segment.isdigit() and int(segment) < 200:
                config['parsed']['angle'] = segment + "°"
            
            # Dimming
            elif segment in ['DR', 'DALI', 'ND', '0-10V']:
                config['parsed']['dimming'] = segment
        
        return config
    
    def clean_value(self, val):
        """Clean value for JSON compliance"""
        if pd.isna(val) or val is None:
            return None
        if isinstance(val, float):
            if math.isnan(val) or math.isinf(val):
                return None
        return str(val).strip() if isinstance(val, (int, float, str)) else val
    
    def determine_collection(self, base_code, category):
        """Determine LUMI INDOOR vs LUMI OUTDOOR"""
        if not base_code:
            return "lumi-indoor"
        
        code = str(base_code).upper()
        category_lower = str(category).lower() if category else ""
        
        # Outdoor indicators
        outdoor_keywords = ['bollard', 'inground', 'flood', 'street', 'underwater', 'garden', 'wall washer']
        
        if any(kw in category_lower for kw in outdoor_keywords):
            return "lumi-outdoor"
        
        # LBS prefix is outdoor
        if code.startswith('LBS'):
            return "lumi-outdoor"
        
        return "lumi-indoor"
    
    def ai_tag_application(self, category, specs):
        """AI-tag applications based on category"""
        category_lower = str(category).lower() if category else ""
        
        applications = []
        
        if any(kw in category_lower for kw in ['panel', 'down', 'linear', 'task']):
            applications.extend(['office', 'education'])
        
        if any(kw in category_lower for kw in ['track', 'spot', 'projector']):
            applications.extend(['retail', 'hospitality', 'museum-gallery'])
        
        if any(kw in category_lower for kw in ['bollard', 'inground', 'flood', 'street', 'underwater', 'garden', 'wall washer']):
            applications.extend(['outdoor', 'landscape'])
        
        if any(kw in category_lower for kw in ['pendant', 'wall', 'down']):
            applications.append('residential')
        
        if any(kw in category_lower for kw in ['industrial', 'high bay']):
            applications.append('industrial')
        
        # High CRI for healthcare
        cri = specs.get('cri')
        if cri and ('90' in str(cri) or '95' in str(cri)):
            applications.append('healthcare')
        
        return list(set(applications)) if applications else ['general']
    
    def ai_tag_mounting(self, category):
        """AI-tag mounting types"""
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
            'industrial': 'Ceiling Mounted',
            'magnetic': 'Magnetic Track'
        }
        
        for keyword, mounting in mounting_map.items():
            if keyword in category_lower:
                return [mounting]
        
        return ['Surface Mounted']
    
    def category_to_slug(self, category):
        """Convert category to slug"""
        if not category:
            return "general"
        
        slug_map = {
            'SPOT LIGHT': 'spot-light',
            'CEILING RECESSED LIGHT': 'ceiling-recessed-light',
            'PROJECTOR LIGHT': 'projector-light',
            'GARDEN LIGHT': 'garden-light',
            'WALL LIGHT': 'wall-light',
            'INGROUND LIGHT': 'inground-light',
            'WALL WASHER': 'wall-washer',
            'TRACK LIGHT': 'track-light',
            'DOWN LIGHT': 'downlight',
            'BOLLARD LIGHT': 'bollard-light',
            'CEILING SURFACE LIGHT': 'ceiling-surface-light',
            'MAGNETIC LIGHT': 'magnetic-light',
            'LINEAR LIGHT': 'linear-light',
            'FLOOD LIGHT': 'flood-light',
            'PANEL LIGHT': 'panel-light',
            'PENDANT LIGHT': 'pendant-light',
            'UNDERWATER LIGHT': 'underwater-light'
        }
        
        return slug_map.get(category, category.lower().replace(' ', '-'))
    
    def group_by_base_product(self):
        """Group all SKUs by base product code"""
        print("\n🔄 Grouping SKUs by base product...")
        
        for idx, row in self.df.iterrows():
            item_code = row.get('Item Code')
            base_code = self.extract_base_code(item_code)
            
            if not base_code:
                continue
            
            # Use Series Name if available, otherwise use base code
            series_name = self.clean_value(row.get('Series Name')) or base_code
            
            if base_code not in self.products_by_base:
                self.products_by_base[base_code] = {
                    'base_code': base_code,
                    'series_name': series_name,
                    'category': row.get('Category List'),
                    'art_no': row.get('Art No'),
                    'skus': [],
                    'config_options': {
                        'cct': set(),
                        'finish': set(),
                        'beam_type': set(),
                        'angle': set(),
                        'dimming': set(),
                        'ip_rating': set(),
                        'cri': set()
                    }
                }
            
            # Parse configuration
            config = self.parse_order_code_structure(item_code, base_code)
            
            # Add SKU
            sku_data = {
                'item_code': self.clean_value(item_code),
                'config_segments': config.get('segments', []),
                'config_parsed': config.get('parsed', {}),
                'specs': {
                    'color_temp': self.clean_value(row.get('Color Temp ')),
                    'cri': self.clean_value(row.get('CRI')),
                    'beam_angle': self.clean_value(row.get('Beam Angle')),
                    'ip_rating': self.clean_value(row.get('IP Rate')),
                    'input_voltage': self.clean_value(row.get('Input')),
                    'dimensions': self.clean_value(row.get('Dimension')),
                    'body_finish': self.clean_value(row.get('Body Finish'))
                },
                'image_url': self.clean_value(row.get('Unnamed: 21'))
            }
            
            self.products_by_base[base_code]['skus'].append(sku_data)
            
            # Collect unique config options
            parsed = config.get('parsed', {})
            if parsed.get('cct'):
                self.products_by_base[base_code]['config_options']['cct'].add(parsed['cct'])
            if parsed.get('finish'):
                self.products_by_base[base_code]['config_options']['finish'].add(parsed['finish'])
            if parsed.get('beam_type'):
                self.products_by_base[base_code]['config_options']['beam_type'].add(parsed['beam_type'])
            if parsed.get('angle'):
                self.products_by_base[base_code]['config_options']['angle'].add(parsed['angle'])
            if parsed.get('dimming'):
                self.products_by_base[base_code]['config_options']['dimming'].add(parsed['dimming'])
            if sku_data['specs']['ip_rating']:
                self.products_by_base[base_code]['config_options']['ip_rating'].add(sku_data['specs']['ip_rating'])
            if sku_data['specs']['cri']:
                self.products_by_base[base_code]['config_options']['cri'].add(sku_data['specs']['cri'])
        
        print(f"✅ Grouped into {len(self.products_by_base)} base products")
        
        # Show sample
        sample_base = list(self.products_by_base.keys())[0]
        sample_data = self.products_by_base[sample_base]
        print(f"\n📋 Sample: {sample_base}")
        print(f"   Series: {sample_data['series_name']}")
        print(f"   Total SKUs: {len(sample_data['skus'])}")
        print(f"   CCT Options: {len(sample_data['config_options']['cct'])}")
        print(f"   Finish Options: {len(sample_data['config_options']['finish'])}")
        
        return self
    
    def create_product_document(self, base_code, data):
        """Create proper product document with configurator"""
        
        first_sku = data['skus'][0] if data['skus'] else {}
        
        # Collection and taxonomy
        collection_slug = self.determine_collection(base_code, data['category'])
        category_slug = self.category_to_slug(data['category'])
        
        specs = first_sku.get('specs', {})
        applications = self.ai_tag_application(data['category'], specs)
        mounting_types = self.ai_tag_mounting(data['category'])
        
        # Build configurator options (only available ones)
        configurator_options = {}
        
        for key, values in data['config_options'].items():
            if values:
                sorted_values = sorted([str(v) for v in values if v], key=str)
                if sorted_values:
                    configurator_options[key] = sorted_values
        
        # Order code template
        # Based on analysis: BASE.BEAM.CCT.FINISH.ANGLE.DIMMING
        order_code_template = f"{base_code}.[beam_type].[cct].[finish].[angle].[dimming]"
        
        # Create product document
        product = {
            "product_id": str(uuid.uuid4()),
            "name": f"{data['series_name']} - {data['category']}" if data['series_name'] != base_code else f"{base_code} {data['category']}",
            "slug": data['series_name'].lower().replace(' ', '-') if data['series_name'] else base_code.lower(),
            "family": data['series_name'],
            "base_code": base_code,
            "description": f"Professional {data['category']} from LUMIBRIGHT. Configure your perfect lighting solution with multiple options for color temperature, finish, beam angle, and dimming. Base code: {base_code}",
            
            # Taxonomy
            "collection_slug": collection_slug,
            "application_slugs": applications,
            "category_slug": category_slug,
            "mounting_types": mounting_types,
            
            # Configurator
            "configurator": {
                "order_code_template": order_code_template,
                "options": configurator_options,
                "option_labels": {
                    "cct": "Color Temperature",
                    "finish": "Body Finish",
                    "beam_type": "Beam Type",
                    "angle": "Beam Angle",
                    "dimming": "Dimming Option",
                    "ip_rating": "IP Rating",
                    "cri": "CRI (Color Rendering Index)"
                }
            },
            
            # All available SKUs (for validation)
            "available_skus": [sku['item_code'] for sku in data['skus'][:100]],  # Limit for performance
            "total_sku_count": len(data['skus']),
            
            # Base specifications
            "base_specifications": {
                "category": data['category'],
                "series": data['series_name'],
                "art_no": self.clean_value(data['art_no']),
                "ip_rating": specs.get('ip_rating'),
                "input_voltage": specs.get('input_voltage'),
                "dimensions": specs.get('dimensions')
            },
            
            # Images (first few SKU images)
            "images": [sku.get('image_url') for sku in data['skus'][:3] if sku.get('image_url')],
            "primary_image": first_sku.get('image_url'),
            
            # Metadata
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "published": True,
            "featured": False
        }
        
        return product
    
    def import_to_database(self, limit=None):
        """Import products to database"""
        print(f"\n💾 Starting database import...")
        print(f"   Target: {limit if limit else 'ALL'} products")
        
        imported = 0
        skipped = 0
        errors = 0
        
        base_products_list = list(self.products_by_base.items())
        if limit:
            base_products_list = base_products_list[:limit]
        
        for base_code, data in base_products_list:
            try:
                # Check if exists
                existing = db.products.find_one({"base_code": base_code})
                if existing:
                    skipped += 1
                    continue
                
                # Create document
                product_doc = self.create_product_document(base_code, data)
                
                # Insert
                db.products.insert_one(product_doc)
                imported += 1
                
                if imported % 50 == 0:
                    print(f"  ✓ Imported {imported} products...")
                    
            except Exception as e:
                errors += 1
                if errors % 10 == 0:
                    print(f"  ✗ {errors} errors (last: {base_code} - {str(e)[:50]})")
                continue
        
        print(f"\n✅ Import complete!")
        print(f"  📦 Imported: {imported}")
        print(f"  ⏭️  Skipped: {skipped}")
        print(f"  ❌ Errors: {errors}")
        
        return self
    
    def generate_report(self):
        """Generate report"""
        print("\n" + "="*80)
        print("📊 IMPORT REPORT - CORRECT STRUCTURE")
        print("="*80)
        print(f"Total SKUs: {len(self.df)}")
        print(f"Base Products: {len(self.products_by_base)}")
        
        # Show products with most configurability
        print(f"\n🎛️  Top 10 Most Configurable Products:")
        
        sorted_products = sorted(
            self.products_by_base.items(),
            key=lambda x: sum(len(v) for v in x[1]['config_options'].values()),
            reverse=True
        )[:10]
        
        for base_code, data in sorted_products:
            total_options = sum(len(v) for v in data['config_options'].values())
            print(f"  • {data['series_name']} ({base_code}): {total_options} total options")
            print(f"    - {len(data['skus'])} SKUs")
            for key, values in data['config_options'].items():
                if values:
                    print(f"    - {key}: {len(values)} options")
        
        print("\n" + "="*80)


def main():
    """Main import process"""
    print("\n" + "="*80)
    print("🚀 CORRECT LUMIBRIGHT PRODUCT IMPORTER")
    print("   ONE product per base code + Configurator")
    print("="*80)
    
    importer = CorrectProductImporter('/tmp/lumibright_items.xlsx')
    
    importer.load_data()
    importer.group_by_base_product()
    importer.generate_report()
    
    print("\n⚠️  Ready to import to database.")
    print("   This creates ONE product per base code with configurator.")
    response = input("\n   Continue? (yes/no): ")
    
    if response.lower() == 'yes':
        importer.import_to_database(limit=500)
        print("\n✅ Import completed successfully!")
        print("\n💡 Next steps:")
        print("   1. Build frontend configurator UI")
        print("   2. Test order code generation")
        print("   3. Import remaining products")
    else:
        print("\n⏸️  Import cancelled.")


if __name__ == "__main__":
    main()
