"""
PIM Family Bridge API Tests
Tests the /api/search/family/{family_slug} endpoint and related product catalog endpoints
that power the PIMFamilyBridge component for clean canonical URLs.
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestPIMFamilyBridgeAPI:
    """Tests for PIM Family Bridge resolution endpoints"""
    
    def test_family_resolution_adare(self):
        """Test family resolution for adare (lumi-outdoor)"""
        response = requests.get(f"{BASE_URL}/api/search/family/adare")
        assert response.status_code == 200
        
        data = response.json()
        assert "parent" in data
        assert data["parent"]["product_id"] == "074d3238-b790-4b39-aed0-9c41d6b25471"
        assert data["parent"]["family"] == "ADARE"
        assert data["parent"]["primary_collection"] == "lumi-outdoor"
        assert data["parent"]["canonical_slug"] == "adare"
        print(f"✓ Family 'adare' resolved to product_id: {data['parent']['product_id']}")
    
    def test_family_resolution_aiken(self):
        """Test family resolution for aiken (lumi-indoor)"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken")
        assert response.status_code == 200
        
        data = response.json()
        assert "parent" in data
        assert data["parent"]["family"] == "AIKEN"
        assert data["parent"]["primary_collection"] == "lumi-indoor"
        print(f"✓ Family 'aiken' resolved to product_id: {data['parent']['product_id']}")
    
    def test_family_resolution_adler(self):
        """Test family resolution for adler (lumi-arc)"""
        response = requests.get(f"{BASE_URL}/api/search/family/adler")
        assert response.status_code == 200
        
        data = response.json()
        assert "parent" in data
        assert data["parent"]["family"] == "ADLER"
        assert data["parent"]["primary_collection"] == "lumi-arc"
        print(f"✓ Family 'adler' resolved to product_id: {data['parent']['product_id']}")
    
    def test_family_resolution_ailes(self):
        """Test family resolution for ailes (lumi-acoustic)"""
        response = requests.get(f"{BASE_URL}/api/search/family/ailes")
        assert response.status_code == 200
        
        data = response.json()
        assert "parent" in data
        assert data["parent"]["family"] == "AILES"
        assert data["parent"]["primary_collection"] == "lumi-acoustic"
        print(f"✓ Family 'ailes' resolved to product_id: {data['parent']['product_id']}")
    
    def test_family_resolution_with_collection_filter(self):
        """Test family resolution with collection query parameter"""
        response = requests.get(f"{BASE_URL}/api/search/family/adare?collection=lumi-outdoor")
        assert response.status_code == 200
        
        data = response.json()
        assert "parent" in data
        assert data["parent"]["primary_collection"] == "lumi-outdoor"
        print("✓ Family resolution with collection filter works")
    
    def test_family_not_found(self):
        """Test 404 response for non-existent family"""
        response = requests.get(f"{BASE_URL}/api/search/family/nonexistent-family")
        assert response.status_code == 404
        
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()
        print("✓ Non-existent family returns 404")
    
    def test_family_response_structure(self):
        """Test that family response contains all required fields"""
        response = requests.get(f"{BASE_URL}/api/search/family/adare")
        assert response.status_code == 200
        
        data = response.json()
        
        # Check parent structure
        parent = data["parent"]
        required_parent_fields = [
            "product_id", "base_code", "name", "family", "family_slug",
            "primary_collection", "primary_category", "canonical_slug"
        ]
        for field in required_parent_fields:
            assert field in parent, f"Missing field: {field}"
        
        # Check response structure
        assert "variants" in data
        assert "variant_count" in data
        assert "attribute_options" in data
        assert "sibling_families" in data
        
        print("✓ Family response structure is complete")


class TestProductCatalogAPI:
    """Tests for product catalog endpoint used by ProductDetailPageProfessional"""
    
    def test_product_catalog_by_id(self):
        """Test fetching product by product_id"""
        product_id = "074d3238-b790-4b39-aed0-9c41d6b25471"
        response = requests.get(f"{BASE_URL}/api/product-catalog/{product_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["product_id"] == product_id
        assert data["family"] == "ADARE"
        assert data["base_code"] == "L05006"
        print(f"✓ Product catalog endpoint returns correct product: {data['name']}")
    
    def test_product_catalog_response_structure(self):
        """Test that product catalog response has all fields needed by ProductDetailPageProfessional"""
        product_id = "074d3238-b790-4b39-aed0-9c41d6b25471"
        response = requests.get(f"{BASE_URL}/api/product-catalog/{product_id}")
        assert response.status_code == 200
        
        data = response.json()
        
        # Fields required by ProductDetailPageProfessional component
        required_fields = [
            "product_id", "name", "base_code", "family", "description",
            "primary_image", "category_slug", "collection_slug"
        ]
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        # Check for configurator options (used by bento grid)
        if "configurator" in data:
            assert "options" in data["configurator"]
        
        # Check for base_specifications (used by spec tiles)
        if "base_specifications" in data:
            assert isinstance(data["base_specifications"], dict)
        
        print("✓ Product catalog response has all required fields")


class TestPDFGenerationAPI:
    """Tests for PDF generation endpoint"""
    
    def test_general_datasheet_endpoint(self):
        """Test that general datasheet PDF endpoint returns 200"""
        product_id = "074d3238-b790-4b39-aed0-9c41d6b25471"
        response = requests.get(f"{BASE_URL}/api/products/{product_id}/general-datasheet")
        assert response.status_code == 200
        
        # Check content type is PDF
        content_type = response.headers.get("content-type", "")
        assert "pdf" in content_type.lower() or "application/octet-stream" in content_type.lower()
        
        # Check that response has content
        assert len(response.content) > 0
        print(f"✓ General datasheet PDF generated successfully ({len(response.content)} bytes)")


class TestSearchAPI:
    """Tests for search API endpoints"""
    
    def test_search_products(self):
        """Test product search endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/products?page=1&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        assert "total" in data
        assert "facets" in data
        print(f"✓ Search products returned {data['total']} total products")
    
    def test_search_with_collection_filter(self):
        """Test search with collection filter"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-outdoor&page_size=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        # Verify all results are from the correct collection
        for result in data["results"]:
            assert result["primary_collection"] == "lumi-outdoor"
        print(f"✓ Search with collection filter works ({len(data['results'])} results)")
    
    def test_search_facets(self):
        """Test facets endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/facets")
        assert response.status_code == 200
        
        data = response.json()
        assert "facets" in data
        assert "total" in data
        print(f"✓ Facets endpoint works (total: {data['total']})")


class TestHomepageAPI:
    """Tests for homepage-related endpoints"""
    
    def test_featured_families(self):
        """Test featured families endpoint for homepage"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=8")
        assert response.status_code == 200
        
        data = response.json()
        assert "families" in data
        assert len(data["families"]) <= 8
        print(f"✓ Featured families endpoint works ({len(data['families'])} families)")
    
    def test_collections_summary(self):
        """Test collections summary endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        
        data = response.json()
        assert "collections" in data
        print(f"✓ Collections summary endpoint works ({len(data['collections'])} collections)")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
