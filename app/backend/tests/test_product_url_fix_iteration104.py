"""
Test suite for Product URL Fix - Iteration 104
Tests that product URLs use base_code instead of UUIDs

Features tested:
- Article card links in multi-article families use base_code
- Variant table links in single-article families use base_code
- Backend /api/product-catalog/{id} supports base_code lookup (case-insensitive)
- No UUID patterns in any product URLs
"""

import pytest
import requests
import re
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# UUID pattern regex
UUID_PATTERN = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', re.IGNORECASE)


class TestProductCatalogBaseCodeLookup:
    """Test /api/product-catalog/{id} endpoint supports base_code lookup"""
    
    def test_lookup_by_lowercase_base_code(self):
        """Test lookup with lowercase base_code (lb4028)"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lb4028")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get("base_code") == "LB4028", f"Expected base_code LB4028, got {data.get('base_code')}"
        assert data.get("family") == "WALL", f"Expected family WALL, got {data.get('family')}"
        assert data.get("collection_slug") == "lumi-outdoor", f"Expected lumi-outdoor collection"
    
    def test_lookup_by_uppercase_base_code(self):
        """Test lookup with uppercase base_code (LB4028)"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/LB4028")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get("base_code") == "LB4028"
    
    def test_lookup_by_mixed_case_base_code(self):
        """Test lookup with mixed case base_code (Lb4028)"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/Lb4028")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get("base_code") == "LB4028"
    
    def test_lookup_hira_product(self):
        """Test lookup for HIRA family product (LBP1033)"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lbp1033")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get("base_code") == "LBP1033"
        assert data.get("family") == "HIRA"
        assert data.get("collection_slug") == "lumi-indoor"
    
    def test_lookup_aliyah_product(self):
        """Test lookup for ALIYAH family product (LB4159)"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lb4159")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get("base_code") == "LB4159"
    
    def test_lookup_rayos_product(self):
        """Test lookup for RAYOS family product (LBE2008)"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lbe2008")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get("base_code") == "LBE2008"
        assert data.get("family") == "RAYOS"
    
    def test_lookup_nonexistent_returns_404(self):
        """Test that nonexistent base_code returns 404"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/NONEXISTENT123")
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"


class TestSearchFamilyEndpoint:
    """Test /api/search/family/{family} endpoint returns clean URLs"""
    
    def test_eva_family_returns_articles(self):
        """Test EVA family returns articles with base_codes"""
        response = requests.get(f"{BASE_URL}/api/search/family/eva?collection=lumi-outdoor")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        variants = data.get("variants", [])
        
        # Check that variants have base_code
        for v in variants[:5]:
            assert "base_code" in v, f"Variant missing base_code: {v.get('product_id')}"
            assert v.get("base_code"), f"Variant has empty base_code"
            # Verify no UUID in base_code
            assert not UUID_PATTERN.match(v.get("base_code", "")), f"base_code looks like UUID: {v.get('base_code')}"
    
    def test_aliyah_family_returns_articles(self):
        """Test ALIYAH family returns articles with base_codes"""
        response = requests.get(f"{BASE_URL}/api/search/family/aliyah?collection=lumi-outdoor")
        assert response.status_code == 200
        
        data = response.json()
        variants = data.get("variants", [])
        
        for v in variants[:5]:
            assert "base_code" in v
            assert not UUID_PATTERN.match(v.get("base_code", ""))
    
    def test_hira_family_returns_variants(self):
        """Test HIRA family returns variants with base_codes"""
        response = requests.get(f"{BASE_URL}/api/search/family/hira?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        variants = data.get("variants", [])
        
        for v in variants[:5]:
            assert "base_code" in v
            assert not UUID_PATTERN.match(v.get("base_code", ""))
    
    def test_rayos_family_returns_articles(self):
        """Test RAYOS family returns articles with base_codes"""
        response = requests.get(f"{BASE_URL}/api/search/family/rayos?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        variants = data.get("variants", [])
        
        for v in variants[:5]:
            assert "base_code" in v


class TestSearchAutocomplete:
    """Test /api/search/autocomplete returns clean URLs"""
    
    def test_autocomplete_eva_returns_results(self):
        """Test autocomplete for 'eva' returns results with base_codes"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=eva&limit=10")
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        for r in results:
            # Check URL doesn't contain UUID
            url = r.get("url", "")
            assert not UUID_PATTERN.search(url), f"UUID found in autocomplete URL: {url}"
    
    def test_autocomplete_lb4028_returns_result(self):
        """Test autocomplete for 'lb4028' returns correct result"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=lb4028&limit=5")
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        # Should find LB4028
        base_codes = [r.get("base_code") for r in results]
        assert "LB4028" in base_codes, f"LB4028 not found in results: {base_codes}"
    
    def test_autocomplete_rayos_returns_results(self):
        """Test autocomplete for 'rayos' returns results"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=rayos&limit=10")
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        for r in results:
            url = r.get("url", "")
            assert not UUID_PATTERN.search(url), f"UUID found in URL: {url}"


class TestNoUUIDsInProductData:
    """Verify product data doesn't expose UUIDs in user-facing fields"""
    
    def test_product_catalog_response_structure(self):
        """Test product catalog response has clean structure"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lb4028")
        assert response.status_code == 200
        
        data = response.json()
        
        # base_code should not be a UUID
        base_code = data.get("base_code", "")
        assert not UUID_PATTERN.match(base_code), f"base_code is a UUID: {base_code}"
        
        # family should not be a UUID
        family = data.get("family", "")
        assert not UUID_PATTERN.match(family), f"family is a UUID: {family}"
        
        # collection_slug should not be a UUID
        collection = data.get("collection_slug", "")
        assert not UUID_PATTERN.match(collection), f"collection_slug is a UUID: {collection}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
