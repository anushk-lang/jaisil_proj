"""
Test PWA and Image CDN features for LUMIBRIGHT platform.
Tests: manifest.json, service worker, PWA icons, and /api/img endpoint.
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestPWAManifest:
    """PWA manifest.json tests"""
    
    def test_manifest_accessible(self):
        """manifest.json should be accessible at /manifest.json"""
        response = requests.get(f"{BASE_URL}/manifest.json")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: manifest.json is accessible")
    
    def test_manifest_content(self):
        """manifest.json should have correct LUMIBRIGHT content"""
        response = requests.get(f"{BASE_URL}/manifest.json")
        assert response.status_code == 200
        data = response.json()
        
        # Check name
        assert data.get("name") == "LUMIBRIGHT", f"Expected name 'LUMIBRIGHT', got {data.get('name')}"
        print(f"PASS: name = {data.get('name')}")
        
        # Check display mode
        assert data.get("display") == "standalone", f"Expected display 'standalone', got {data.get('display')}"
        print(f"PASS: display = {data.get('display')}")
        
        # Check theme_color
        assert data.get("theme_color") == "#000000", f"Expected theme_color '#000000', got {data.get('theme_color')}"
        print(f"PASS: theme_color = {data.get('theme_color')}")
        
        # Check icons exist
        icons = data.get("icons", [])
        assert len(icons) >= 2, f"Expected at least 2 icons, got {len(icons)}"
        
        icon_sizes = [icon.get("sizes") for icon in icons]
        assert "192x192" in icon_sizes, "Missing 192x192 icon"
        assert "512x512" in icon_sizes, "Missing 512x512 icon"
        print(f"PASS: icons = {icon_sizes}")


class TestPWAIcons:
    """PWA icon accessibility tests"""
    
    def test_icon_192_accessible(self):
        """192x192 PWA icon should be accessible"""
        response = requests.get(f"{BASE_URL}/pwa-icon-192.png")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert "image/png" in response.headers.get("Content-Type", ""), "Expected image/png content type"
        print("PASS: pwa-icon-192.png is accessible")
    
    def test_icon_512_accessible(self):
        """512x512 PWA icon should be accessible"""
        response = requests.get(f"{BASE_URL}/pwa-icon-512.png")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert "image/png" in response.headers.get("Content-Type", ""), "Expected image/png content type"
        print("PASS: pwa-icon-512.png is accessible")


class TestServiceWorker:
    """Service worker tests"""
    
    def test_sw_accessible(self):
        """Service worker should be accessible at /sw.js"""
        response = requests.get(f"{BASE_URL}/sw.js")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: sw.js is accessible")
    
    def test_sw_content(self):
        """Service worker should contain cache strategies"""
        response = requests.get(f"{BASE_URL}/sw.js")
        assert response.status_code == 200
        content = response.text
        
        # Check for cache version
        assert "CACHE_VERSION" in content, "Missing CACHE_VERSION"
        print("PASS: CACHE_VERSION found in sw.js")
        
        # Check for install event
        assert "install" in content, "Missing install event handler"
        print("PASS: install event handler found")
        
        # Check for fetch event
        assert "fetch" in content, "Missing fetch event handler"
        print("PASS: fetch event handler found")


class TestImageCDN:
    """Image CDN /api/img endpoint tests"""
    
    def test_img_endpoint_webp(self):
        """Image CDN should return WebP format when requested"""
        response = requests.get(
            f"{BASE_URL}/api/img",
            params={"src": "/hero-poster.jpg", "w": 800, "fmt": "webp", "q": "medium"}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert response.headers.get("Content-Type") == "image/webp", f"Expected image/webp, got {response.headers.get('Content-Type')}"
        print("PASS: /api/img returns image/webp")
    
    def test_img_endpoint_jpeg(self):
        """Image CDN should return JPEG format when requested"""
        response = requests.get(
            f"{BASE_URL}/api/img",
            params={"src": "/hero-poster.jpg", "w": 400, "fmt": "jpeg", "q": "low"}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert response.headers.get("Content-Type") == "image/jpeg", f"Expected image/jpeg, got {response.headers.get('Content-Type')}"
        print("PASS: /api/img returns image/jpeg")
    
    def test_img_endpoint_quality_levels(self):
        """Image CDN should handle different quality levels"""
        for quality in ["low", "medium", "high"]:
            response = requests.get(
                f"{BASE_URL}/api/img",
                params={"src": "/hero-poster.jpg", "w": 400, "fmt": "webp", "q": quality}
            )
            assert response.status_code == 200, f"Quality '{quality}' failed with {response.status_code}"
            print(f"PASS: quality={quality} works")
    
    def test_img_endpoint_missing_image(self):
        """Image CDN should return 404 for missing images"""
        response = requests.get(
            f"{BASE_URL}/api/img",
            params={"src": "/nonexistent-image-12345.jpg", "w": 400, "fmt": "webp", "q": "medium"}
        )
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print("PASS: /api/img returns 404 for missing images")
    
    def test_img_endpoint_cache_header(self):
        """Image CDN should return X-Image-Cache header"""
        response = requests.get(
            f"{BASE_URL}/api/img",
            params={"src": "/hero-poster.jpg", "w": 600, "fmt": "webp", "q": "medium"}
        )
        assert response.status_code == 200
        # X-Image-Cache should be HIT or MISS
        cache_header = response.headers.get("X-Image-Cache")
        assert cache_header in ["HIT", "MISS"], f"Expected X-Image-Cache HIT or MISS, got {cache_header}"
        print(f"PASS: X-Image-Cache = {cache_header}")
    
    def test_img_endpoint_resize(self):
        """Image CDN should resize images based on width parameter"""
        # Get two different sizes
        response_small = requests.get(
            f"{BASE_URL}/api/img",
            params={"src": "/hero-poster.jpg", "w": 200, "fmt": "webp", "q": "medium"}
        )
        response_large = requests.get(
            f"{BASE_URL}/api/img",
            params={"src": "/hero-poster.jpg", "w": 800, "fmt": "webp", "q": "medium"}
        )
        
        assert response_small.status_code == 200
        assert response_large.status_code == 200
        
        # Smaller width should result in smaller file size
        small_size = len(response_small.content)
        large_size = len(response_large.content)
        assert small_size < large_size, f"Expected small ({small_size}) < large ({large_size})"
        print(f"PASS: Resize works - w=200: {small_size} bytes, w=800: {large_size} bytes")


class TestHomepageIntegration:
    """Test homepage loads and uses optimized images"""
    
    def test_homepage_loads(self):
        """Homepage should load successfully"""
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: Homepage loads")
    
    def test_homepage_has_manifest_link(self):
        """Homepage should have manifest link in HTML"""
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200
        assert 'rel="manifest"' in response.text or "rel='manifest'" in response.text, "Missing manifest link"
        print("PASS: Homepage has manifest link")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
