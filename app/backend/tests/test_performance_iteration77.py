"""
Iteration 77 - Performance & UX Upgrade Tests
Tests for: GZip compression, Cache headers, API endpoints
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
# For GZip testing, use internal port (Kubernetes ingress may override compression)
INTERNAL_URL = "http://localhost:8001"


class TestGZipCompression:
    """Test GZip compression middleware"""
    
    def test_gzip_compression_enabled(self):
        """GET /api/product-collections with Accept-Encoding:gzip should return compressed response"""
        # Request with gzip - use raw socket to check actual transfer size
        import subprocess
        
        # Get gzip size
        result_gzip = subprocess.run(
            ["curl", "-s", "-H", "Accept-Encoding: gzip", f"{INTERNAL_URL}/api/product-collections", "-o", "/dev/null", "-w", "%{size_download}"],
            capture_output=True, text=True
        )
        gzip_size = int(result_gzip.stdout.strip())
        
        # Get non-gzip size
        result_no_gzip = subprocess.run(
            ["curl", "-s", "-H", "Accept-Encoding: identity", f"{INTERNAL_URL}/api/product-collections", "-o", "/dev/null", "-w", "%{size_download}"],
            capture_output=True, text=True
        )
        no_gzip_size = int(result_no_gzip.stdout.strip())
        
        print(f"GZip size: {gzip_size}, No-GZip size: {no_gzip_size}")
        
        # GZip response should be smaller
        assert gzip_size < no_gzip_size, f"GZip response should be smaller: {gzip_size} < {no_gzip_size}"
        reduction = 100 - (gzip_size / no_gzip_size * 100)
        print(f"✅ GZip compression working: {reduction:.1f}% reduction")


class TestCacheHeaders:
    """Test smart cache headers middleware"""
    
    def test_product_collections_cache_header(self):
        """GET /api/product-collections should have Cache-Control header"""
        response = requests.get(f"{INTERNAL_URL}/api/product-collections")
        
        assert response.status_code == 200
        cache_control = response.headers.get("Cache-Control", "")
        
        assert "max-age" in cache_control, f"Cache-Control should contain max-age, got: {cache_control}"
        assert "600" in cache_control, f"Cache-Control should have max-age=600, got: {cache_control}"
        print(f"✅ Cache-Control header: {cache_control}")
    
    def test_product_families_cache_header(self):
        """GET /api/product-families should have Cache-Control header"""
        response = requests.get(f"{INTERNAL_URL}/api/product-families?collection=lumi-indoor")
        
        assert response.status_code == 200
        cache_control = response.headers.get("Cache-Control", "")
        
        assert "max-age" in cache_control, f"Cache-Control should contain max-age, got: {cache_control}"
        print(f"✅ Cache-Control header: {cache_control}")
    
    def test_systems_cache_header(self):
        """GET /api/systems/families should have Cache-Control header"""
        response = requests.get(f"{INTERNAL_URL}/api/systems/families")
        
        assert response.status_code == 200
        cache_control = response.headers.get("Cache-Control", "")
        
        assert "max-age" in cache_control, f"Cache-Control should contain max-age, got: {cache_control}"
        print(f"✅ Cache-Control header: {cache_control}")


class TestAPIEndpoints:
    """Test core API endpoints are working"""
    
    def test_product_collections_endpoint(self):
        """GET /api/product-collections returns valid data"""
        response = requests.get(f"{BASE_URL}/api/product-collections")
        
        assert response.status_code == 200
        data = response.json()
        
        # Response is wrapped in {"collections": [...]}
        assert "collections" in data, "Response should have 'collections' key"
        collections = data["collections"]
        assert isinstance(collections, list), "Collections should be a list"
        assert len(collections) > 0, "Should have at least one collection"
        
        # Check first collection has required fields
        first = collections[0]
        assert "slug" in first, "Collection should have slug"
        assert "name" in first, "Collection should have name"
        print(f"✅ Found {len(collections)} collections")
    
    def test_product_families_endpoint(self):
        """GET /api/product-families returns valid data"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-indoor")
        
        assert response.status_code == 200
        data = response.json()
        
        # Response is wrapped in {"families": [...]}
        assert "families" in data, "Response should have 'families' key"
        families = data["families"]
        assert isinstance(families, list), "Families should be a list"
        assert len(families) > 0, "Should have at least one family"
        
        # Check no accessory families
        family_names = [f.get("family", "").upper() for f in families]
        assert "LIGHTING ACCESSORIES" not in family_names, "Should not contain LIGHTING ACCESSORIES"
        print(f"✅ Found {len(families)} families in lumi-indoor")
    
    def test_systems_families_endpoint(self):
        """GET /api/systems/families returns valid data"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        
        assert response.status_code == 200
        data = response.json()
        
        # Response is wrapped in {"families": [...]}
        assert "families" in data, "Response should have 'families' key"
        families = data["families"]
        assert isinstance(families, list), "Families should be a list"
        print(f"✅ Found {len(families)} system families")
    
    def test_root_endpoint(self):
        """GET / returns 200"""
        response = requests.get(f"{BASE_URL}/")
        
        assert response.status_code == 200
        print("✅ Root endpoint working")


class TestBrochureRequestEndpoint:
    """Test brochure/enquiry request endpoint (used by StickyMobileCTA)"""
    
    def test_brochure_request_post(self):
        """POST /api/brochure-requests should accept enquiry data"""
        payload = {
            "brochure_id": "0",  # String instead of int
            "brochure_title": "Test Enquiry from iteration77",
            "brochure_type": "enquiry",  # Required field
            "name": "Test User",
            "email": "test@example.com",
            "company": "Test Company",
            "phone": "+1234567890",
            "message": "This is a test enquiry from automated testing"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/brochure-requests",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        # Should return 200 or 201
        if response.status_code not in [200, 201]:
            print(f"Response: {response.text}")
        assert response.status_code in [200, 201], f"Expected 200/201, got {response.status_code}"
        print("✅ Brochure request endpoint working")


class TestAuraChatEndpoint:
    """Test AURA chat endpoint"""
    
    def test_aura_chat_post(self):
        """POST /api/aura/chat should return AI response"""
        payload = {
            "message": "Hello, I need help with indoor lighting",
            "session_id": None,
            "page_context": "collections > lumi-indoor"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30  # AI responses can be slow
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert "response" in data, "Response should contain 'response' field"
        assert "session_id" in data, "Response should contain 'session_id' field"
        assert len(data["response"]) > 0, "Response should not be empty"
        print(f"✅ AURA chat working, response length: {len(data['response'])} chars")
