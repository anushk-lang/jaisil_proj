"""
Test ESPADA product family extraction and search API integration.
Tests for iteration 131 - ESPADA catalogue extraction.
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestESPADASearchAPI:
    """Test ESPADA products via search API"""
    
    def test_search_espada_returns_193_products(self):
        """Verify search API returns exactly 193 ESPADA products"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 200})
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 193, f"Expected 193 ESPADA products, got {data['total']}"
        print(f"PASS: Search returns {data['total']} ESPADA products")
    
    def test_espada_article_codes_range(self):
        """Verify article codes range from LBTS301 to LBTS493"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 200})
        assert response.status_code == 200
        data = response.json()
        codes = sorted([r.get("base_code", "") for r in data.get("results", [])])
        assert codes[0] == "LBTS301", f"First code should be LBTS301, got {codes[0]}"
        assert codes[-1] == "LBTS493", f"Last code should be LBTS493, got {codes[-1]}"
        print(f"PASS: Article codes range from {codes[0]} to {codes[-1]}")
    
    def test_espada_has_jewellery_display_application(self):
        """Verify ESPADA products are tagged with jewellery-display application"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 10})
        assert response.status_code == 200
        data = response.json()
        results = data.get("results", [])
        assert len(results) > 0, "No ESPADA products returned"
        for r in results:
            apps = r.get("application_slugs", [])
            assert "jewellery-display" in apps, f"Product {r.get('base_code')} missing jewellery-display application"
        print("PASS: ESPADA products have jewellery-display application")
    
    def test_espada_in_lumi_indoor_collection(self):
        """Verify ESPADA products are in lumi-indoor collection"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 10})
        assert response.status_code == 200
        data = response.json()
        results = data.get("results", [])
        for r in results:
            collection = r.get("primary_collection", "")
            assert collection == "lumi-indoor", f"Product {r.get('base_code')} in wrong collection: {collection}"
        print("PASS: ESPADA products are in lumi-indoor collection")
    
    def test_espada_has_multiple_sub_types(self):
        """Verify ESPADA products span multiple sub-types/categories"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 200})
        assert response.status_code == 200
        data = response.json()
        categories = set(r.get("primary_category", "") for r in data.get("results", []))
        expected_categories = {"panel-light", "down-light", "linear-light", "spot-light", "magnetic-light", "ceiling-recessed-light"}
        assert len(categories) >= 5, f"Expected at least 5 categories, got {len(categories)}: {categories}"
        print(f"PASS: ESPADA spans {len(categories)} categories: {categories}")


class TestESPADAFamilyAPI:
    """Test ESPADA family detail API"""
    
    def test_family_api_returns_espada(self):
        """Verify family API returns ESPADA data"""
        response = requests.get(f"{BASE_URL}/api/search/family/espada", params={"collection": "lumi-indoor"})
        assert response.status_code == 200
        data = response.json()
        assert "parent" in data, "Missing parent in response"
        assert data["parent"]["family"] == "ESPADA", f"Wrong family: {data['parent']['family']}"
        print("PASS: Family API returns ESPADA data")
    
    def test_family_api_returns_193_variants(self):
        """Verify family API returns all 193 variants"""
        response = requests.get(f"{BASE_URL}/api/search/family/espada", params={"collection": "lumi-indoor"})
        assert response.status_code == 200
        data = response.json()
        variant_count = data.get("variant_count", 0)
        assert variant_count == 193, f"Expected 193 variants, got {variant_count}"
        print(f"PASS: Family API returns {variant_count} variants")
    
    def test_family_api_multi_article_flag(self):
        """Verify ESPADA is marked as multi-article family"""
        response = requests.get(f"{BASE_URL}/api/search/family/espada", params={"collection": "lumi-indoor"})
        assert response.status_code == 200
        data = response.json()
        assert data.get("multi_article_family") == True, "ESPADA should be multi-article family"
        assert data.get("article_count") == 193, f"Expected 193 articles, got {data.get('article_count')}"
        print("PASS: ESPADA is multi-article family with 193 articles")
    
    def test_family_api_has_parent_with_specs(self):
        """Verify parent product has specs (wattage, CRI, etc.)"""
        response = requests.get(f"{BASE_URL}/api/search/family/espada", params={"collection": "lumi-indoor"})
        assert response.status_code == 200
        data = response.json()
        parent = data.get("parent", {})
        # Check parent has some specs
        assert parent.get("power_numeric") is not None or parent.get("cri_numeric") is not None, "Parent missing specs"
        print(f"PASS: Parent has specs - Power: {parent.get('power_numeric')}W, CRI: {parent.get('cri_numeric')}")


class TestESPADAProductImages:
    """Test ESPADA product images"""
    
    def test_espada_products_have_images(self):
        """Verify ESPADA products have image paths"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 50})
        assert response.status_code == 200
        data = response.json()
        results = data.get("results", [])
        products_with_images = [r for r in results if r.get("primary_image")]
        assert len(products_with_images) == len(results), f"Some products missing images: {len(products_with_images)}/{len(results)}"
        print(f"PASS: All {len(results)} products have image paths")
    
    def test_espada_image_paths_format(self):
        """Verify image paths follow expected format"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "espada", "page_size": 10})
        assert response.status_code == 200
        data = response.json()
        results = data.get("results", [])
        for r in results:
            img = r.get("primary_image", "")
            assert img.startswith("/families/espada/"), f"Unexpected image path: {img}"
        print("PASS: Image paths follow /families/espada/ format")


class TestESPADAInCollectionListing:
    """Test ESPADA appears in collection listings"""
    
    def test_espada_in_lumi_indoor_grouped_listing(self):
        """Verify ESPADA appears in lumi-indoor collection grouped by family"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={
            "collection": "lumi-indoor",
            "group_by": "family",
            "page_size": 500
        })
        assert response.status_code == 200
        data = response.json()
        families = [r.get("family", "") for r in data.get("results", [])]
        assert "ESPADA" in families, "ESPADA not found in lumi-indoor collection listing"
        espada_entry = next((r for r in data.get("results", []) if r.get("family") == "ESPADA"), None)
        assert espada_entry is not None
        assert espada_entry.get("variant_count") == 193, f"ESPADA variant count wrong: {espada_entry.get('variant_count')}"
        print("PASS: ESPADA appears in lumi-indoor collection with 193 variants")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
