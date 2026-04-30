"""
CORRECT Product Importer - Using Actual Column Data
====================================================
Uses real specification columns (Color Temp, Beam Angle, Body Finish, etc.)
instead of trying to parse item codes.
"""

import pandas as pd
import re
from pymongo import MongoClient
from datetime import datetime, timezone
import os
from dotenv import load_dotenv
import uuid
import math

load_dotenv()

mongo_url = os.environ['MONGO_URL']
client = MongoClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'lumibright_cms')]


class IntelligentProductImporter:
    """Import products with intelligent configurator using actual spec data"""
    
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
        """Extract base code: LB2777.N.940.WWH -> LB2777"""
        if pd.isna(item_code):
            return None
        match = re.match(r'^([A-Z]+\d+)', str(item_code))
        return match.group(1) if match else None
    
    def clean_value(self, val):
        """Clean value for JSON compliance"""
        if pd.isna(val) or val is None:
            return None
        if isinstance(val, float):
            if math.isnan(val) or math.isinf(val):
                return None
        return str(val).strip() if isinstance(val, (int, float, str)) else val
    
    def extract_power_from_input(self, input_str):
        """Extract power/wattage from input string"""
        if not input_str or pd.isna(input_str):
            return None
        # Look for patterns like "12W", "20W" in the string
        match = re.search(r'(\d+)W', str(input_str))
        if match:
            return match.group(1) + "W"
        return None
    
    def determine_collection(self, base_code, category):
        """Determine LUMI INDOOR vs LUMI OUTDOOR"""
        if not base_code:
            return "lumi-indoor"
        
        code = str(base_code).upper()
        category_lower = str(category).lower() if category else ""
        
        outdoor_keywords = ['bollard', 'inground', 'flood', 'street', 'underwater', 'garden', 'wall washer']
        
        if any(kw in category_lower for kw in outdoor_keywords):
            return "lumi-outdoor"
        
        if code.startswith('LBS'):
            return "lumi-outdoor"
        
        return "lumi-indoor"
    
    def ai_tag_application(self, category):
        """AI-tag applications"""
        category_lower = str(category).lower() if category else ""
        
        applications = []
        
        if any(kw in category_lower for kw in ['panel', 'down', 'linear', 'task']):
            applications.extend(['office', 'education'])
        
        if any(kw in category_lower for kw in ['track', 'spot', 'projector']):
            applications.extend(['retail', 'hospitality', 'museum-gallery'])
        
        if any(kw in category_lower for kw in ['bollard', 'inground', 'flood', 'street', 'underwater', 'garden']):
            applications.extend(['outdoor', 'landscape'])
        
        if any(kw in category_lower for kw in ['pendant', 'wall', 'down']):
            applications.append('residential')
        
        return list(set(applications)) if applications else ['general']
    
    def ai_tag_mounting(self, category):
        """AI-tag mounting types"""
        category_lower = str(category).lower() if category else ""
        
        mounting_map = {
            'panel': 'Recessed',
            'down': 'Recessed',
            'recessed': 'Recessed',
            'track': 'Track Mounted',
            'spot': 'Surface Mounted',
            'wall': 'Wall Mounted',
            'pendant': 'Suspended/Pendant',
            'bollard': 'Bollard/Post',
            'inground': 'Inground',
            'underwater': 'Underwater',
            'flood': 'Surface Mounted',
            'linear': 'Linear/Strip',
            'magnetic': 'Magnetic Track',
            'surface': 'Surface Mounted',
            'ceiling': 'Ceiling Mounted'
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
        """Group all SKUs by base product, collecting real spec options"""
        print("\n🔄 Grouping SKUs by base product...")
        
        for idx, row in self.df.iterrows():
            item_code = row.get('Item Code')
            base_code = self.extract_base_code(item_code)
            
            if not base_code:
                continue
            
            series_name = self.clean_value(row.get('Series Name')) or base_code
            
            if base_code not in self.products_by_base:
                self.products_by_base[base_code] = {
                    'base_code': base_code,
                    'series_name': series_name,
                    'category': row.get('Category List'),
                    'art_no': row.get('Art No'),
                    'skus': [],
                    'config_options': {
                        'color_temperature': set(),
                        'beam_angle': set(),
                        'body_finish': set(),
                        'cri': set(),
                        'ip_rating': set(),
                        'power': set(),
                        'input_voltage': set(),
                        'dimension': set()
                    }
                }
            
            # Collect actual specification values from columns
            sku_data = {
                'item_code': self.clean_value(item_code),
                'specs': {
                    'color_temperature': self.clean_value(row.get('Color Temp ')),
                    'cri': self.clean_value(row.get('CRI')),
                    'beam_angle': self.clean_value(row.get('Beam Angle')),
                    'ip_rating': self.clean_value(row.get('IP Rate')),
                    'input_voltage': self.clean_value(row.get('Input')),
                    'dimension': self.clean_value(row.get('Dimension')),
                    'body_finish': self.clean_value(row.get('Body Finish')),
                    'power': self.extract_power_from_input(row.get('Input'))
                },
                'image_url': self.clean_value(row.get('Unnamed: 21'))
            }
            
            self.products_by_base[base_code]['skus'].append(sku_data)
            
            # Collect unique configuration options from actual spec data
            if sku_data['specs']['color_temperature']:
                self.products_by_base[base_code]['config_options']['color_temperature'].add(
                    sku_data['specs']['color_temperature']
                )
            
            if sku_data['specs']['beam_angle']:
                self.products_by_base[base_code]['config_options']['beam_angle'].add(
                    sku_data['specs']['beam_angle']
                )
            
            if sku_data['specs']['body_finish']:
                self.products_by_base[base_code]['config_options']['body_finish'].add(
                    sku_data['specs']['body_finish']
                )
            
            if sku_data['specs']['cri']:
                self.products_by_base[base_code]['config_options']['cri'].add(
                    sku_data['specs']['cri']
                )
            
            if sku_data['specs']['ip_rating']:
                self.products_by_base[base_code]['config_options']['ip_rating'].add(
                    sku_data['specs']['ip_rating']
                )
            
            if sku_data['specs']['power']:
                self.products_by_base[base_code]['config_options']['power'].add(
                    sku_data['specs']['power']
                )
            
            if sku_data['specs']['input_voltage']:
                self.products_by_base[base_code]['config_options']['input_voltage'].add(
                    sku_data['specs']['input_voltage']
                )
            
            if sku_data['specs']['dimension']:
                self.products_by_base[base_code]['config_options']['dimension'].add(
                    sku_data['specs']['dimension']
                )
        
        print(f"✅ Grouped into {len(self.products_by_base)} base products")
        return self
    
    def create_product_document(self, base_code, data):
        """Create product document with intelligent configurator"""
        
        first_sku = data['skus'][0] if data['skus'] else {}
        
        # Taxonomy
        collection_slug = self.determine_collection(base_code, data['category'])
        category_slug = self.category_to_slug(data['category'])
        applications = self.ai_tag_application(data['category'])
        mounting_types = self.ai_tag_mounting(data['category'])
        
        # Build configurator options - only non-empty ones
        configurator_options = {}
        option_labels = {}
        
        if data['config_options']['color_temperature']:
            configurator_options['color_temperature'] = sorted([str(v) for v in data['config_options']['color_temperature'] if v])
            option_labels['color_temperature'] = 'Color Temperature'
        
        if data['config_options']['beam_angle']:
            configurator_options['beam_angle'] = sorted([str(v) for v in data['config_options']['beam_angle'] if v])
            option_labels['beam_angle'] = 'Beam Angle'
        
        if data['config_options']['body_finish']:
            configurator_options['body_finish'] = sorted([str(v) for v in data['config_options']['body_finish'] if v])
            option_labels['body_finish'] = 'Body Finish'
        
        if data['config_options']['cri']:
            configurator_options['cri'] = sorted([str(v) for v in data['config_options']['cri'] if v])
            option_labels['cri'] = 'CRI (Color Rendering Index)'
        
        if data['config_options']['ip_rating']:
            configurator_options['ip_rating'] = sorted([str(v) for v in data['config_options']['ip_rating'] if v])
            option_labels['ip_rating'] = 'IP Rating'
        
        if data['config_options']['power']:
            configurator_options['power'] = sorted([str(v) for v in data['config_options']['power'] if v])
            option_labels['power'] = 'Power / Wattage'
        
        if data['config_options']['dimension']:
            configurator_options['dimension'] = sorted([str(v) for v in data['config_options']['dimension'] if v])
            option_labels['dimension'] = 'Dimension'
        
        # Create product document
        product = {
            "product_id": str(uuid.uuid4()),
            "name": f"{data['series_name']} - {data['category']}" if data['series_name'] != base_code else f"{base_code} {data['category']}",
            "slug": data['series_name'].lower().replace(' ', '-') if data['series_name'] else base_code.lower(),
            "family": data['series_name'],
            "base_code": base_code,
            "description": f"Professional {data['category']} from LUMIBRIGHT. Configure your perfect lighting solution with multiple options. Base code: {base_code}",
            
            # Taxonomy
            "collection_slug": collection_slug,
            "application_slugs": applications,
            "category_slug": category_slug,
            "mounting_types": mounting_types,
            
            # Configurator with actual spec data
            "configurator": {
                "options": configurator_options,
                "option_labels": option_labels
            },
            
            # All available SKUs
            "available_skus": [sku['item_code'] for sku in data['skus'][:200]],
            "total_sku_count": len(data['skus']),
            
            # Base specifications
            "base_specifications": {
                "category": data['category'],
                "series": data['series_name'],
                "art_no": self.clean_value(data['art_no'])
            },
            
            # Images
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
                    print(f"  ✗ {errors} errors (last: {base_code})")
                continue
        
        print(f"\n✅ Import complete!")
        print(f"  📦 Imported: {imported}")
        print(f"  ⏭️  Skipped: {skipped}")
        print(f"  ❌ Errors: {errors}")
        
        return self
    
    def generate_report(self):
        """Generate report"""
        print("\n" + "="*80)
        print("📊 INTELLIGENT CONFIGURATOR REPORT")
        print("="*80)
        print(f"Total SKUs: {len(self.df)}")
        print(f"Base Products: {len(self.products_by_base)}")
        
        # Show products with most options
        print(f"\n🎛️  Top 5 Most Configurable Products:")
        
        sorted_products = sorted(
            self.products_by_base.items(),
            key=lambda x: sum(len(v) for v in x[1]['config_options'].values()),
            reverse=True
        )[:5]
        
        for base_code, data in sorted_products:
            total_options = sum(len(v) for v in data['config_options'].values())
            print(f"\n  • {data['series_name']} ({base_code})")
            print(f"    Total SKUs: {len(data['skus'])}")
            print(f"    Configuration Options:")
            for key, values in data['config_options'].items():
                if values:
                    print(f"      - {key}: {len(values)} options → {list(values)[:3]}")
        
        print("\n" + "="*80)


def main():
    """Main import process"""
    print("\n" + "="*80)
    print("🚀 INTELLIGENT PRODUCT IMPORTER")
    print("   Using ACTUAL specification data from columns")
    print("="*80)
    
    importer = IntelligentProductImporter('/tmp/lumibright_items.xlsx')
    
    importer.load_data()
    importer.group_by_base_product()
    importer.generate_report()
    
    print("\n⚠️  Ready to import to database.")
    response = input("\n   Continue? (yes/no): ")
    
    if response.lower() == 'yes':
        importer.import_to_database(limit=500)
        print("\n✅ Import completed successfully!")
    else:
        print("\n⏸️  Import cancelled.")


if __name__ == "__main__":
    main()
