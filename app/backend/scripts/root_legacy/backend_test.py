#!/usr/bin/env python3

import requests
import json
import sys
from datetime import datetime

class ADLERAPITester:
    def __init__(self, base_url="https://flipbook-gallery-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, test_func):
        """Run a single test and track results"""
        print(f"\n🔍 Testing {name}...")
        self.tests_run += 1
        
        try:
            success = test_func()
            if success:
                self.tests_passed += 1
                print(f"✅ {name} - PASSED")
            else:
                self.failed_tests.append(name)
                print(f"❌ {name} - FAILED")
            return success
        except Exception as e:
            self.failed_tests.append(f"{name} - ERROR: {str(e)}")
            print(f"❌ {name} - ERROR: {str(e)}")
            return False

    def test_adler_family_listing(self):
        """Test ADLER family listing endpoint"""
        url = f"{self.base_url}/api/product-catalog?family=adler"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            print(f"Status: {response.status_code}")
            return False
            
        data = response.json()
        products = data.get('products', [])
        
        # Should have exactly 5 ADLER products
        if len(products) != 5:
            print(f"Expected 5 ADLER products, found {len(products)}")
            return False
            
        print(f"Found {len(products)} ADLER products")
        
        # Check each product has base_code starting with LA94
        adler_codes = []
        for product in products:
            base_code = product.get('base_code', '')
            if not base_code.startswith('LA94'):
                print(f"Invalid base code: {base_code}")
                return False
            adler_codes.append(base_code)
            
        print(f"ADLER products found: {', '.join(adler_codes)}")
        return True

    def test_specific_adler_products(self):
        """Test each specific ADLER product endpoint"""
        expected_products = [
            ("LA9403", "f7258e47-dbc0-4752-8958-fbe246db2860", 16),  # Expected SKU count
            ("LA9410", "4a6ec496-27ea-4c77-8c76-5c7a6e33fed7", 8),
            ("LA9417", "5d10b2c7-e9f1-4304-bed6-900e102e2870", 18),
            ("LA9419", "ec8fb556-b3e6-4445-b14d-c7349dcf16f2", 16),
            ("LA9420", "f97e068e-7b75-4aa5-8480-4bc38df2e0c4", 8)
        ]
        
        all_success = True
        total_skus = 0
        
        for base_code, product_id, expected_skus in expected_products:
            # Test by base code (case-insensitive)
            url = f"{self.base_url}/api/product-catalog/{base_code.lower()}"
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                print(f"Failed to fetch {base_code}: {response.status_code}")
                all_success = False
                continue
                
            data = response.json()
            
            # Check basic product data
            if data.get('base_code') != base_code:
                print(f"{base_code}: Wrong base_code returned")
                all_success = False
                continue
                
            # Check dynamic title (not hardcoded)
            name = data.get('name', '')
            if name.startswith('DUSTIN') or 'DUSTIN' in name:
                print(f"{base_code}: Title appears to be hardcoded with DUSTIN")
                all_success = False
                continue
                
            if not name.startswith('ADLER'):
                print(f"{base_code}: Title doesn't start with ADLER: {name}")
                all_success = False
                continue
                
            # Check configurator exists
            configurator = data.get('configurator', {})
            if not configurator.get('enabled'):
                print(f"{base_code}: Configurator not enabled")
                all_success = False
                continue
                
            # Check SKU count
            sku_count = data.get('sku_count', 0)
            actual_skus = len(data.get('skus', []))
            total_skus += actual_skus
            
            if sku_count != expected_skus:
                print(f"{base_code}: Expected {expected_skus} SKUs, got {sku_count}")
                all_success = False
                
            if actual_skus != expected_skus:
                print(f"{base_code}: Expected {expected_skus} SKUs in array, got {actual_skus}")
                all_success = False
                
            # Check configurator options for ADLER format
            options = configurator.get('options', {})
            required_options = ['cct', 'beam_angle', 'body_finish']
            
            for option in required_options:
                if option not in options:
                    print(f"{base_code}: Missing option {option} in configurator")
                    all_success = False
                    
            print(f"✅ {base_code}: {actual_skus} SKUs, configurator enabled")
            
        print(f"\nTotal SKUs across all ADLER products: {total_skus}")
        if total_skus != 66:
            print(f"❌ Expected total of 66 SKUs, got {total_skus}")
            all_success = False
        else:
            print("✅ Total SKU count matches expected (66)")
            
        return all_success

    def test_configurator_order_codes(self):
        """Test that configurators generate correct ADLER format codes"""
        # Test with LA9403 as example
        url = f"{self.base_url}/api/product-catalog/la9403"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return False
            
        data = response.json()
        configurator = data.get('configurator', {})
        options = configurator.get('options', {})
        
        # Check ADLER format: BASE.TYPE.CCT.FINISH.BEAM[.DDIM]
        template = configurator.get('order_code_template', '')
        print(f"Order code template: {template}")
        
        # Verify SKUs follow ADLER pattern
        skus = data.get('skus', [])
        if not skus:
            print("No SKUs to verify")
            return False
            
        sample_sku = skus[0].get('sku_code', '')
        parts = sample_sku.split('.')
        
        # Should be LA9403.{TYPE}.{CCT}.{FINISH}.{BEAM}[.DDIM]
        if len(parts) < 5:
            print(f"SKU format incorrect: {sample_sku}")
            return False
            
        # Check base code
        if parts[0] != 'LA9403':
            print(f"Base code incorrect in SKU: {parts[0]}")
            return False
            
        # Check CCT format (should be 830, 840, 850, 860)
        cct_part = parts[2]
        valid_ccts = ['830', '840', '850', '860']
        if cct_part not in valid_ccts:
            print(f"CCT format incorrect: {cct_part}")
            return False
            
        print(f"✅ Sample SKU format correct: {sample_sku}")
        return True

    def test_pdf_generation(self):
        """Test PDF generation endpoints"""
        # Test general datasheet
        url = f"{self.base_url}/api/products/f7258e47-dbc0-4752-8958-fbe246db2860/general-datasheet"
        response = requests.get(url, timeout=15)
        
        if response.status_code == 200 and 'pdf' in response.headers.get('content-type', '').lower():
            print("✅ General datasheet endpoint working")
            general_pdf_ok = True
        else:
            print(f"❌ General datasheet failed: {response.status_code}")
            general_pdf_ok = False
            
        # Test configuration-specific datasheet
        config_url = f"{self.base_url}/api/products/f7258e47-dbc0-4752-8958-fbe246db2860/datasheet"
        config_data = {
            "configuration": {
                "cct": "3000K",
                "beam_angle": "60°",
                "body_finish": "WBK",
                "dimming": "STD"
            }
        }
        
        response = requests.post(config_url, json=config_data, timeout=15)
        
        if response.status_code == 200 and 'pdf' in response.headers.get('content-type', '').lower():
            print("✅ Configuration-specific datasheet working")
            config_pdf_ok = True
        else:
            print(f"❌ Configuration datasheet failed: {response.status_code}")
            config_pdf_ok = False
            
        return general_pdf_ok and config_pdf_ok

    def test_breadcrumb_navigation(self):
        """Test that product URLs follow hierarchical structure"""
        # Test ADLER family page exists
        family_url = f"{self.base_url}/api/product-catalog?family=adler"
        response = requests.get(family_url, timeout=10)
        
        if response.status_code != 200:
            print("ADLER family listing not accessible")
            return False
            
        # Test individual product accessibility
        product_url = f"{self.base_url}/api/product-catalog/la9403"
        response = requests.get(product_url, timeout=10)
        
        if response.status_code != 200:
            print("Individual ADLER product not accessible")
            return False
            
        print("✅ Navigation endpoints accessible")
        return True

    def test_visual_indicators(self):
        """Test that products have visual indicator data"""
        url = f"{self.base_url}/api/product-catalog/la9403"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return False
            
        data = response.json()
        configurator = data.get('configurator', {})
        options = configurator.get('options', {})
        
        # Check for CCT options (for swatches)
        if 'cct' not in options or not options['cct']:
            print("No CCT options for color swatches")
            return False
            
        # Check for beam angle options (for icons)
        if 'beam_angle' not in options or not options['beam_angle']:
            print("No beam angle options for visual indicators")
            return False
            
        # Check for finish options (for finish swatches)
        if 'body_finish' not in options or not options['body_finish']:
            print("No finish options for swatches")
            return False
            
        # Check for DALI option (for lightning bolt)
        dimming_options = options.get('dimming', [])
        has_dali = 'DALI' in dimming_options
        
        print(f"✅ Visual indicators available - CCT: {options['cct']}, Beam: {options['beam_angle']}, Finish: {options['body_finish']}, DALI: {has_dali}")
        return True

    def run_all_tests(self):
        """Run comprehensive ADLER family test suite"""
        print(f"\n{'='*80}")
        print(f"ADLER FAMILY COMPREHENSIVE TEST SUITE")
        print(f"Target: {self.base_url}")
        print(f"{'='*80}")
        
        # Define test cases
        tests = [
            ("ADLER Family Listing (5 products)", self.test_adler_family_listing),
            ("Individual ADLER Product Details", self.test_specific_adler_products),
            ("Configurator Order Code Generation", self.test_configurator_order_codes),
            ("PDF Generation Endpoints", self.test_pdf_generation),
            ("Breadcrumb Navigation", self.test_breadcrumb_navigation),
            ("Visual Indicators Data", self.test_visual_indicators)
        ]
        
        # Run each test
        for name, test_func in tests:
            self.run_test(name, test_func)
        
        # Print summary
        print(f"\n{'='*80}")
        print(f"TEST SUMMARY")
        print(f"{'='*80}")
        print(f"Tests run: {self.tests_run}")
        print(f"Tests passed: {self.tests_passed}")
        print(f"Tests failed: {len(self.failed_tests)}")
        print(f"Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.failed_tests:
            print(f"\nFailed tests:")
            for failure in self.failed_tests:
                print(f"  ❌ {failure}")
        
        return self.tests_passed == self.tests_run

def main():
    tester = ADLERAPITester()
    success = tester.run_all_tests()
    
    if success:
        print(f"\n🎉 ALL TESTS PASSED - ADLER family ready for frontend testing")
        return 0
    else:
        print(f"\n💥 SOME TESTS FAILED - Check backend implementation")
        return 1

if __name__ == "__main__":
    sys.exit(main())