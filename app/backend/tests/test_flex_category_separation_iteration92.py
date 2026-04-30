"""
Test Suite for Flex Category Separation Fix (Iteration 92)
Verifies that _grouped_from_products() function correctly separates products by flex/tronix category.
Key test: STANDARD SERIES family should show different variant counts for different flex categories.
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestFlexCategorySeparation:
    """Tests for flex category separation - products should NOT be mixed between categories"""
    
    def test_single_color_flex_strip_families(self):
        """single-color-flex-strip should show 14 families (strip only, no neon)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-strip",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Should have 14 families
        assert data["total"] == 14, f"Expected 14 families, got {data['total']}"
        
        # Verify STANDARD SERIES has 181 variants (strip-specific count)
        standard_series = next((r for r in data["results"] if r["family"] == "STANDARD SERIES"), None)
        assert standard_series is not None, "STANDARD SERIES family not found"
        assert standard_series["variant_count"] == 181, f"Expected 181 variants for STANDARD SERIES in strip, got {standard_series['variant_count']}"
    
    def test_single_color_flex_neon_families(self):
        """single-color-flex-neon should show 13 families (neon only, no strip)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-neon",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Should have 13 families
        assert data["total"] == 13, f"Expected 13 families, got {data['total']}"
        
        # Verify STANDARD SERIES has 131 variants (neon-specific count)
        standard_series = next((r for r in data["results"] if r["family"] == "STANDARD SERIES"), None)
        assert standard_series is not None, "STANDARD SERIES family not found"
        assert standard_series["variant_count"] == 131, f"Expected 131 variants for STANDARD SERIES in neon, got {standard_series['variant_count']}"
    
    def test_standard_series_variant_count_differs(self):
        """STANDARD SERIES variant count must differ between strip (181) and neon (131) - proving proper separation"""
        # Get strip count
        strip_response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-strip",
                "group_by": "family",
                "page_size": 50
            }
        )
        strip_data = strip_response.json()
        strip_standard = next((r for r in strip_data["results"] if r["family"] == "STANDARD SERIES"), None)
        
        # Get neon count
        neon_response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-neon",
                "group_by": "family",
                "page_size": 50
            }
        )
        neon_data = neon_response.json()
        neon_standard = next((r for r in neon_data["results"] if r["family"] == "STANDARD SERIES"), None)
        
        # Counts must be different - this proves proper category separation
        assert strip_standard["variant_count"] != neon_standard["variant_count"], \
            f"STANDARD SERIES should have different counts: strip={strip_standard['variant_count']}, neon={neon_standard['variant_count']}"
        
        # Verify specific expected counts
        assert strip_standard["variant_count"] == 181, f"Strip STANDARD SERIES expected 181, got {strip_standard['variant_count']}"
        assert neon_standard["variant_count"] == 131, f"Neon STANDARD SERIES expected 131, got {neon_standard['variant_count']}"
    
    def test_rgb_flex_strip_families(self):
        """rgb-flex-strip should show only RGB strip families (5 families)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "rgb-flex-strip",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5, f"Expected 5 families for rgb-flex-strip, got {data['total']}"
    
    def test_wall_washer_strip_families(self):
        """wall-washer-strip should show only wall washer families (4 families)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "wall-washer-strip",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 4, f"Expected 4 families for wall-washer-strip, got {data['total']}"
    
    def test_dmx_neon_flex_families(self):
        """dmx-neon-flex should show only DMX neon families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "dmx-neon-flex",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2, f"Expected 2 families for dmx-neon-flex, got {data['total']}"
    
    def test_cob_strip_light_families(self):
        """cob-strip-light should show only COB strip families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "cob-strip-light",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2, f"Expected 2 families for cob-strip-light, got {data['total']}"
    
    def test_tunable_white_flex_strip_families(self):
        """tunable-white-flex-strip should show only tunable white families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "tunable-white-flex-strip",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2, f"Expected 2 families for tunable-white-flex-strip, got {data['total']}"


class TestTronixCategorySeparation:
    """Tests for tronix category separation"""
    
    def test_cv_drivers_families(self):
        """cv-drivers should show 2 families (CONSTANT VOLTAGE + LUMITRONIX) with correct counts"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "cv-drivers",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 2, f"Expected 2 families for cv-drivers, got {data['total']}"
        
        family_names = [r["family"] for r in data["results"]]
        assert "CONSTANT VOLTAGE" in family_names, "CONSTANT VOLTAGE family not found"
        assert "LUMITRONIX" in family_names, "LUMITRONIX family not found"
    
    def test_cc_drivers_families(self):
        """cc-drivers should show 1 family (LUMITRONIX with 129 products)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "cc-drivers",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 1, f"Expected 1 family for cc-drivers, got {data['total']}"
        assert data["results"][0]["family"] == "LUMITRONIX"
        assert data["results"][0]["variant_count"] == 129, f"Expected 129 variants, got {data['results'][0]['variant_count']}"
    
    def test_led_module_families(self):
        """led-module should show 2 families"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "led-module",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2, f"Expected 2 families for led-module, got {data['total']}"
    
    def test_controller_families(self):
        """controller should show 1 family"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-tronix",
                "tronix_category_slug": "controller",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1, f"Expected 1 family for controller, got {data['total']}"


class TestRegressionScenarios:
    """Regression tests to ensure existing functionality still works"""
    
    def test_indoor_recessed_mounting(self):
        """Indoor recessed mounting filter should still work"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "mounting_type": "recessed",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 25, f"Expected at least 25 families for indoor recessed, got {data['total']}"
    
    def test_indoor_category_filter(self):
        """Indoor category filter should still work"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-indoor",
                "category": "down-light",
                "group_by": "family",
                "page_size": 50
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 40, f"Expected at least 40 families for indoor down-light, got {data['total']}"
    
    def test_hawk_family_page(self):
        """Family page /lumiarc/hawk should still work"""
        response = requests.get(
            f"{BASE_URL}/api/search/family/hawk",
            params={"collection": "lumi-arc"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["parent"]["family"] == "HAWK"
        assert data["variant_count"] >= 200, f"Expected at least 200 variants for HAWK, got {data['variant_count']}"
    
    def test_homepage_loads(self):
        """Homepage should load correctly"""
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200


class TestGroupedFromProductsFunction:
    """Tests specifically for the _grouped_from_products function behavior"""
    
    def test_grouped_response_structure(self):
        """Verify response structure from _grouped_from_products"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-strip",
                "group_by": "family",
                "page_size": 10
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data
        assert "results" in data
        assert "grouped" in data
        assert data["grouped"] == True
        
        # Check result item structure
        if data["results"]:
            result = data["results"][0]
            assert "family" in result
            assert "family_slug" in result
            assert "primary_collection" in result
            assert "variant_count" in result
            assert "canonical_slug" in result
    
    def test_pagination_works(self):
        """Verify pagination works correctly"""
        # Get page 1
        response1 = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-strip",
                "group_by": "family",
                "page": 1,
                "page_size": 5
            }
        )
        data1 = response1.json()
        
        # Get page 2
        response2 = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-strip",
                "group_by": "family",
                "page": 2,
                "page_size": 5
            }
        )
        data2 = response2.json()
        
        # Results should be different
        families1 = [r["family"] for r in data1["results"]]
        families2 = [r["family"] for r in data2["results"]]
        
        # No overlap between pages
        assert not set(families1).intersection(set(families2)), "Page 1 and Page 2 should have different families"
    
    def test_no_mongodb_id_in_response(self):
        """Verify _id is excluded from response"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-flex",
                "flex_category_slug": "single-color-flex-strip",
                "group_by": "family",
                "page_size": 10
            }
        )
        data = response.json()
        
        for result in data["results"]:
            assert "_id" not in result, f"_id should be excluded from response: {result}"
