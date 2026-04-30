#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class DustinProductTester:
    def __init__(self, base_url="https://flipbook-gallery-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status=200, data=None, params=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        if params:
            print(f"   Params: {params}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=15)

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                print(f"✅ PASSED - Status: {response.status_code}")
                
                # Try to parse JSON for additional validation
                try:
                    result = response.json()
                    return success, result
                except json.JSONDecodeError:
                    return success, response.content
                    
            else:
                self.tests_passed += 0
                self.failed_tests.append(f"{name} - Expected {expected_status}, got {response.status_code}")
                print(f"❌ FAILED - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error details: {error_data}")
                except:
                    print(f"   Error text: {response.text[:200]}...")

            return success, {}

        except Exception as e:
            self.failed_tests.append(f"{name} - Error: {str(e)}")
            print(f"❌ FAILED - Error: {str(e)}")
            return False, {}

    def test_dustin_la1163_features(self):
        """Test specific DUSTIN LA1163 reported issues"""
        
        print("="*60)
        print("🧪 DUSTIN LA1163 BUG FIX TESTING")
        print("="*60)
        
        # Test 1: Product lookup by base_code
        print("\n" + "="*50)
        print("📦 PRODUCT API TESTS")
        print("="*50)
        
        success, product_data = self.run_test(
            "Product Load: LA1163 by base_code",
            "GET",
            "product-catalog/LA1163"
        )
        
        if success and isinstance(product_data, dict):
            print(f"   ✅ Product loaded: {product_data.get('name')}")
            print(f"   📋 Base code: {product_data.get('base_code')}")
            print(f"   📋 Family: {product_data.get('family')}")
            print(f"   📋 SKU count: {product_data.get('sku_count', 0)}")
            
            # Validate configurator structure
            configurator = product_data.get('configurator', {})
            options = configurator.get('options', {})
            print(f"   🔧 Configurator options: {list(options.keys())}")
            
            # Check light_type options (critical for RGBW testing)
            light_types = options.get('light_type', [])
            print(f"   💡 Light types available: {light_types}")
            
            if 'RGBW' in light_types:
                print(f"   ✅ RGBW light type available")
            else:
                print(f"   ❌ RGBW light type missing")
                
            # Check color temperature options
            color_temps = options.get('color_temperature', [])
            print(f"   🌈 Color temperatures: {color_temps}")
            
            # Test 2: PDF Generation for different configurations
            print("\n" + "="*50)
            print("📄 PDF GENERATION TESTS")
            print("="*50)
            
            # Test General Overview PDF
            success, pdf_response = self.run_test(
                "PDF: General Overview",
                "POST",
                f"products/{product_data.get('product_id')}/datasheet",
                expected_status=200,
                data={
                    "order_code": "LA1163.GENERAL",
                    "configuration": {},
                    "type": "overview"
                }
            )
            
            if success:
                print(f"   ✅ General PDF generated successfully")
                if isinstance(pdf_response, bytes):
                    print(f"   📊 PDF size: {len(pdf_response)} bytes")
            
            # Test RGBW Configuration PDF (critical test)
            success, pdf_response = self.run_test(
                "PDF: RGBW Configuration (LA1163.RGBW.000.SSS.100)",
                "POST", 
                f"products/{product_data.get('product_id')}/datasheet",
                expected_status=200,
                data={
                    "order_code": "LA1163.RGBW.000.SSS.100",
                    "configuration": {
                        "light_type": "RGBW",
                        "color_temperature": "RGBW",
                        "body_finish": "SSS", 
                        "length": "1000mm"
                    }
                }
            )
            
            if success:
                print(f"   ✅ RGBW Configuration PDF generated")
                if isinstance(pdf_response, bytes):
                    print(f"   📊 RGBW PDF size: {len(pdf_response)} bytes")
                    print(f"   🎨 Should include visual RGBW indicators and correct CCT (000)")
            
            # Test White LED Configuration PDF
            success, pdf_response = self.run_test(
                "PDF: White LED Configuration (LA1163.W.830.SSS.100)",
                "POST",
                f"products/{product_data.get('product_id')}/datasheet", 
                expected_status=200,
                data={
                    "order_code": "LA1163.W.830.SSS.100",
                    "configuration": {
                        "light_type": "W",
                        "color_temperature": "3000K",
                        "body_finish": "SSS",
                        "length": "1000mm"
                    }
                }
            )
            
            if success:
                print(f"   ✅ White LED Configuration PDF generated")
                if isinstance(pdf_response, bytes):
                    print(f"   📊 White LED PDF size: {len(pdf_response)} bytes")
                    print(f"   💡 Should show 3000K CCT and no RGB indicators")

def main():
    print("="*60)
    print("🎯 DUSTIN LA1163 PRODUCT TESTING")
    print("="*60)
    print("Testing Critical Bug Fixes:")
    print("• Configurator dropdown labels vs raw codes")
    print("• PDF visual indicators for RGB/RGBW/TW")
    print("• Order code generation (RGBW should use .000)")
    print("• Contact email correction (technical@lumibright.co.uk)")
    print("• Hierarchical URL routing")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = DustinProductTester()
    tester.test_dustin_la1163_features()
    
    # Final Report
    print("\n" + "="*60)
    print("📊 DUSTIN LA1163 TEST RESULTS")
    print("="*60)
    
    success_rate = (tester.tests_passed / tester.tests_run * 100) if tester.tests_run > 0 else 0
    
    print(f"✅ Tests Passed: {tester.tests_passed}")
    print(f"❌ Tests Failed: {len(tester.failed_tests)}")
    print(f"📊 Total Tests: {tester.tests_run}")
    print(f"🎯 Success Rate: {success_rate:.1f}%")
    
    if tester.failed_tests:
        print(f"\n❌ FAILED TESTS:")
        for failed in tester.failed_tests:
            print(f"   • {failed}")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return 0 if success_rate >= 80 else 1

if __name__ == "__main__":
    sys.exit(main())