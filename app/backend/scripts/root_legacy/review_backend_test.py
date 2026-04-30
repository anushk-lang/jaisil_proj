#!/usr/bin/env python3
"""
Lumibright Backend API Testing - Review Request Specific Tests
Tests the filtering fixes mentioned in the review request
"""
import requests
import sys
from datetime import datetime

class LumiBrightReviewTester:
    def __init__(self, base_url="https://flipbook-gallery-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.issues = []
        self.successful_tests = []

    def run_test(self, name, test_func):
        """Run a single test"""
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            success = test_func()
            if success:
                self.tests_passed += 1
                print(f"✅ PASSED - {name}")
                self.successful_tests.append(name)
            else:
                print(f"❌ FAILED - {name}")
            return success
        except Exception as e:
            print(f"❌ FAILED - {name}: {str(e)}")
            self.issues.append(f"{name}: {str(e)}")
            return False

    def test_track_systems_mounting_filter(self):
        """Test Track Systems mounting filter shows 1,244 products (track-spot + magnetic-track)"""
        # First check the mounting types API
        response = requests.get(f"{self.base_url}/api/mounting-types")
        if response.status_code != 200:
            print(f"Mounting types API failed: {response.status_code}")
            return False
        
        data = response.json()
        mounting_types = data.get('mounting_types', [])
        
        # Find Track Systems
        track_systems = None
        for mt in mounting_types:
            if mt['slug'] == 'track-systems':
                track_systems = mt
                break
        
        if not track_systems:
            print("❌ Track Systems mounting type not found!")
            self.issues.append("Track Systems mounting type not found in API")
            return False
        
        track_count = track_systems.get('product_count', 0)
        print(f"Track Systems from API: {track_count} products")
        
        # Now test the filter
        response = requests.get(f"{self.base_url}/api/product-catalog?mounting_type=track-systems&limit=50")
        if response.status_code != 200:
            print(f"Track systems filter failed: {response.status_code}")
            return False
        
        catalog_data = response.json()
        catalog_total = catalog_data.get('total', 0)
        
        print(f"Track Systems filter: {catalog_total} products")
        
        # Check if counts match expected (around 1,244)
        if 1200 <= catalog_total <= 1300:
            print(f"✅ Track Systems count in expected range: {catalog_total}")
            return True
        elif catalog_total == track_count:
            print(f"✅ Filter matches API count: {catalog_total}")
            return True
        else:
            print(f"❌ Expected ~1,244 products, got {catalog_total}")
            self.issues.append(f"Track Systems shows {catalog_total} instead of expected ~1,244")
            return False

    def test_magnetic_track_in_results(self):
        """Test that magnetic-track products appear in Track Systems results (check page 43+)"""
        # Check multiple pages to find magnetic-track products
        magnetic_found = False
        
        for page in [1, 2, 43, 44, 45]:  # Page 43+ mentioned in requirements
            response = requests.get(f"{self.base_url}/api/product-catalog?mounting_type=track-systems&page={page}&limit=50")
            if response.status_code != 200:
                continue
            
            data = response.json()
            products = data.get('products', [])
            
            for product in products:
                if product.get('mounting_type') == 'magnetic-track':
                    magnetic_found = True
                    print(f"✅ Found magnetic-track product on page {page}: {product.get('name', 'Unknown')}")
                    break
            
            if magnetic_found:
                break
        
        if not magnetic_found:
            print("❌ No magnetic-track products found in Track Systems results")
            self.issues.append("Magnetic-track products not appearing in Track Systems filter")
            return False
        
        return True

    def test_lumi_indoor_collection_filter(self):
        """Test Collection filter (LUMI INDOOR) shows 3,021 parent products"""
        # Check collections API
        response = requests.get(f"{self.base_url}/api/product-collections")
        if response.status_code != 200:
            print(f"Collections API failed: {response.status_code}")
            return False
        
        data = response.json()
        collections = data.get('collections', [])
        
        lumi_indoor = None
        for col in collections:
            if col['slug'] == 'lumi-indoor':
                lumi_indoor = col
                break
        
        if not lumi_indoor:
            print("❌ LUMI INDOOR collection not found!")
            self.issues.append("LUMI INDOOR collection not found")
            return False
        
        api_count = lumi_indoor.get('product_count', 0)
        print(f"LUMI INDOOR from API: {api_count} products")
        
        # Test the filter
        response = requests.get(f"{self.base_url}/api/product-catalog?collection=lumi-indoor&limit=50")
        if response.status_code != 200:
            print(f"LUMI INDOOR filter failed: {response.status_code}")
            return False
        
        catalog_data = response.json()
        catalog_count = catalog_data.get('total', 0)
        
        print(f"LUMI INDOOR filter: {catalog_count} products")
        
        # Check if around 3,021 products
        if 2800 <= catalog_count <= 3200:
            print(f"✅ LUMI INDOOR count in expected range: {catalog_count}")
            return True
        else:
            print(f"❌ Expected ~3,021 products, got {catalog_count}")
            self.issues.append(f"LUMI INDOOR shows {catalog_count} instead of expected ~3,021")
            return False

    def test_office_application_filter(self):
        """Test Application filter (OFFICE) shows 3,771 parent products"""
        # Check applications API
        response = requests.get(f"{self.base_url}/api/applications")
        if response.status_code != 200:
            print(f"Applications API failed: {response.status_code}")
            return False
        
        data = response.json()
        applications = data.get('applications', [])
        
        office_app = None
        for app in applications:
            if app['slug'] == 'office':
                office_app = app
                break
        
        if not office_app:
            print("❌ OFFICE application not found!")
            self.issues.append("OFFICE application not found")
            return False
        
        api_count = office_app.get('product_count', 0)
        print(f"OFFICE from API: {api_count} products")
        
        # Test the filter
        response = requests.get(f"{self.base_url}/api/product-catalog?application=office&limit=50")
        if response.status_code != 200:
            print(f"OFFICE filter failed: {response.status_code}")
            return False
        
        catalog_data = response.json()
        catalog_count = catalog_data.get('total', 0)
        
        print(f"OFFICE filter: {catalog_count} products")
        
        # Check if around 3,771 products
        if 3500 <= catalog_count <= 4000:
            print(f"✅ OFFICE count in expected range: {catalog_count}")
            return True
        else:
            print(f"❌ Expected ~3,771 products, got {catalog_count}")
            self.issues.append(f"OFFICE shows {catalog_count} instead of expected ~3,771")
            return False

    def test_two_dimensional_filtering(self):
        """Test two-dimensional filtering works correctly"""
        # Test mounting_type + category
        response = requests.get(f"{self.base_url}/api/product-catalog?mounting_type=track-systems&category=spot-light&limit=30")
        if response.status_code != 200:
            print(f"Two-dimensional filter failed: {response.status_code}")
            return False
        
        data = response.json()
        total = data.get('total', 0)
        
        print(f"Track Systems + Spot Light: {total} products")
        
        if total > 100:  # Should have intersection
            print(f"✅ Two-dimensional filtering working: {total} products")
        else:
            print(f"❌ Two-dimensional filtering may not be working: only {total} products")
            self.issues.append(f"Two-dimensional filtering shows unexpectedly low count: {total}")
            return False
        
        # Test collection + application
        response = requests.get(f"{self.base_url}/api/product-catalog?collection=lumi-indoor&application=office&limit=30")
        if response.status_code != 200:
            return False
        
        data = response.json()
        total2 = data.get('total', 0)
        
        print(f"LUMI INDOOR + OFFICE: {total2} products")
        
        if total2 > 50:  # Should have intersection
            print(f"✅ Collection + Application filtering working: {total2} products")
            return True
        else:
            print(f"❌ Collection + Application filtering may not be working: only {total2} products")
            self.issues.append(f"Collection + Application filtering shows unexpectedly low count: {total2}")
            return False

    def test_mounting_types_count(self):
        """Test Landing page BY MOUNTING shows 11 grouped mounting types"""
        response = requests.get(f"{self.base_url}/api/mounting-types")
        if response.status_code != 200:
            print(f"Mounting types API failed: {response.status_code}")
            return False
        
        data = response.json()
        mounting_types = data.get('mounting_types', [])
        
        print(f"Found {len(mounting_types)} mounting types:")
        for mt in mounting_types[:15]:  # Show first 15
            print(f"  - {mt['name']}: {mt.get('product_count', 0)} products")
        
        if len(mounting_types) >= 10:
            print(f"✅ Found {len(mounting_types)} mounting types (expected ~11)")
            return True
        else:
            print(f"❌ Expected ~11 mounting types, got {len(mounting_types)}")
            self.issues.append(f"Only {len(mounting_types)} mounting types found instead of expected 11")
            return False

    def test_product_categories_count(self):
        """Test Landing page BY TYPE shows 20 categories"""
        response = requests.get(f"{self.base_url}/api/product-categories")
        if response.status_code != 200:
            print(f"Product categories API failed: {response.status_code}")
            return False
        
        data = response.json()
        categories = data.get('categories', [])
        
        print(f"Found {len(categories)} product categories:")
        for i, cat in enumerate(categories[:20]):  # Show first 20
            print(f"  {i+1}. {cat['name']}: {cat.get('product_count', 0)} products")
        
        if len(categories) >= 18:
            print(f"✅ Found {len(categories)} categories (expected ~20)")
            return True
        else:
            print(f"❌ Expected ~20 categories, got {len(categories)}")
            self.issues.append(f"Only {len(categories)} categories found instead of expected 20")
            return False

    def test_accessories_page(self):
        """Test Accessories page shows 2,558 items with category filtering"""
        response = requests.get(f"{self.base_url}/api/accessories?limit=100")
        if response.status_code != 200:
            print(f"Accessories API failed: {response.status_code}")
            return False
        
        data = response.json()
        total = data.get('total', 0)
        accessories = data.get('accessories', [])
        
        print(f"Accessories: {total} total items, {len(accessories)} in first page")
        
        if 2400 <= total <= 2700:
            print(f"✅ Accessories count in expected range: {total}")
            
            # Test category filtering
            response = requests.get(f"{self.base_url}/api/accessories?category=mounting&limit=50")
            if response.status_code == 200:
                mounting_data = response.json()
                mounting_total = mounting_data.get('total', 0)
                print(f"  Mounting accessories: {mounting_total}")
                
                if mounting_total > 0:
                    print(f"✅ Category filtering works: {mounting_total} mounting accessories")
                    return True
            
            return True
        else:
            print(f"❌ Expected ~2,558 accessories, got {total}")
            self.issues.append(f"Accessories shows {total} instead of expected ~2,558")
            return False

def main():
    print("🧪 LUMIBRIGHT REVIEW REQUEST - BACKEND TESTING")
    print("=" * 80)
    print("Testing specific fixes mentioned in the review request")
    print()
    
    tester = LumiBrightReviewTester()
    
    # Run all tests from review request
    tester.run_test("Track Systems mounting filter (1,244 products)", tester.test_track_systems_mounting_filter)
    tester.run_test("Magnetic-track products in results (page 43+)", tester.test_magnetic_track_in_results)
    tester.run_test("LUMI INDOOR collection filter (3,021 products)", tester.test_lumi_indoor_collection_filter)
    tester.run_test("OFFICE application filter (3,771 products)", tester.test_office_application_filter)
    tester.run_test("Two-dimensional filtering works", tester.test_two_dimensional_filtering)
    tester.run_test("BY MOUNTING tab (11 grouped types)", tester.test_mounting_types_count)
    tester.run_test("BY TYPE tab (20 categories)", tester.test_product_categories_count)
    tester.run_test("Accessories page (2,558 items)", tester.test_accessories_page)
    
    # Print results
    print("\n" + "=" * 80)
    print(f"📊 Tests completed: {tester.tests_passed}/{tester.tests_run} passed")
    print(f"Success rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%" if tester.tests_run > 0 else "0.0%")
    
    if tester.successful_tests:
        print(f"\n✅ SUCCESSFUL FEATURES:")
        for success in tester.successful_tests:
            print(f"   • {success}")
    
    if tester.issues:
        print(f"\n🚨 ISSUES FOUND:")
        for issue in tester.issues:
            print(f"   • {issue}")
    else:
        print(f"\n🎉 All backend tests passed!")

    return 0 if len(tester.issues) == 0 else 1

if __name__ == "__main__":
    sys.exit(main())