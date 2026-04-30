"""
Test Ghost Category Fix - Iteration 93
Verifies that collection detail endpoint no longer shows ghost categories
that return 0 results when clicked.

Root cause: Previously, category/mounting/application breakdowns were sourced
from `products` collection (which has children tagged with different collection_slugs),
while search API uses `search_documents` (parent-level data only).

Fix: Changed to use `search_documents` for category/mounting/application breakdowns.
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestGhostCategoryFix:
    """Verify ghost categories no longer appear in collection detail endpoints"""
    
    def test_lumi_indoor_no_linear_system(self):
        """lumi-indoor should NOT have 'linear-system' category (ghost)"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        categories = [c['slug'] for c in data.get('categories', [])]
        assert 'linear-system' not in categories, f"Ghost category 'linear-system' found in lumi-indoor: {categories}"
    
    def test_lumi_indoor_no_magnetic_track(self):
        """lumi-indoor should NOT have 'magnetic-track' category (ghost)"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        categories = [c['slug'] for c in data.get('categories', [])]
        assert 'magnetic-track' not in categories, f"Ghost category 'magnetic-track' found in lumi-indoor: {categories}"
    
    def test_lumi_arc_no_spot_light(self):
        """lumi-arc should NOT have 'spot-light' category (ghost)"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-arc")
        assert response.status_code == 200
        data = response.json()
        categories = [c['slug'] for c in data.get('categories', [])]
        assert 'spot-light' not in categories, f"Ghost category 'spot-light' found in lumi-arc: {categories}"
    
    def test_lumi_arc_no_light_fixture(self):
        """lumi-arc should NOT have 'light-fixture' category (ghost)"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-arc")
        assert response.status_code == 200
        data = response.json()
        categories = [c['slug'] for c in data.get('categories', [])]
        assert 'light-fixture' not in categories, f"Ghost category 'light-fixture' found in lumi-arc: {categories}"
    
    def test_lumi_flex_no_ghost_categories(self):
        """lumi-flex should NOT have 'unknown', 'accessory', 'wall-washer', 'aluminum-profile' (ghosts)"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex")
        assert response.status_code == 200
        data = response.json()
        categories = [c['slug'] for c in data.get('categories', [])]
        ghost_cats = ['unknown', 'accessory', 'wall-washer', 'aluminum-profile']
        for ghost in ghost_cats:
            assert ghost not in categories, f"Ghost category '{ghost}' found in lumi-flex: {categories}"


class TestCategoriesReturnResults:
    """Verify all listed categories return actual search results (> 0 families)"""
    
    def test_lumi_indoor_categories_have_results(self):
        """All lumi-indoor categories should return > 0 families when searched"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        categories = data.get('categories', [])
        
        # Test first 5 categories
        for cat in categories[:5]:
            search_resp = requests.get(
                f"{BASE_URL}/api/search/products",
                params={'collection': 'lumi-indoor', 'category': cat['slug'], 'group_by': 'family', 'page_size': 1}
            )
            assert search_resp.status_code == 200
            search_data = search_resp.json()
            assert search_data.get('total', 0) > 0, f"Category '{cat['slug']}' returns 0 results"
    
    def test_lumi_outdoor_categories_have_results(self):
        """All lumi-outdoor categories should return > 0 families when searched"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-outdoor")
        assert response.status_code == 200
        data = response.json()
        categories = data.get('categories', [])
        
        # Test first 5 categories
        for cat in categories[:5]:
            search_resp = requests.get(
                f"{BASE_URL}/api/search/products",
                params={'collection': 'lumi-outdoor', 'category': cat['slug'], 'group_by': 'family', 'page_size': 1}
            )
            assert search_resp.status_code == 200
            search_data = search_resp.json()
            assert search_data.get('total', 0) > 0, f"Category '{cat['slug']}' returns 0 results"
    
    def test_lumi_arc_categories_have_results(self):
        """All lumi-arc categories should return > 0 families when searched"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-arc")
        assert response.status_code == 200
        data = response.json()
        categories = data.get('categories', [])
        
        for cat in categories:
            search_resp = requests.get(
                f"{BASE_URL}/api/search/products",
                params={'collection': 'lumi-arc', 'category': cat['slug'], 'group_by': 'family', 'page_size': 1}
            )
            assert search_resp.status_code == 200
            search_data = search_resp.json()
            assert search_data.get('total', 0) > 0, f"Category '{cat['slug']}' returns 0 results"
    
    def test_lumi_flex_categories_have_results(self):
        """All lumi-flex categories should return > 0 families when searched"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex")
        assert response.status_code == 200
        data = response.json()
        categories = data.get('categories', [])
        
        for cat in categories:
            search_resp = requests.get(
                f"{BASE_URL}/api/search/products",
                params={'collection': 'lumi-flex', 'category': cat['slug'], 'group_by': 'family', 'page_size': 1}
            )
            assert search_resp.status_code == 200
            search_data = search_resp.json()
            assert search_data.get('total', 0) > 0, f"Category '{cat['slug']}' returns 0 results"


class TestSpecializedEndpoints:
    """Verify specialized tronix and flex category endpoints still work"""
    
    def test_tronix_categories_endpoint(self):
        """Tronix categories endpoint should return categories with product counts"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-tronix/tronix-categories")
        assert response.status_code == 200
        data = response.json()
        categories = data.get('categories', [])
        assert len(categories) > 0, "No tronix categories returned"
        
        # Verify structure
        for cat in categories:
            assert 'slug' in cat
            assert 'name' in cat
            assert 'product_count' in cat
            assert cat['product_count'] >= 0
    
    def test_flex_categories_endpoint(self):
        """Flex categories endpoint should return categories with product counts"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex/flex-categories")
        assert response.status_code == 200
        data = response.json()
        categories = data.get('categories', [])
        assert len(categories) > 0, "No flex categories returned"
        
        # Verify structure
        for cat in categories:
            assert 'slug' in cat
            assert 'name' in cat
            assert 'product_count' in cat


class TestMountingAndApplicationBreakdowns:
    """Verify mounting types and applications also work correctly"""
    
    def test_lumi_indoor_mounting_types_have_results(self):
        """All lumi-indoor mounting types should return > 0 families when searched"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        mounting_types = data.get('mounting_types', [])
        
        # Test first 3 mounting types
        for mt in mounting_types[:3]:
            search_resp = requests.get(
                f"{BASE_URL}/api/search/products",
                params={'collection': 'lumi-indoor', 'mounting_type': mt['slug'], 'group_by': 'family', 'page_size': 1}
            )
            assert search_resp.status_code == 200
            search_data = search_resp.json()
            assert search_data.get('total', 0) > 0, f"Mounting type '{mt['slug']}' returns 0 results"
    
    def test_lumi_indoor_applications_have_results(self):
        """All lumi-indoor applications should return > 0 families when searched"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        applications = data.get('applications', [])
        
        # Test first 3 applications
        for app in applications[:3]:
            search_resp = requests.get(
                f"{BASE_URL}/api/search/products",
                params={'collection': 'lumi-indoor', 'application': app['slug'], 'group_by': 'family', 'page_size': 1}
            )
            assert search_resp.status_code == 200
            search_data = search_resp.json()
            assert search_data.get('total', 0) > 0, f"Application '{app['slug']}' returns 0 results"


class TestRegressionHomepage:
    """Regression test - homepage should still load"""
    
    def test_homepage_collections_load(self):
        """Homepage collections endpoint should return data"""
        response = requests.get(f"{BASE_URL}/api/product-collections")
        assert response.status_code == 200
        data = response.json()
        collections = data.get('collections', [])
        assert len(collections) > 0, "No collections returned"
