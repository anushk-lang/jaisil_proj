"""
CURVED MAGNETO System Testing - Iteration 113
Tests for:
1. Backend API returns correct component grouping
2. Fixture sub-categories (Spot Light, Linear Light, Wall Washer, Pendant Light)
3. Curved track options (full-circle, half-circle, quarter-circle)
4. Connectors and accessories
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestCurvedMagnetoAPI:
    """Backend API tests for CURVED MAGNETO family"""
    
    def test_curved_magneto_family_endpoint(self):
        """Test that CURVED MAGNETO family endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data['family_name'] == 'CURVED MAGNETO', f"Expected 'CURVED MAGNETO', got {data['family_name']}"
        print(f"✓ CURVED MAGNETO family endpoint returns 200")
    
    def test_curved_magneto_has_fixtures(self):
        """Test that CURVED MAGNETO has fixtures component"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        assert fixtures_component is not None, "No fixtures component found"
        assert len(fixtures_component['options']) > 0, "No fixture options found"
        print(f"✓ CURVED MAGNETO has {len(fixtures_component['options'])} fixtures")
    
    def test_curved_magneto_fixture_subcategories(self):
        """Test that fixtures are grouped into correct sub-categories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        # Group by sub_category
        sub_categories = {}
        for f in fixtures:
            sub_cat = f['specs'].get('sub_category', 'Other')
            if sub_cat not in sub_categories:
                sub_categories[sub_cat] = []
            sub_categories[sub_cat].append(f['base_code'])
        
        print(f"Sub-categories found: {list(sub_categories.keys())}")
        
        # Verify expected sub-categories exist
        expected_categories = ['Magnetic Spot Light', 'Magnetic Linear Light', 'Magnetic Pendant Light', 'Magnetic Wall Washer']
        found_categories = list(sub_categories.keys())
        
        for cat in expected_categories:
            assert cat in found_categories, f"Expected sub-category '{cat}' not found. Found: {found_categories}"
        
        print(f"✓ All expected sub-categories found: {expected_categories}")
        for cat, products in sub_categories.items():
            print(f"  - {cat}: {len(products)} products ({', '.join(products[:3])}...)")
    
    def test_curved_magneto_has_tracks(self):
        """Test that CURVED MAGNETO has curved track options"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        tracks_component = next((c for c in data['components'] if c['component_type'] == 'tracks'), None)
        assert tracks_component is not None, "No tracks component found"
        
        tracks = tracks_component['options']
        assert len(tracks) >= 3, f"Expected at least 3 track options, got {len(tracks)}"
        
        # Verify track SKUs
        track_codes = [t['base_code'] for t in tracks]
        expected_tracks = ['LB0860', 'LB0861', 'LB0862']  # Full, Half, Quarter circle
        
        for expected in expected_tracks:
            assert expected in track_codes, f"Expected track {expected} not found. Found: {track_codes}"
        
        print(f"✓ CURVED MAGNETO has {len(tracks)} track options: {track_codes}")
    
    def test_curved_magneto_has_connectors(self):
        """Test that CURVED MAGNETO has connector options"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        connectors_component = next((c for c in data['components'] if c['component_type'] == 'connectors'), None)
        assert connectors_component is not None, "No connectors component found"
        
        connectors = connectors_component['options']
        assert len(connectors) >= 1, f"Expected at least 1 connector, got {len(connectors)}"
        
        connector_codes = [c['base_code'] for c in connectors]
        assert 'LB0863' in connector_codes, f"Expected connector LB0863 not found. Found: {connector_codes}"
        
        print(f"✓ CURVED MAGNETO has {len(connectors)} connectors: {connector_codes}")
    
    def test_curved_magneto_has_accessories(self):
        """Test that CURVED MAGNETO has accessory options"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        accessories_component = next((c for c in data['components'] if c['component_type'] == 'accessories'), None)
        assert accessories_component is not None, "No accessories component found"
        
        accessories = accessories_component['options']
        assert len(accessories) >= 2, f"Expected at least 2 accessories, got {len(accessories)}"
        
        accessory_codes = [a['base_code'] for a in accessories]
        expected_accessories = ['LB0864', 'LB0867']  # Pendant kit, Surface kit
        
        for expected in expected_accessories:
            assert expected in accessory_codes, f"Expected accessory {expected} not found. Found: {accessory_codes}"
        
        print(f"✓ CURVED MAGNETO has {len(accessories)} accessories: {accessory_codes}")
    
    def test_curved_magneto_metadata_counts(self):
        """Test that metadata counts are correct"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        counts = data['metadata']['counts']
        
        assert counts['fixtures'] >= 10, f"Expected at least 10 fixtures, got {counts['fixtures']}"
        assert counts['tracks'] >= 3, f"Expected at least 3 tracks, got {counts['tracks']}"
        assert counts['connectors'] >= 1, f"Expected at least 1 connector, got {counts['connectors']}"
        assert counts['accessories'] >= 2, f"Expected at least 2 accessories, got {counts['accessories']}"
        
        print(f"✓ Metadata counts: fixtures={counts['fixtures']}, tracks={counts['tracks']}, connectors={counts['connectors']}, accessories={counts['accessories']}")
    
    def test_curved_magneto_fixture_specs(self):
        """Test that fixtures have proper specs (power, dimension, beam_angle)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        fixtures_with_power = [f for f in fixtures if f['specs'].get('power')]
        fixtures_with_dimension = [f for f in fixtures if f['specs'].get('dimension')]
        
        assert len(fixtures_with_power) >= 10, f"Expected at least 10 fixtures with power, got {len(fixtures_with_power)}"
        assert len(fixtures_with_dimension) >= 10, f"Expected at least 10 fixtures with dimension, got {len(fixtures_with_dimension)}"
        
        print(f"✓ {len(fixtures_with_power)}/{len(fixtures)} fixtures have power specs")
        print(f"✓ {len(fixtures_with_dimension)}/{len(fixtures)} fixtures have dimension specs")
    
    def test_curved_magneto_fixture_images(self):
        """Test that fixtures have image paths"""
        response = requests.get(f"{BASE_URL}/api/systems/families/CURVED%20MAGNETO")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        fixtures_with_images = [f for f in fixtures if f.get('image')]
        
        assert len(fixtures_with_images) >= 10, f"Expected at least 10 fixtures with images, got {len(fixtures_with_images)}"
        
        print(f"✓ {len(fixtures_with_images)}/{len(fixtures)} fixtures have images")


class TestCurvedMagnetoPage:
    """Frontend page tests for CURVED MAGNETO"""
    
    def test_curved_magneto_page_loads(self):
        """Test that CURVED MAGNETO page loads"""
        response = requests.get(f"{BASE_URL}/systems/CURVED%20MAGNETO")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"✓ CURVED MAGNETO page loads (status 200)")
    
    def test_curved_magneto_configurator_page_loads(self):
        """Test that CURVED MAGNETO configurator page loads"""
        response = requests.get(f"{BASE_URL}/systems/CURVED%20MAGNETO/configure")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"✓ CURVED MAGNETO configurator page loads (status 200)")


class TestCurvedMagnetoImages:
    """Test that CURVED MAGNETO images are accessible"""
    
    def test_gallery_images_accessible(self):
        """Test that gallery images are accessible"""
        gallery_images = [
            '/images/systems/curved-magneto/application/page3_img1.jpg',
            '/images/systems/curved-magneto/application/page4_img5.jpg',
            '/images/systems/curved-magneto/application/page5_img1.jpg',
            '/images/systems/curved-magneto/application/page10_img1.jpg',
        ]
        
        for img_path in gallery_images:
            response = requests.head(f"{BASE_URL}{img_path}")
            assert response.status_code == 200, f"Image {img_path} not accessible (status {response.status_code})"
        
        print(f"✓ All {len(gallery_images)} gallery images are accessible")
    
    def test_category_banner_images_accessible(self):
        """Test that category banner images are accessible"""
        banner_images = [
            '/images/systems/curved-magneto/application/page1_img1.jpg',  # Spot Light
            '/images/systems/curved-magneto/application/page1_img2.jpg',  # Linear Light
            '/images/systems/curved-magneto/application/page2_img1.jpg',  # Wall Washer
            '/images/systems/curved-magneto/application/page10_img2.jpg', # Pendant Light
        ]
        
        for img_path in banner_images:
            response = requests.head(f"{BASE_URL}{img_path}")
            assert response.status_code == 200, f"Banner image {img_path} not accessible (status {response.status_code})"
        
        print(f"✓ All {len(banner_images)} category banner images are accessible")


class TestCurvedMagnetoRegression:
    """Regression tests to ensure other systems still work"""
    
    def test_omnia_still_works(self):
        """Test that OMNIA family still returns correct data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/OMNIA")
        assert response.status_code == 200, f"OMNIA API failed with status {response.status_code}"
        
        data = response.json()
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        assert fixtures_component is not None, "OMNIA has no fixtures component"
        assert len(fixtures_component['options']) >= 30, f"OMNIA should have 30+ fixtures, got {len(fixtures_component['options'])}"
        
        print(f"✓ OMNIA regression check passed ({len(fixtures_component['options'])} fixtures)")
    
    def test_ilume_dim_still_works(self):
        """Test that ILUME-DIM family still returns correct data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        assert response.status_code == 200, f"ILUME-DIM API failed with status {response.status_code}"
        
        data = response.json()
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        assert fixtures_component is not None, "ILUME-DIM has no fixtures component"
        assert len(fixtures_component['options']) >= 10, f"ILUME-DIM should have 10+ fixtures, got {len(fixtures_component['options'])}"
        
        print(f"✓ ILUME-DIM regression check passed ({len(fixtures_component['options'])} fixtures)")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
