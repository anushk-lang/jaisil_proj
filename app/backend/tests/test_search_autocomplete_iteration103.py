"""
Test suite for Search Autocomplete Feature - Iteration 103
Tests the /api/search/autocomplete endpoint and related search functionality
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestSearchAutocomplete:
    """Tests for /api/search/autocomplete endpoint"""
    
    def test_autocomplete_with_base_code_lb2054(self):
        """Test autocomplete returns INDUE family for LB2054 base code"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=LB2054&limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        assert "query" in data
        assert data["query"] == "LB2054"
        assert len(data["results"]) >= 1
        
        # Verify first result is INDUE family
        first_result = data["results"][0]
        assert first_result["family"].upper() == "INDUE"
        assert first_result["base_code"] == "LB2054"
        assert "primary_image" in first_result
        assert "url" in first_result
        assert first_result["url"].startswith("/")
    
    def test_autocomplete_with_family_name_halcon(self):
        """Test autocomplete returns multiple HALCON family results"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=halcon&limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["results"]) == 8  # Should return 8 results (limit)
        
        # All results should be HALCON family
        for result in data["results"]:
            assert result["family"].upper() == "HALCON"
            assert "url" in result
            assert "primary_image" in result
    
    def test_autocomplete_with_spot_keyword(self):
        """Test autocomplete returns SPOT family results"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=spot&limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["results"]) >= 1
        
        # Results should include SPOT family
        spot_results = [r for r in data["results"] if r["family"].upper() == "SPOT"]
        assert len(spot_results) >= 1
    
    def test_autocomplete_case_insensitive(self):
        """Test autocomplete is case-insensitive"""
        # Test lowercase
        response_lower = requests.get(f"{BASE_URL}/api/search/autocomplete?q=lb2054&limit=8")
        assert response_lower.status_code == 200
        data_lower = response_lower.json()
        
        # Test uppercase
        response_upper = requests.get(f"{BASE_URL}/api/search/autocomplete?q=LB2054&limit=8")
        assert response_upper.status_code == 200
        data_upper = response_upper.json()
        
        # Both should return same results
        assert len(data_lower["results"]) == len(data_upper["results"])
        if len(data_lower["results"]) > 0:
            assert data_lower["results"][0]["base_code"] == data_upper["results"][0]["base_code"]
    
    def test_autocomplete_short_query_returns_empty(self):
        """Test autocomplete with less than 2 chars returns empty results"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=a&limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert data["results"] == []
        assert data["query"] == "a"
    
    def test_autocomplete_empty_query_returns_empty(self):
        """Test autocomplete with empty query returns empty results"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=&limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert data["results"] == []
    
    def test_autocomplete_result_structure(self):
        """Test autocomplete result has all required fields"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=LB2054&limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["results"]) >= 1
        
        result = data["results"][0]
        # Required fields
        assert "product_id" in result
        assert "base_code" in result
        assert "family" in result
        assert "family_slug" in result
        assert "primary_collection" in result
        assert "url" in result
        
        # URL should be properly formatted
        assert result["url"].startswith("/")
        assert "/" in result["url"][1:]  # Should have collection/slug format
    
    def test_autocomplete_limit_parameter(self):
        """Test autocomplete respects limit parameter"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=halcon&limit=3")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["results"]) <= 3


class TestCatalogSearchIntegration:
    """Tests for catalog page search integration"""
    
    def test_catalog_search_with_query_param(self):
        """Test catalog search API with q parameter"""
        response = requests.get(f"{BASE_URL}/api/search/products?q=LB2054&group_by=family")
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        assert "total" in data
        assert data["total"] >= 1
    
    def test_catalog_search_halcon_returns_results(self):
        """Test catalog search for halcon returns grouped results"""
        response = requests.get(f"{BASE_URL}/api/search/products?q=halcon&group_by=family")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] >= 1
        
        # Results should be grouped by family
        if data.get("grouped"):
            for result in data["results"]:
                assert "family" in result
                assert "variant_count" in result
    
    def test_catalog_search_empty_query(self):
        """Test catalog search without query returns all products"""
        response = requests.get(f"{BASE_URL}/api/search/products?group_by=family&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        assert len(data["results"]) <= 10


class TestSearchEndpointHealth:
    """Basic health checks for search endpoints"""
    
    def test_autocomplete_endpoint_exists(self):
        """Test autocomplete endpoint is accessible"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=test")
        assert response.status_code == 200
    
    def test_search_products_endpoint_exists(self):
        """Test search products endpoint is accessible"""
        response = requests.get(f"{BASE_URL}/api/search/products")
        assert response.status_code == 200
    
    def test_search_facets_endpoint_exists(self):
        """Test search facets endpoint is accessible"""
        response = requests.get(f"{BASE_URL}/api/search/facets")
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
