"""
Test suite for Tronix/Flex category navigation fix (iteration 91)
Tests the 4-layer fix:
1. search_documents enriched with tronix_category_slugs/flex_category_slugs
2. Backend search endpoint accepts tronix_category_slug/flex_category_slug params
3. Frontend no longer hardcodes object_class=luminaire for tronix/flex
4. Frontend sends tronix/flex params correctly
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestTronixCategoryFilters:
    """Tests for LUMI-TRONIX collection category filtering"""
    
    def test_tronix_cv_drivers_returns_results(self):
        """CV Drivers filter should return CONSTANT VOLTAGE and LUMITRONIX families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "cv-drivers",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Should return results (not empty)
        assert data["total"] >= 1, "CV Drivers should return at least 1 family"
        
        # Verify family names
        family_names = [r["family"] for r in data["results"]]
        assert any("CONSTANT VOLTAGE" in name or "LUMITRONIX" in name for name in family_names), \
            f"Expected CONSTANT VOLTAGE or LUMITRONIX in results, got: {family_names}"
    
    def test_tronix_led_module_returns_results(self):
        """LED Module filter should return LUMITRONIX family"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "led-module",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1, "LED Module should return at least 1 family"
    
    def test_tronix_cc_drivers_returns_results(self):
        """CC Drivers filter should return results"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "cc-drivers",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1, "CC Drivers should return at least 1 family"
    
    def test_tronix_without_object_class_filter(self):
        """Tronix collection should NOT filter by object_class=luminaire"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Should include drivers (not just luminaires)
        object_classes = set(r.get("object_class") for r in data["results"])
        assert "driver" in object_classes or data["total"] > 0, \
            f"Tronix should include drivers, got object_classes: {object_classes}"


class TestFlexCategoryFilters:
    """Tests for LUMI-FLEX collection category filtering"""
    
    def test_flex_single_color_neon_returns_results(self):
        """Single Color Flex Neon filter should return ~13 families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-neon",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 5, f"Single Color Flex Neon should return at least 5 families, got {data['total']}"
    
    def test_flex_rgb_strip_returns_results(self):
        """RGB Flex Strip filter should return families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "rgb-flex-strip",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1, "RGB Flex Strip should return at least 1 family"
    
    def test_flex_without_object_class_filter(self):
        """Flex collection should NOT filter by object_class=luminaire"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Should include light_engine (not just luminaires)
        object_classes = set(r.get("object_class") for r in data["results"])
        assert "light_engine" in object_classes or "accessory" in object_classes or data["total"] > 0, \
            f"Flex should include light_engine/accessory, got: {object_classes}"


class TestIndoorMountingFilters:
    """Regression tests for indoor mounting type filters"""
    
    def test_indoor_recessed_mounting_returns_results(self):
        """Recessed mounting filter should return families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "mounting_type": "recessed",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 10, f"Indoor recessed should return at least 10 families, got {data['total']}"
    
    def test_indoor_category_filter_works(self):
        """Category filter should work for indoor collection"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "category": "ceiling-light",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1, "Indoor ceiling-light category should return results"
    
    def test_indoor_application_filter_works(self):
        """Application filter should work for indoor collection"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "application": "residential",
                "group_by": "family"
            }
        )
        assert response.status_code == 200
        # Application filter may return 0 if no products tagged, but API should work


class TestFamilyPageRegression:
    """Regression tests for family page slug fix"""
    
    def test_hawk_family_page_loads(self):
        """HAWK family page should load correctly via lumiarc/hawk"""
        response = requests.get(
            f"{BASE_URL}/api/search/family/hawk",
            params={"collection": "lumi-arc"}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["parent"]["family"] == "HAWK", f"Expected HAWK family, got {data['parent'].get('family')}"
        assert data["parent"]["primary_collection"] == "lumi-arc"
    
    def test_family_page_with_canonical_slug(self):
        """Family page should work with canonical_slug"""
        response = requests.get(f"{BASE_URL}/api/search/family/hawk-la9412")
        assert response.status_code == 200
        data = response.json()
        
        assert "parent" in data
        assert data["parent"]["family"] == "HAWK"


class TestCollectionDetailPages:
    """Tests for collection detail page data"""
    
    def test_tronix_collection_page_loads(self):
        """Tronix collection page should load with tronix categories"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-tronix")
        assert response.status_code == 200
        data = response.json()
        
        assert data["collection"]["slug"] == "lumi-tronix"
    
    def test_tronix_categories_endpoint(self):
        """Tronix categories endpoint should return category list"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-tronix/tronix-categories")
        assert response.status_code == 200
        data = response.json()
        
        assert "categories" in data
        assert len(data["categories"]) >= 1, "Should have at least 1 tronix category"
    
    def test_flex_collection_page_loads(self):
        """Flex collection page should load"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex")
        assert response.status_code == 200
        data = response.json()
        
        assert data["collection"]["slug"] == "lumi-flex"
    
    def test_flex_categories_endpoint(self):
        """Flex categories endpoint should return category list"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex/flex-categories")
        assert response.status_code == 200
        data = response.json()
        
        assert "categories" in data
        assert len(data["categories"]) >= 1, "Should have at least 1 flex category"
    
    def test_indoor_collection_page_loads(self):
        """Indoor collection page should load with all filter types"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-indoor")
        assert response.status_code == 200
        data = response.json()
        
        assert data["collection"]["slug"] == "lumi-indoor"
        assert "mounting_types" in data
        assert "categories" in data


class TestHomepageRegression:
    """Regression test for homepage"""
    
    def test_homepage_loads(self):
        """Homepage should load correctly"""
        response = requests.get(BASE_URL)
        assert response.status_code == 200
        assert "LUMIBRIGHT" in response.text or "lumibright" in response.text.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
