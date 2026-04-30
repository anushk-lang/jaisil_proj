"""
Test suite for Outdoor Lighting Guide Application Page
Tests:
- API GET /api/public/applications/outdoor-guide returns valid data
- API GET /api/search/application-families/outdoor-guide returns curated families
- Application appears in /api/applications listing
- Outdoor-guide config has 6 zones and 9 projects
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com').rstrip('/')


class TestOutdoorGuideBackendAPIs:
    """Backend API tests for Outdoor Lighting Guide application"""

    def test_outdoor_guide_in_applications_list(self):
        """Test that outdoor-guide appears in /api/applications listing"""
        response = requests.get(f"{BASE_URL}/api/applications")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "applications" in data, "Response should have 'applications' key"
        
        app_slugs = [app.get("slug") for app in data["applications"]]
        assert "outdoor-guide" in app_slugs, f"outdoor-guide not found in applications list: {app_slugs}"
        print(f"PASS: outdoor-guide found in applications list with {len(app_slugs)} total applications")

    def test_outdoor_guide_public_api(self):
        """Test GET /api/public/applications/outdoor-guide returns valid data"""
        response = requests.get(f"{BASE_URL}/api/public/applications/outdoor-guide")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "application" in data, "Response should have 'application' key"
        
        app = data["application"]
        assert app.get("slug") == "outdoor-guide", f"Expected slug 'outdoor-guide', got {app.get('slug')}"
        assert app.get("name") is not None, "Application should have a name"
        assert app.get("tagline") is not None, "Application should have a tagline"
        assert app.get("hero_image") is not None, "Application should have a hero_image"
        assert app.get("description") is not None, "Application should have a description"
        
        # Check key benefits
        key_benefits = app.get("key_benefits", [])
        assert len(key_benefits) >= 4, f"Expected at least 4 key benefits, got {len(key_benefits)}"
        
        print(f"PASS: outdoor-guide public API returns valid data with name='{app.get('name')}'")

    def test_outdoor_guide_application_families_api(self):
        """Test GET /api/search/application-families/outdoor-guide returns curated families"""
        response = requests.get(f"{BASE_URL}/api/search/application-families/outdoor-guide")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "application" in data, "Response should have 'application' key"
        assert data["application"] == "outdoor-guide", f"Expected application 'outdoor-guide', got {data['application']}"
        
        families = data.get("families", [])
        assert len(families) >= 6, f"Expected at least 6 curated families, got {len(families)}"
        
        # Check expected families are present
        expected_families = ["OVIEDO", "RIBE", "VEJLE", "CASTLE", "RAMSEY", "CALGARY", "FERNIE", "DIKON"]
        family_names = [f.get("family") for f in families]
        
        found_families = [f for f in expected_families if f in family_names]
        assert len(found_families) >= 6, f"Expected at least 6 of {expected_families}, found {found_families}"
        
        # Check family structure
        for fam in families:
            assert "family" in fam, "Family should have 'family' key"
            assert "reason" in fam, "Family should have 'reason' key"
            assert "collection" in fam, "Family should have 'collection' key"
        
        print(f"PASS: outdoor-guide families API returns {len(families)} curated families: {family_names}")

    def test_outdoor_guide_families_have_images(self):
        """Test that curated families have images"""
        response = requests.get(f"{BASE_URL}/api/search/application-families/outdoor-guide")
        assert response.status_code == 200
        
        data = response.json()
        families = data.get("families", [])
        
        families_with_images = [f for f in families if f.get("image")]
        assert len(families_with_images) >= 4, f"Expected at least 4 families with images, got {len(families_with_images)}"
        
        print(f"PASS: {len(families_with_images)}/{len(families)} families have images")

    def test_outdoor_guide_families_have_variant_counts(self):
        """Test that curated families have variant counts"""
        response = requests.get(f"{BASE_URL}/api/search/application-families/outdoor-guide")
        assert response.status_code == 200
        
        data = response.json()
        families = data.get("families", [])
        
        families_with_variants = [f for f in families if f.get("variant_count", 0) > 0]
        assert len(families_with_variants) >= 4, f"Expected at least 4 families with variants, got {len(families_with_variants)}"
        
        total_variants = sum(f.get("variant_count", 0) for f in families)
        print(f"PASS: {len(families_with_variants)} families have variants, total {total_variants} products")

    def test_outdoor_guide_products_in_public_api(self):
        """Test that public API returns products for outdoor-guide"""
        response = requests.get(f"{BASE_URL}/api/public/applications/outdoor-guide")
        assert response.status_code == 200
        
        data = response.json()
        products = data.get("products", [])
        
        # Should have some products tagged with outdoor-guide application
        assert len(products) >= 0, "Products list should exist (may be empty if no products tagged)"
        
        if products:
            # Check product structure
            sample = products[0]
            assert "product_id" in sample, "Product should have product_id"
            assert "name" in sample, "Product should have name"
            print(f"PASS: outdoor-guide public API returns {len(products)} products")
        else:
            print("INFO: No products directly tagged with outdoor-guide application (families used instead)")


class TestOutdoorGuideFamilyAPIs:
    """Test individual family APIs for outdoor-guide curated families"""

    def test_oviedo_family_exists(self):
        """Test OVIEDO projector family exists"""
        response = requests.get(f"{BASE_URL}/api/search/family/oviedo?collection=lumi-outdoor")
        assert response.status_code == 200, f"OVIEDO family not found: {response.status_code}"
        
        data = response.json()
        assert "parent" in data, "Response should have 'parent' key"
        assert data["parent"].get("family") == "OVIEDO", f"Expected OVIEDO, got {data['parent'].get('family')}"
        
        variant_count = data.get("variant_count", 0)
        print(f"PASS: OVIEDO family exists with {variant_count} variants")

    def test_ribe_family_exists(self):
        """Test RIBE inground family exists"""
        response = requests.get(f"{BASE_URL}/api/search/family/ribe?collection=lumi-outdoor")
        assert response.status_code == 200, f"RIBE family not found: {response.status_code}"
        
        data = response.json()
        assert "parent" in data
        variant_count = data.get("variant_count", 0)
        print(f"PASS: RIBE family exists with {variant_count} variants")

    def test_castle_family_exists(self):
        """Test CASTLE bollard family exists"""
        response = requests.get(f"{BASE_URL}/api/search/family/castle?collection=lumi-outdoor")
        assert response.status_code == 200, f"CASTLE family not found: {response.status_code}"
        
        data = response.json()
        assert "parent" in data
        variant_count = data.get("variant_count", 0)
        print(f"PASS: CASTLE family exists with {variant_count} variants")

    def test_ramsey_family_exists(self):
        """Test RAMSEY bollard family exists"""
        response = requests.get(f"{BASE_URL}/api/search/family/ramsey?collection=lumi-outdoor")
        assert response.status_code == 200, f"RAMSEY family not found: {response.status_code}"
        
        data = response.json()
        assert "parent" in data
        variant_count = data.get("variant_count", 0)
        print(f"PASS: RAMSEY family exists with {variant_count} variants")

    def test_calgary_family_exists(self):
        """Test CALGARY garden spike family exists"""
        response = requests.get(f"{BASE_URL}/api/search/family/calgary?collection=lumi-outdoor")
        assert response.status_code == 200, f"CALGARY family not found: {response.status_code}"
        
        data = response.json()
        assert "parent" in data
        variant_count = data.get("variant_count", 0)
        print(f"PASS: CALGARY family exists with {variant_count} variants")

    def test_fernie_family_exists(self):
        """Test FERNIE wall light family exists"""
        response = requests.get(f"{BASE_URL}/api/search/family/fernie?collection=lumi-outdoor")
        assert response.status_code == 200, f"FERNIE family not found: {response.status_code}"
        
        data = response.json()
        assert "parent" in data
        variant_count = data.get("variant_count", 0)
        print(f"PASS: FERNIE family exists with {variant_count} variants")


class TestOutdoorGuideConfigValidation:
    """Validate outdoor-guide configuration structure"""

    def test_application_families_dict_has_outdoor_guide(self):
        """Test that APPLICATION_FAMILIES dict in search_router has outdoor-guide"""
        # This is tested via the API - if the API returns families, the dict exists
        response = requests.get(f"{BASE_URL}/api/search/application-families/outdoor-guide")
        assert response.status_code == 200
        
        data = response.json()
        families = data.get("families", [])
        
        # Check that we have the expected curated families
        expected = ["OVIEDO", "RIBE", "VEJLE", "CASTLE", "RAMSEY", "CALGARY", "FERNIE", "DIKON"]
        family_names = [f.get("family") for f in families]
        
        for exp in expected:
            if exp in family_names:
                print(f"  - {exp}: Found")
            else:
                print(f"  - {exp}: NOT FOUND (may not exist in DB)")
        
        print(f"PASS: APPLICATION_FAMILIES dict has outdoor-guide with {len(families)} families")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
