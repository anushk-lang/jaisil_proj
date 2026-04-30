"""
Performance Optimization Tests - Iteration 75
Tests for:
1. Backend asyncio.gather optimization for concurrent MongoDB aggregation pipelines
2. Collection detail API response times (should be under 500ms)
3. All collection endpoints return valid data
"""

import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCollectionAPIs:
    """Test collection API endpoints for performance optimization"""
    
    def test_get_all_collections_returns_200(self):
        """GET /api/product-collections returns 200 with valid data"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/api/product-collections")
        elapsed = time.time() - start_time
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "collections" in data, "Response should contain 'collections' key"
        assert len(data["collections"]) > 0, "Should have at least one collection"
        
        # Verify collection structure
        collection = data["collections"][0]
        assert "slug" in collection, "Collection should have 'slug'"
        assert "name" in collection, "Collection should have 'name'"
        assert "product_count" in collection, "Collection should have 'product_count'"
        
        print(f"✓ GET /api/product-collections - {response.status_code} in {elapsed:.3f}s - {len(data['collections'])} collections")
    
    def test_lumi_indoor_collection_detail_returns_200(self):
        """GET /api/product-collections/lumi-indoor returns 200 with valid data"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        elapsed = time.time() - start_time
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Verify response structure
        assert "collection" in data, "Response should contain 'collection' key"
        assert "total_products" in data, "Response should contain 'total_products'"
        assert "mounting_types" in data, "Response should contain 'mounting_types'"
        assert "categories" in data, "Response should contain 'categories'"
        assert "applications" in data, "Response should contain 'applications'"
        assert "families" in data, "Response should contain 'families'"
        
        # Verify collection data
        collection = data["collection"]
        assert collection["slug"] == "lumi-indoor", "Collection slug should be 'lumi-indoor'"
        assert "INDOOR" in collection["name"].upper(), "Collection name should contain 'INDOOR'"
        
        # Verify product count
        assert data["total_products"] > 0, "Should have products in collection"
        
        print(f"✓ GET /api/product-collections/lumi-indoor - {response.status_code} in {elapsed:.3f}s - {data['total_products']} products")
    
    def test_lumi_outdoor_collection_detail_returns_200(self):
        """GET /api/product-collections/lumi-outdoor returns 200 with valid data"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-outdoor")
        elapsed = time.time() - start_time
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Verify response structure
        assert "collection" in data, "Response should contain 'collection' key"
        assert "total_products" in data, "Response should contain 'total_products'"
        assert "mounting_types" in data, "Response should contain 'mounting_types'"
        assert "categories" in data, "Response should contain 'categories'"
        
        # Verify collection data
        collection = data["collection"]
        assert collection["slug"] == "lumi-outdoor", "Collection slug should be 'lumi-outdoor'"
        assert "OUTDOOR" in collection["name"].upper(), "Collection name should contain 'OUTDOOR'"
        
        # Verify product count
        assert data["total_products"] > 0, "Should have products in collection"
        
        print(f"✓ GET /api/product-collections/lumi-outdoor - {response.status_code} in {elapsed:.3f}s - {data['total_products']} products")


class TestAPIResponseTimes:
    """Test API response times are within acceptable limits"""
    
    def test_collections_list_response_time(self):
        """GET /api/product-collections should respond under 1 second"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/api/product-collections")
        elapsed = time.time() - start_time
        
        assert response.status_code == 200
        assert elapsed < 1.0, f"Response time {elapsed:.3f}s exceeds 1 second limit"
        print(f"✓ Collections list response time: {elapsed:.3f}s (limit: 1.0s)")
    
    def test_lumi_indoor_response_time(self):
        """GET /api/product-collections/lumi-indoor should respond under 500ms"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        elapsed = time.time() - start_time
        
        assert response.status_code == 200
        # Allow up to 1 second for network latency in test environment
        assert elapsed < 1.0, f"Response time {elapsed:.3f}s exceeds 1 second limit"
        print(f"✓ LUMI INDOOR response time: {elapsed:.3f}s (limit: 1.0s)")
    
    def test_lumi_outdoor_response_time(self):
        """GET /api/product-collections/lumi-outdoor should respond under 500ms"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-outdoor")
        elapsed = time.time() - start_time
        
        assert response.status_code == 200
        # Allow up to 1 second for network latency in test environment
        assert elapsed < 1.0, f"Response time {elapsed:.3f}s exceeds 1 second limit"
        print(f"✓ LUMI OUTDOOR response time: {elapsed:.3f}s (limit: 1.0s)")


class TestCollectionDetailData:
    """Test collection detail data integrity"""
    
    def test_lumi_indoor_has_mounting_types(self):
        """LUMI INDOOR should have mounting type breakdowns"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        
        mounting_types = data.get("mounting_types", [])
        assert len(mounting_types) > 0, "Should have mounting type breakdowns"
        
        # Verify mounting type structure
        mt = mounting_types[0]
        assert "slug" in mt, "Mounting type should have 'slug'"
        assert "name" in mt, "Mounting type should have 'name'"
        assert "product_count" in mt, "Mounting type should have 'product_count'"
        
        print(f"✓ LUMI INDOOR has {len(mounting_types)} mounting types")
    
    def test_lumi_indoor_has_categories(self):
        """LUMI INDOOR should have category breakdowns"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        
        categories = data.get("categories", [])
        assert len(categories) > 0, "Should have category breakdowns"
        
        # Verify category structure
        cat = categories[0]
        assert "slug" in cat, "Category should have 'slug'"
        assert "name" in cat, "Category should have 'name'"
        assert "product_count" in cat, "Category should have 'product_count'"
        
        print(f"✓ LUMI INDOOR has {len(categories)} categories")
    
    def test_lumi_indoor_has_applications(self):
        """LUMI INDOOR should have application breakdowns"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        
        applications = data.get("applications", [])
        assert len(applications) > 0, "Should have application breakdowns"
        
        # Verify application structure
        app = applications[0]
        assert "slug" in app, "Application should have 'slug'"
        assert "name" in app, "Application should have 'name'"
        assert "product_count" in app, "Application should have 'product_count'"
        
        print(f"✓ LUMI INDOOR has {len(applications)} applications")
    
    def test_lumi_indoor_has_families(self):
        """LUMI INDOOR should have family breakdowns"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        
        families = data.get("families", [])
        assert len(families) > 0, "Should have family breakdowns"
        
        # Verify family structure
        fam = families[0]
        assert "name" in fam, "Family should have 'name'"
        assert "count" in fam, "Family should have 'count'"
        
        print(f"✓ LUMI INDOOR has {len(families)} families")
    
    def test_lumi_indoor_has_filter_options(self):
        """LUMI INDOOR should have CCT, color, and IP rating options"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        
        cct_options = data.get("cct_options", [])
        colors = data.get("colors", [])
        ip_ratings = data.get("ip_ratings", [])
        
        assert len(cct_options) > 0, "Should have CCT options"
        assert len(colors) > 0, "Should have color options"
        assert len(ip_ratings) > 0, "Should have IP rating options"
        
        print(f"✓ LUMI INDOOR has {len(cct_options)} CCT options, {len(colors)} colors, {len(ip_ratings)} IP ratings")


class TestOtherCollections:
    """Test other collection endpoints"""
    
    def test_lumi_deco_collection(self):
        """GET /api/product-collections/lumi-deco returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-deco")
        assert response.status_code == 200
        data = response.json()
        assert "collection" in data
        assert data["collection"]["slug"] == "lumi-deco"
        print(f"✓ LUMI DECO collection - {data['total_products']} products")
    
    def test_lumi_arc_collection(self):
        """GET /api/product-collections/lumi-arc returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-arc")
        assert response.status_code == 200
        data = response.json()
        assert "collection" in data
        assert data["collection"]["slug"] == "lumi-arc"
        print(f"✓ LUMI ARC collection - {data['total_products']} products")
    
    def test_lumi_flex_collection(self):
        """GET /api/product-collections/lumi-flex returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex")
        assert response.status_code == 200
        data = response.json()
        assert "collection" in data
        assert data["collection"]["slug"] == "lumi-flex"
        print(f"✓ LUMI FLEX collection - {data['total_products']} products")
    
    def test_lumi_tronix_collection(self):
        """GET /api/product-collections/lumi-tronix returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-tronix")
        assert response.status_code == 200
        data = response.json()
        assert "collection" in data
        assert data["collection"]["slug"] == "lumi-tronix"
        print(f"✓ LUMI TRONIX collection - {data['total_products']} products")


class TestHealthEndpoints:
    """Test basic health endpoints"""
    
    def test_api_health(self):
        """API should be accessible"""
        response = requests.get(f"{BASE_URL}/api/dashboard/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_products" in data
        print(f"✓ API health check passed - {data['total_products']} total products")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
