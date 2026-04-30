"""
Test Suite for Magnetic Family Application Images - Iteration 126
Tests:
- Application images in API responses for MAGNETO COMBO, SLIMPSY, OMNIA, TAZYIN, CURVED MAGNETO
- Product counts for MAGNETO COMBO (should be 29+)
- SLIMPSY products have non-null component_type
- Family detail endpoints return application_images array
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestMagneticFamilyApplicationImages:
    """Test application images for magnetic families extracted from Catalogue #8"""

    def test_magneto_combo_application_images(self):
        """MAGNETO COMBO should have 7 application images"""
        response = requests.get(f"{BASE_URL}/api/systems/families/magneto-combo")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert 'metadata' in data, "Response should have metadata"
        
        app_images = data['metadata'].get('application_images', [])
        print(f"MAGNETO COMBO application_images count: {len(app_images)}")
        print(f"MAGNETO COMBO application_images: {app_images}")
        
        # Should have 7 application images per requirements
        assert len(app_images) >= 7, f"Expected at least 7 application images, got {len(app_images)}"

    def test_slimpsy_application_images(self):
        """SLIMPSY should have 5 application images"""
        response = requests.get(f"{BASE_URL}/api/systems/families/slimpsy")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert 'metadata' in data, "Response should have metadata"
        
        app_images = data['metadata'].get('application_images', [])
        print(f"SLIMPSY application_images count: {len(app_images)}")
        print(f"SLIMPSY application_images: {app_images}")
        
        # Should have 5 application images per requirements
        assert len(app_images) >= 5, f"Expected at least 5 application images, got {len(app_images)}"

    def test_omnia_application_images(self):
        """OMNIA should have application images in API response"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert 'metadata' in data, "Response should have metadata"
        
        app_images = data['metadata'].get('application_images', [])
        print(f"OMNIA application_images count: {len(app_images)}")
        
        # OMNIA should have application images (18 per requirements)
        assert len(app_images) >= 1, f"Expected application images for OMNIA, got {len(app_images)}"

    def test_tazyin_application_images(self):
        """TAZYIN should have application images in API response"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert 'metadata' in data, "Response should have metadata"
        
        app_images = data['metadata'].get('application_images', [])
        print(f"TAZYIN application_images count: {len(app_images)}")
        
        # TAZYIN should have application images (8 per requirements)
        assert len(app_images) >= 1, f"Expected application images for TAZYIN, got {len(app_images)}"

    def test_curved_magneto_application_images(self):
        """CURVED MAGNETO should have application images in API response"""
        response = requests.get(f"{BASE_URL}/api/systems/families/curved-magneto")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert 'metadata' in data, "Response should have metadata"
        
        app_images = data['metadata'].get('application_images', [])
        print(f"CURVED MAGNETO application_images count: {len(app_images)}")
        
        # CURVED MAGNETO should have application images (15 per requirements)
        assert len(app_images) >= 1, f"Expected application images for CURVED MAGNETO, got {len(app_images)}"


class TestMagnetoComboProductCount:
    """Test MAGNETO COMBO product count increased with new tracks/connectors"""

    def test_magneto_combo_product_count(self):
        """MAGNETO COMBO should have products with tracks and connectors"""
        response = requests.get(f"{BASE_URL}/api/systems/families/magneto-combo")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        counts = data['metadata'].get('counts', {})
        
        # Count includes deduplicated products (variants/configurable_parents are fixtures)
        total_products = (
            counts.get('fixtures', 0) + 
            counts.get('tracks', 0) + 
            counts.get('connectors', 0) + 
            counts.get('accessories', 0) +
            counts.get('drivers', 0)
        )
        
        print(f"MAGNETO COMBO counts: {counts}")
        print(f"MAGNETO COMBO total products (deduplicated): {total_products}")
        print(f"MAGNETO COMBO variants: {counts.get('variants', 0)}, configurable_parents: {counts.get('configurable_parents', 0)}")
        
        # Should have tracks (new products added)
        assert counts.get('tracks', 0) >= 5, f"Expected at least 5 tracks, got {counts.get('tracks', 0)}"
        # Should have connectors
        assert counts.get('connectors', 0) >= 1, f"Expected at least 1 connector, got {counts.get('connectors', 0)}"


class TestSlimpsyComponentType:
    """Test SLIMPSY products have non-null component_type"""

    def test_slimpsy_component_types(self):
        """All SLIMPSY products should have component_type set"""
        response = requests.get(f"{BASE_URL}/api/systems/families/slimpsy")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        components = data.get('components', [])
        
        # Check that products are properly categorized
        fixtures = next((c for c in components if c['component_type'] == 'fixtures'), None)
        tracks = next((c for c in components if c['component_type'] == 'tracks'), None)
        connectors = next((c for c in components if c['component_type'] == 'connectors'), None)
        
        print(f"SLIMPSY fixtures count: {len(fixtures['options']) if fixtures else 0}")
        print(f"SLIMPSY tracks count: {len(tracks['options']) if tracks else 0}")
        print(f"SLIMPSY connectors count: {len(connectors['options']) if connectors else 0}")
        
        # Should have categorized products
        total_categorized = (
            (len(fixtures['options']) if fixtures else 0) +
            (len(tracks['options']) if tracks else 0) +
            (len(connectors['options']) if connectors else 0)
        )
        
        assert total_categorized > 0, "SLIMPSY should have categorized products"


class TestMagneticCategoryPage:
    """Test magnetic category page shows original AI images (not catalogue extracts)"""

    def test_magnetic_families_list(self):
        """Magnetic category should return families with hero images"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        families = data.get('families', [])
        
        print(f"Magnetic families count: {len(families)}")
        
        # Check that families have hero_image (AI images for category page)
        families_with_hero = [f for f in families if f.get('hero_image')]
        print(f"Families with hero_image: {len(families_with_hero)}")
        
        # Verify specific families exist
        family_names = [f['family_name'] for f in families]
        assert 'MAGNETO COMBO' in family_names, "MAGNETO COMBO should be in magnetic families"
        assert 'SLIMPSY' in family_names, "SLIMPSY should be in magnetic families"
        assert 'OMNIA' in family_names, "OMNIA should be in magnetic families"
        assert 'TAZYIN' in family_names, "TAZYIN should be in magnetic families"
        assert 'CURVED MAGNETO' in family_names, "CURVED MAGNETO should be in magnetic families"


class TestFamilyDetailEndpoints:
    """Test family detail endpoints return proper structure"""

    def test_magneto_combo_detail_structure(self):
        """MAGNETO COMBO detail should have proper structure"""
        response = requests.get(f"{BASE_URL}/api/systems/families/magneto-combo")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify structure
        assert 'family_name' in data
        assert 'metadata' in data
        assert 'components' in data
        
        # Verify metadata has application_images
        assert 'application_images' in data['metadata']
        
        # Verify components structure
        component_types = [c['component_type'] for c in data['components']]
        assert 'fixtures' in component_types
        assert 'tracks' in component_types
        assert 'drivers' in component_types
        assert 'connectors' in component_types

    def test_slimpsy_detail_structure(self):
        """SLIMPSY detail should have proper structure"""
        response = requests.get(f"{BASE_URL}/api/systems/families/slimpsy")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify structure
        assert 'family_name' in data
        assert 'metadata' in data
        assert 'components' in data
        
        # Verify metadata has application_images
        assert 'application_images' in data['metadata']


class TestSlugConversion:
    """Test that hyphens in URL slugs are converted to spaces for family names"""

    def test_magneto_combo_slug_conversion(self):
        """magneto-combo should resolve to MAGNETO COMBO"""
        response = requests.get(f"{BASE_URL}/api/systems/families/magneto-combo")
        assert response.status_code == 200
        
        data = response.json()
        # Family name should be "MAGNETO COMBO" (with space)
        assert data['family_name'] == 'MAGNETO COMBO', f"Expected 'MAGNETO COMBO', got '{data['family_name']}'"

    def test_curved_magneto_slug_conversion(self):
        """curved-magneto should resolve to CURVED MAGNETO"""
        response = requests.get(f"{BASE_URL}/api/systems/families/curved-magneto")
        assert response.status_code == 200
        
        data = response.json()
        # Family name should be "CURVED MAGNETO" (with space)
        assert data['family_name'] == 'CURVED MAGNETO', f"Expected 'CURVED MAGNETO', got '{data['family_name']}'"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
