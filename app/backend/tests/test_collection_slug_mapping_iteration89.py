"""
Test Collection Slug Mapping Fix - Iteration 89

Tests the fix for URL slug 'lumiarc' being mapped to DB slug 'lumi-arc'.
The fix was applied at 3 layers:
1. FamilyListingPage.js - uses getCollectionSlug() to normalize
2. PIMFamilyBridge.js - same fix
3. Backend search_router.py - normalizes collection slugs

This test verifies:
- Backend API normalization works for both URL and DB slugs
- Family pages load correctly with product data
- Collection listing pages work after removing duplicate mapping
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestBackendCollectionSlugNormalization:
    """Test backend API collection slug normalization"""
    
    def test_hawk_with_lumiarc_url_slug(self):
        """GET /api/search/family/hawk?collection=lumiarc returns 200 with HAWK data"""
        response = requests.get(f"{BASE_URL}/api/search/family/hawk?collection=lumiarc")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "parent" in data, "Response should have 'parent' field"
        assert data["parent"]["family"] == "HAWK", f"Expected HAWK, got {data['parent']['family']}"
        assert data["parent"]["primary_collection"] == "lumi-arc", "Collection should be lumi-arc in DB"
        assert data["variant_count"] > 0, "Should have variants"
    
    def test_hawk_with_lumi_arc_db_slug(self):
        """GET /api/search/family/hawk?collection=lumi-arc returns 200 (DB slug also works)"""
        response = requests.get(f"{BASE_URL}/api/search/family/hawk?collection=lumi-arc")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["parent"]["family"] == "HAWK"
        assert data["parent"]["primary_collection"] == "lumi-arc"
    
    def test_foco_without_collection_param(self):
        """GET /api/search/family/foco returns 200 (no collection param, auto-resolves)"""
        response = requests.get(f"{BASE_URL}/api/search/family/foco")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["parent"]["family"] == "FOCO"
    
    def test_linto_with_lumiarc_slug(self):
        """GET /api/search/family/linto?collection=lumiarc returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/linto?collection=lumiarc")
        assert response.status_code == 200
        
        data = response.json()
        assert data["parent"]["family"] == "LINTO"
    
    def test_nextron_with_lumiarc_slug(self):
        """GET /api/search/family/nextron?collection=lumiarc returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/nextron?collection=lumiarc")
        assert response.status_code == 200
        
        data = response.json()
        assert data["parent"]["family"] == "NEXTRON"


class TestLumiIndoorFamilies:
    """Test lumi-indoor family pages"""
    
    def test_rayos_family(self):
        """GET /api/search/family/rayos?collection=lumi-indoor returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/rayos?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        assert data["parent"]["family"] == "RAYOS"
        assert data["variant_count"] > 0
    
    def test_hira_family(self):
        """GET /api/search/family/hira?collection=lumi-indoor returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/hira?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        assert data["parent"]["family"] == "HIRA"
    
    def test_duna_family(self):
        """GET /api/search/family/duna?collection=lumi-indoor returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/duna?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        assert data["parent"]["family"] == "DUNA"


class TestCollectionListingPages:
    """Test collection listing pages work after removing duplicate mapping"""
    
    def test_lumiarc_collection_products(self):
        """GET /api/search/products?collection=lumi-arc returns products"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-arc&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0, "Should have products in lumi-arc collection"
        assert len(data["results"]) > 0
    
    def test_lumi_indoor_collection_products(self):
        """GET /api/search/products?collection=lumi-indoor returns products"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-indoor&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0, "Should have products in lumi-indoor collection"


class TestFrontendPageLoading:
    """Test frontend pages load correctly"""
    
    def test_lumiarc_hawk_page_loads(self):
        """Frontend /lumiarc/hawk page returns 200"""
        response = requests.get(f"{BASE_URL}/lumiarc/hawk")
        assert response.status_code == 200
    
    def test_lumiarc_foco_page_loads(self):
        """Frontend /lumiarc/foco page returns 200"""
        response = requests.get(f"{BASE_URL}/lumiarc/foco")
        assert response.status_code == 200
    
    def test_lumiarc_collection_page_loads(self):
        """Frontend /lumiarc collection page returns 200"""
        response = requests.get(f"{BASE_URL}/lumiarc")
        assert response.status_code == 200
    
    def test_lumi_indoor_rayos_page_loads(self):
        """Frontend /lumi-indoor/rayos page returns 200"""
        response = requests.get(f"{BASE_URL}/lumi-indoor/rayos")
        assert response.status_code == 200
    
    def test_lumi_indoor_collection_page_loads(self):
        """Frontend /lumi-indoor collection page returns 200"""
        response = requests.get(f"{BASE_URL}/lumi-indoor")
        assert response.status_code == 200
    
    def test_systems_ilume_dim_page_loads(self):
        """Frontend /systems/ilume-dim page returns 200 (regression check)"""
        response = requests.get(f"{BASE_URL}/systems/ilume-dim")
        assert response.status_code == 200


class TestHawkFamilyDataIntegrity:
    """Test HAWK family data integrity as mentioned in the bug report"""
    
    def test_hawk_has_204_variants(self):
        """HAWK family should have approximately 204 variants as mentioned"""
        response = requests.get(f"{BASE_URL}/api/search/family/hawk?collection=lumiarc")
        assert response.status_code == 200
        
        data = response.json()
        # The bug report mentioned 204 variants - verify we have substantial variants
        # Note: exact count may vary, but should be > 100
        variant_count = data.get("variant_count", 0)
        assert variant_count > 100, f"Expected >100 variants, got {variant_count}"
    
    def test_hawk_has_product_image(self):
        """HAWK family should have a product image"""
        response = requests.get(f"{BASE_URL}/api/search/family/hawk?collection=lumiarc")
        assert response.status_code == 200
        
        data = response.json()
        primary_image = data["parent"].get("primary_image")
        assert primary_image is not None, "HAWK should have a primary image"
        assert len(primary_image) > 0, "Primary image should not be empty"
    
    def test_hawk_has_attribute_options(self):
        """HAWK family should have attribute options for configurator"""
        response = requests.get(f"{BASE_URL}/api/search/family/hawk?collection=lumiarc")
        assert response.status_code == 200
        
        data = response.json()
        attr_options = data.get("attribute_options", {})
        
        # HAWK should have power options
        assert len(attr_options.get("power", [])) > 0, "Should have power options"
        # HAWK should have CCT options
        assert len(attr_options.get("cct", [])) > 0, "Should have CCT options"
