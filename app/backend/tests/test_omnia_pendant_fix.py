"""
Test OMNIA Sub-Category Mapping Fix - Pendant Lights Reclassification
Tests that pendant lights (LBMG348-353) are correctly classified as 'Magnetic Pendant Light'
instead of 'Magnetic Spot Light'
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Pendant product base codes that should be in 'Magnetic Pendant Light'
PENDANT_BASE_CODES = ['LBMG348', 'LBMG349', 'LBMG350', 'LBMG351', 'LBMG352', 'LBMG353']


class TestOMNIASubCategoryFix:
    """Tests for OMNIA pendant light sub-category fix"""
    
    def test_omnia_api_returns_200(self):
        """Test that OMNIA family API returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ OMNIA API returns 200")
    
    def test_omnia_has_three_fixture_groups(self):
        """Test that OMNIA has exactly 3 fixture sub-categories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        data = response.json()
        
        # Find fixtures component
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp is not None, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        
        # Group by sub_category
        groups = {}
        for f in fixtures:
            sub_cat = f.get('specs', {}).get('sub_category', 'Unknown')
            if sub_cat not in groups:
                groups[sub_cat] = []
            groups[sub_cat].append(f)
        
        expected_groups = {'Magnetic Spot Light', 'Magnetic Linear Light', 'Magnetic Pendant Light'}
        actual_groups = set(groups.keys())
        
        assert actual_groups == expected_groups, f"Expected groups {expected_groups}, got {actual_groups}"
        print(f"✓ OMNIA has 3 fixture groups: {list(groups.keys())}")
    
    def test_omnia_spot_light_count(self):
        """Test that OMNIA has 24 spot lights"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        spot_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Spot Light']
        assert len(spot_lights) == 24, f"Expected 24 spot lights, got {len(spot_lights)}"
        print(f"✓ OMNIA has 24 spot lights")
    
    def test_omnia_linear_light_count(self):
        """Test that OMNIA has 4 linear lights"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        linear_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Linear Light']
        assert len(linear_lights) == 4, f"Expected 4 linear lights, got {len(linear_lights)}"
        print(f"✓ OMNIA has 4 linear lights")
    
    def test_omnia_pendant_light_count(self):
        """Test that OMNIA has 6 pendant lights"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        pendant_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Pendant Light']
        assert len(pendant_lights) == 6, f"Expected 6 pendant lights, got {len(pendant_lights)}"
        print(f"✓ OMNIA has 6 pendant lights")
    
    def test_pendant_products_in_correct_category(self):
        """Test that LBMG348-353 are in 'Magnetic Pendant Light' category"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        pendant_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Pendant Light']
        pendant_base_codes = [f.get('base_code') for f in pendant_lights]
        
        for expected_code in PENDANT_BASE_CODES:
            assert expected_code in pendant_base_codes, f"{expected_code} not found in Magnetic Pendant Light category"
        
        print(f"✓ All pendant products (LBMG348-353) are in 'Magnetic Pendant Light' category")
    
    def test_pendant_products_not_in_spot_light(self):
        """Test that LBMG348-353 are NOT in 'Magnetic Spot Light' category"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        spot_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Spot Light']
        spot_base_codes = [f.get('base_code') for f in spot_lights]
        
        for pendant_code in PENDANT_BASE_CODES:
            assert pendant_code not in spot_base_codes, f"{pendant_code} incorrectly found in Magnetic Spot Light category"
        
        print(f"✓ No pendant products (LBMG348-353) in 'Magnetic Spot Light' category")
    
    def test_pendant_products_have_correct_component_type(self):
        """Test that pendant products have component_type='pendant_light'"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        pendant_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Pendant Light']
        
        for pendant in pendant_lights:
            comp_type = pendant.get('specs', {}).get('component_type')
            assert comp_type == 'pendant_light', f"{pendant.get('base_code')} has component_type={comp_type}, expected pendant_light"
        
        print(f"✓ All pendant products have component_type='pendant_light'")
    
    def test_pendant_products_have_h1500mm_dimension(self):
        """Test that pendant products have H1500mm in dimension (hanging height)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        fixtures = fixtures_comp.get('options', [])
        
        pendant_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Pendant Light']
        
        for pendant in pendant_lights:
            dimension = pendant.get('specs', {}).get('dimension', '')
            assert 'H1500' in dimension, f"{pendant.get('base_code')} dimension={dimension}, expected H1500mm"
        
        print(f"✓ All pendant products have H1500mm dimension (hanging height)")


class TestOMNIAInfrastructure:
    """Tests for OMNIA infrastructure components (tracks, drivers, connectors, accessories)"""
    
    def test_omnia_has_tracks(self):
        """Test that OMNIA has track components"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        tracks_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'tracks'), None)
        assert tracks_comp is not None, "Tracks component not found"
        
        tracks = tracks_comp.get('options', [])
        assert len(tracks) > 0, "No tracks found"
        print(f"✓ OMNIA has {len(tracks)} track options")
    
    def test_omnia_has_drivers(self):
        """Test that OMNIA has driver components"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        drivers_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'drivers'), None)
        assert drivers_comp is not None, "Drivers component not found"
        
        drivers = drivers_comp.get('options', [])
        assert len(drivers) > 0, "No drivers found"
        print(f"✓ OMNIA has {len(drivers)} driver options")
    
    def test_omnia_has_connectors(self):
        """Test that OMNIA has connector components"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        connectors_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'connectors'), None)
        assert connectors_comp is not None, "Connectors component not found"
        
        connectors = connectors_comp.get('options', [])
        assert len(connectors) > 0, "No connectors found"
        print(f"✓ OMNIA has {len(connectors)} connector options")
    
    def test_omnia_has_accessories(self):
        """Test that OMNIA has accessory components"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        accessories_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'accessories'), None)
        assert accessories_comp is not None, "Accessories component not found"
        
        accessories = accessories_comp.get('options', [])
        assert len(accessories) > 0, "No accessories found"
        print(f"✓ OMNIA has {len(accessories)} accessory options")


class TestILUMEDIMRegression:
    """Regression tests for ILUME-DIM to ensure no side effects"""
    
    def test_ilume_dim_api_returns_200(self):
        """Test that ILUME-DIM family API returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ ILUME-DIM API returns 200")
    
    def test_ilume_dim_has_fixtures(self):
        """Test that ILUME-DIM has fixture components"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        fixtures_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp is not None, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        assert len(fixtures) > 0, "No fixtures found"
        print(f"✓ ILUME-DIM has {len(fixtures)} fixture options")
    
    def test_ilume_dim_has_infrastructure(self):
        """Test that ILUME-DIM has infrastructure components"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        tracks_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'tracks'), None)
        drivers_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'drivers'), None)
        connectors_comp = next((c for c in data.get('components', []) if c.get('component_type') == 'connectors'), None)
        
        assert tracks_comp is not None, "Tracks component not found"
        assert drivers_comp is not None, "Drivers component not found"
        assert connectors_comp is not None, "Connectors component not found"
        
        print(f"✓ ILUME-DIM has tracks, drivers, and connectors")


class TestOMNIAConfiguratorEndpoint:
    """Tests for OMNIA configurator validation endpoint"""
    
    def test_configurator_validate_endpoint(self):
        """Test that configurator validate endpoint works"""
        response = requests.post(
            f"{BASE_URL}/api/systems/configure/validate",
            json=[{"product_id": "test", "quantity": 1}]
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert 'valid' in data, "Response should contain 'valid' field"
        print("✓ Configurator validate endpoint works")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
