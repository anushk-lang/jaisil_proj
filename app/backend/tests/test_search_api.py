"""
Phase 3 Search API Tests
Tests for /api/search/* endpoints - product listing, facets, family detail, collections
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSearchProducts:
    """Tests for /api/search/products endpoint"""
    
    def test_search_products_basic(self):
        """Test basic product search returns paginated results"""
        response = requests.get(f"{BASE_URL}/api/search/products?page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert "total" in data
        assert "results" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data
        
        # Verify we have products
        assert data["total"] > 0
        assert len(data["results"]) > 0
        print(f"Total products: {data['total']}, returned: {len(data['results'])}")
    
    def test_search_products_lumi_indoor_collection(self):
        """Test filtering by lumi-indoor collection"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-indoor&page_size=5")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        
        # Verify all results are from lumi-indoor
        for product in data["results"]:
            assert product.get("primary_collection") == "lumi-indoor", f"Expected lumi-indoor, got {product.get('primary_collection')}"
        
        print(f"LUMI INDOOR products: {data['total']}")
    
    def test_search_products_lumi_outdoor_collection(self):
        """Test filtering by lumi-outdoor collection"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-outdoor&page_size=5")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        
        # Verify all results are from lumi-outdoor
        for product in data["results"]:
            assert product.get("primary_collection") == "lumi-outdoor", f"Expected lumi-outdoor, got {product.get('primary_collection')}"
        
        print(f"LUMI OUTDOOR products: {data['total']}")
    
    def test_search_products_object_class_luminaire(self):
        """Test filtering by object_class=luminaire"""
        response = requests.get(f"{BASE_URL}/api/search/products?object_class=luminaire&page_size=5")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        
        # Verify all results are luminaires
        for product in data["results"]:
            assert product.get("object_class") == "luminaire"
        
        print(f"Luminaire products: {data['total']}")
    
    def test_search_products_pagination(self):
        """Test pagination works correctly"""
        # Get page 1
        response1 = requests.get(f"{BASE_URL}/api/search/products?page=1&page_size=10")
        assert response1.status_code == 200
        data1 = response1.json()
        
        # Get page 2
        response2 = requests.get(f"{BASE_URL}/api/search/products?page=2&page_size=10")
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Verify different results
        if data1["total"] > 10:
            ids1 = [p["product_id"] for p in data1["results"]]
            ids2 = [p["product_id"] for p in data2["results"]]
            assert ids1 != ids2, "Page 1 and Page 2 should have different products"
        
        print(f"Pagination test passed. Total pages: {data1['total_pages']}")
    
    def test_search_products_response_fields(self):
        """Test that product results have required fields"""
        response = requests.get(f"{BASE_URL}/api/search/products?page_size=5")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["results"]) > 0
        
        product = data["results"][0]
        required_fields = [
            "product_id", "name", "family", "family_slug", 
            "object_class", "primary_collection", "primary_category"
        ]
        
        for field in required_fields:
            assert field in product, f"Missing required field: {field}"
        
        # Verify variant_count exists for family-first display
        assert "variant_count" in product
        print(f"Product fields verified: {list(product.keys())[:10]}...")
    
    def test_search_products_with_category_filter(self):
        """Test filtering by category"""
        response = requests.get(f"{BASE_URL}/api/search/products?category=spot-light&page_size=5")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        
        for product in data["results"]:
            assert product.get("primary_category") == "spot-light"
        
        print(f"Spot light products: {data['total']}")


class TestSearchFacets:
    """Tests for /api/search/facets endpoint"""
    
    def test_facets_basic(self):
        """Test basic facets endpoint returns facet counts"""
        response = requests.get(f"{BASE_URL}/api/search/facets")
        assert response.status_code == 200
        
        data = response.json()
        assert "total" in data
        assert "facets" in data
        
        facets = data["facets"]
        expected_facets = ["collections", "categories", "mounting_types", "ip_ratings"]
        
        for facet in expected_facets:
            assert facet in facets, f"Missing facet: {facet}"
        
        print(f"Facets returned: {list(facets.keys())}")
    
    def test_facets_with_collection_scope(self):
        """Test facets scoped to a collection"""
        response = requests.get(f"{BASE_URL}/api/search/facets?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        
        # Verify collection facet shows only lumi-indoor
        collections = data["facets"].get("collections", [])
        if collections:
            assert len(collections) == 1
            assert collections[0]["value"] == "lumi-indoor"
        
        print(f"LUMI INDOOR facets - total: {data['total']}, categories: {len(data['facets'].get('categories', []))}")
    
    def test_facets_with_object_class(self):
        """Test facets scoped to luminaire object class"""
        response = requests.get(f"{BASE_URL}/api/search/facets?object_class=luminaire")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] > 0
        
        print(f"Luminaire facets - total: {data['total']}")


class TestSearchFamily:
    """Tests for /api/search/family/{family_slug} endpoint"""
    
    def test_family_detail_reflexo(self):
        """Test family detail for REFLEXO family"""
        response = requests.get(f"{BASE_URL}/api/search/family/reflexo")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify parent product
        assert "parent" in data
        parent = data["parent"]
        assert parent["family"] == "REFLEXO"
        assert parent["family_slug"] == "reflexo"
        
        # Verify variants
        assert "variants" in data
        assert "variant_count" in data
        assert data["variant_count"] > 0
        
        # Verify attribute_options for filter selectors
        assert "attribute_options" in data
        attr_options = data["attribute_options"]
        expected_attrs = ["power", "beam_angle", "cri", "cct", "ip_rating", "body_finish"]
        for attr in expected_attrs:
            assert attr in attr_options, f"Missing attribute option: {attr}"
        
        # Verify sibling families
        assert "sibling_families" in data
        
        print(f"REFLEXO family: {data['variant_count']} variants, {len(data['sibling_families'])} siblings")
        print(f"Attribute options: power={attr_options.get('power')}, finish={attr_options.get('body_finish')}")
    
    def test_family_detail_not_found(self):
        """Test 404 for non-existent family"""
        response = requests.get(f"{BASE_URL}/api/search/family/nonexistent-family-xyz")
        assert response.status_code == 404
        
        data = response.json()
        assert "detail" in data
        print(f"404 response: {data['detail']}")
    
    def test_family_detail_variant_fields(self):
        """Test that variants have required fields for table display"""
        response = requests.get(f"{BASE_URL}/api/search/family/reflexo")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["variants"]) > 0
        
        variant = data["variants"][0]
        required_fields = [
            "product_id", "name", "family",
            "power_numeric", "cct_values", "ip_rating_normalized"
        ]
        
        for field in required_fields:
            assert field in variant, f"Variant missing field: {field}"
        
        print(f"Variant fields: {list(variant.keys())[:10]}...")


class TestSearchCollections:
    """Tests for /api/search/collections endpoint"""
    
    def test_collections_summary(self):
        """Test collections summary endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        
        data = response.json()
        assert "collections" in data
        
        collections = data["collections"]
        assert len(collections) > 0
        
        # Verify collection structure
        collection = collections[0]
        assert "slug" in collection
        assert "name" in collection
        assert "product_count" in collection
        assert "categories" in collection
        
        print(f"Collections found: {len(collections)}")
        for c in collections[:5]:
            print(f"  - {c['slug']}: {c['product_count']} products")
    
    def test_collections_includes_lumi_indoor_outdoor(self):
        """Test that lumi-indoor and lumi-outdoor are in collections"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        
        data = response.json()
        slugs = [c["slug"] for c in data["collections"]]
        
        assert "lumi-indoor" in slugs, "lumi-indoor collection missing"
        assert "lumi-outdoor" in slugs, "lumi-outdoor collection missing"
        
        print(f"All collection slugs: {slugs}")


class TestSearchStats:
    """Tests for /api/search/stats endpoint"""
    
    def test_search_stats(self):
        """Test search stats endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/stats")
        assert response.status_code == 200
        
        data = response.json()
        assert "total_indexed" in data
        assert "by_object_class" in data
        assert "by_collection" in data
        assert "filter_coverage" in data
        
        print(f"Total indexed: {data['total_indexed']}")
        print(f"By object class: {data['by_object_class']}")


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
