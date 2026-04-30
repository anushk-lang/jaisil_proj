"""
Test suite for Iteration 79 - Search Debouncing & Filter Optimization
Tests backend APIs used by the debounced search and filter features.
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestSearchProductsAPI:
    """Tests for /api/search/products endpoint used by ProductListingShell"""
    
    def test_search_products_with_collection_filter(self):
        """Test product search with collection=lumi-indoor filter"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "page": 1,
                "page_size": 24,
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "total" in data
        assert "results" in data
        assert "page" in data
        assert "page_size" in data
        
        # Verify we get results
        assert data["total"] > 0
        assert len(data["results"]) > 0
        
        # Verify result structure
        first_result = data["results"][0]
        assert "family" in first_result
        assert "primary_collection" in first_result
        print(f"Search returned {data['total']} total products, {len(data['results'])} on page 1")
    
    def test_search_products_with_query(self):
        """Test product search with text query (simulates debounced search)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "q": "spot",
                "page": 1,
                "page_size": 24,
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "total" in data
        assert "results" in data
        print(f"Search for 'spot' returned {data['total']} products")
    
    def test_search_products_pagination(self):
        """Test pagination works correctly"""
        # Get page 1
        response1 = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "page": 1,
                "page_size": 10,
                "group_by": "family"
            }
        )
        assert response1.status_code == 200
        data1 = response1.json()
        
        # Get page 2
        response2 = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "page": 2,
                "page_size": 10,
                "group_by": "family"
            }
        )
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Verify different results on different pages
        if data1["total"] > 10:
            assert data1["results"][0]["family"] != data2["results"][0]["family"]
            print("Pagination working - different results on page 1 and 2")


class TestProductFamiliesAPI:
    """Tests for /api/product-families endpoint"""
    
    def test_get_families_for_collection(self):
        """Test getting product families for lumi-indoor collection"""
        response = requests.get(
            f"{BASE_URL}/api/product-families",
            params={"collection": "lumi-indoor"}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "families" in data
        assert len(data["families"]) > 0
        
        # Verify family structure
        first_family = data["families"][0]
        assert "family" in first_family or "name" in first_family
        assert "product_count" in first_family or "total_products" in first_family
        
        print(f"Found {len(data['families'])} families for lumi-indoor")
    
    def test_families_have_required_fields(self):
        """Test that family objects have required fields"""
        response = requests.get(
            f"{BASE_URL}/api/product-families",
            params={"collection": "lumi-indoor"}
        )
        assert response.status_code == 200
        data = response.json()
        
        for family in data["families"][:5]:  # Check first 5
            # Should have name/family identifier
            assert "family" in family or "name" in family
            # Should have product count
            assert "product_count" in family or "total_products" in family


class TestSystemsFamiliesAPI:
    """Tests for /api/systems/families endpoint used by SystemsLanding"""
    
    def test_get_systems_families(self):
        """Test getting system families for MAGNETIC LIGHT category"""
        response = requests.get(
            f"{BASE_URL}/api/systems/families",
            params={"category": "MAGNETIC LIGHT"}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "families" in data
        assert len(data["families"]) > 0
        
        # Verify family structure
        first_family = data["families"][0]
        assert "family_name" in first_family
        assert "counts" in first_family
        
        # Verify counts structure
        counts = first_family["counts"]
        assert "fixtures" in counts
        assert "tracks" in counts
        
        print(f"Found {len(data['families'])} system families")
    
    def test_systems_family_has_hero_image(self):
        """Test that system families have hero images"""
        response = requests.get(
            f"{BASE_URL}/api/systems/families",
            params={"category": "MAGNETIC LIGHT"}
        )
        assert response.status_code == 200
        data = response.json()
        
        # At least some families should have hero images
        families_with_images = [f for f in data["families"] if f.get("hero_image")]
        assert len(families_with_images) > 0
        print(f"{len(families_with_images)} of {len(data['families'])} families have hero images")


class TestSearchFacetsAPI:
    """Tests for /api/search/facets endpoint used by FacetSidebar"""
    
    def test_get_facets_for_collection(self):
        """Test getting facets for lumi-indoor collection"""
        response = requests.get(
            f"{BASE_URL}/api/search/facets",
            params={
                "collection": "lumi-indoor",
                "object_class": "luminaire"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "facets" in data
        facets = data["facets"]
        
        # Should have mounting_types and categories
        print(f"Available facets: {list(facets.keys())}")
        
        # Verify at least some facets exist
        assert len(facets) > 0
    
    def test_facets_have_counts(self):
        """Test that facet values have counts"""
        response = requests.get(
            f"{BASE_URL}/api/search/facets",
            params={
                "collection": "lumi-indoor",
                "object_class": "luminaire"
            }
        )
        assert response.status_code == 200
        data = response.json()
        facets = data["facets"]
        
        # Check mounting_types if present
        if "mounting_types" in facets and len(facets["mounting_types"]) > 0:
            first_mt = facets["mounting_types"][0]
            assert "value" in first_mt
            assert "count" in first_mt
            print(f"First mounting type: {first_mt['value']} ({first_mt['count']} products)")


class TestAPIHealthAndPerformance:
    """Basic health and performance tests"""
    
    def test_api_root_health(self):
        """Test API root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
    
    def test_search_response_time(self):
        """Test that search API responds within reasonable time"""
        import time
        
        start = time.time()
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "page": 1,
                "page_size": 24,
                "group_by": "family"
            }
        )
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 5.0  # Should respond within 5 seconds
        print(f"Search API response time: {elapsed:.2f}s")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
