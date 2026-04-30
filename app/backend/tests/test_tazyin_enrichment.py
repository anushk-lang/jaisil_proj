"""
TAZYIN Data Enrichment Tests - Iteration 112
Tests TAZYIN fixture classification, sub-categories, specs, and infrastructure counts
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestTazyinFixtureGroups:
    """Test TAZYIN fixture sub-category grouping"""
    
    def test_tazyin_api_returns_5_fixture_groups(self):
        """GET /api/systems/families/tazyin returns 5 fixture groups"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp is not None, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        groups = {}
        for f in fixtures:
            sub_cat = f.get('specs', {}).get('sub_category', 'Other')
            if sub_cat not in groups:
                groups[sub_cat] = []
            groups[sub_cat].append(f)
        
        # Verify 5 sub-categories exist
        expected_categories = [
            'Magnetic Spot Light',
            'Magnetic Linear Spot',
            'Magnetic Wall Washer',
            'Magnetic Linear Light',
            'Magnetic Pendant Light'
        ]
        
        for cat in expected_categories:
            assert cat in groups, f"Missing category: {cat}"
        
        print(f"Found {len(groups)} fixture groups: {list(groups.keys())}")
    
    def test_tazyin_magnetic_spot_light_count(self):
        """Magnetic Spot Light should have 9 products"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        spot_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Spot Light']
        
        assert len(spot_lights) == 9, f"Expected 9 Magnetic Spot Light, got {len(spot_lights)}"
    
    def test_tazyin_magnetic_linear_spot_count(self):
        """Magnetic Linear Spot should have 5 products"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        linear_spots = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Linear Spot']
        
        assert len(linear_spots) == 5, f"Expected 5 Magnetic Linear Spot, got {len(linear_spots)}"
    
    def test_tazyin_magnetic_wall_washer_count(self):
        """Magnetic Wall Washer should have 3 products"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        wall_washers = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Wall Washer']
        
        assert len(wall_washers) == 3, f"Expected 3 Magnetic Wall Washer, got {len(wall_washers)}"
    
    def test_tazyin_magnetic_linear_light_count(self):
        """Magnetic Linear Light should have 10 products"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        linear_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Linear Light']
        
        assert len(linear_lights) == 10, f"Expected 10 Magnetic Linear Light, got {len(linear_lights)}"
    
    def test_tazyin_magnetic_pendant_light_count(self):
        """Magnetic Pendant Light should have 6 products"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        pendant_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Pendant Light']
        
        assert len(pendant_lights) == 6, f"Expected 6 Magnetic Pendant Light, got {len(pendant_lights)}"


class TestTazyinProductSpecs:
    """Test TAZYIN products have correct specs from Excel"""
    
    def test_tazyin_fixtures_have_power_specs(self):
        """TAZYIN fixtures should have power field populated"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        
        fixtures_with_power = [f for f in fixtures if f.get('specs', {}).get('power')]
        assert len(fixtures_with_power) > 0, "No fixtures have power specs"
        
        # At least 80% should have power
        power_ratio = len(fixtures_with_power) / len(fixtures)
        assert power_ratio >= 0.8, f"Only {power_ratio*100:.0f}% of fixtures have power specs"
        print(f"{len(fixtures_with_power)}/{len(fixtures)} fixtures have power specs")
    
    def test_tazyin_fixtures_have_dimension_specs(self):
        """TAZYIN fixtures should have dimension field populated"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        
        fixtures_with_dim = [f for f in fixtures if f.get('specs', {}).get('dimension')]
        assert len(fixtures_with_dim) > 0, "No fixtures have dimension specs"
        
        # At least 80% should have dimensions
        dim_ratio = len(fixtures_with_dim) / len(fixtures)
        assert dim_ratio >= 0.8, f"Only {dim_ratio*100:.0f}% of fixtures have dimension specs"
        print(f"{len(fixtures_with_dim)}/{len(fixtures)} fixtures have dimension specs")


class TestTazyinInfrastructure:
    """Test TAZYIN infrastructure counts"""
    
    def test_tazyin_tracks_count(self):
        """TAZYIN should have 7 tracks"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        tracks = next((c for c in data['components'] if c['component_type'] == 'tracks'), {}).get('options', [])
        
        assert len(tracks) == 7, f"Expected 7 tracks, got {len(tracks)}"
    
    def test_tazyin_drivers_count(self):
        """TAZYIN should have 2 drivers"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        drivers = next((c for c in data['components'] if c['component_type'] == 'drivers'), {}).get('options', [])
        
        assert len(drivers) == 2, f"Expected 2 drivers, got {len(drivers)}"
    
    def test_tazyin_connectors_count(self):
        """TAZYIN should have 12 connectors"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        connectors = next((c for c in data['components'] if c['component_type'] == 'connectors'), {}).get('options', [])
        
        assert len(connectors) == 12, f"Expected 12 connectors, got {len(connectors)}"
    
    def test_tazyin_accessories_count(self):
        """TAZYIN should have 3 accessories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200
        
        data = response.json()
        accessories = next((c for c in data['components'] if c['component_type'] == 'accessories'), {}).get('options', [])
        
        assert len(accessories) == 3, f"Expected 3 accessories, got {len(accessories)}"


class TestOmniaRegression:
    """Regression tests for OMNIA - ensure no changes"""
    
    def test_omnia_has_3_fixture_groups(self):
        """OMNIA should still have 3 fixture groups: Spot(24), Linear(4), Pendant(6)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        
        groups = {}
        for f in fixtures:
            sub_cat = f.get('specs', {}).get('sub_category', 'Other')
            if sub_cat not in groups:
                groups[sub_cat] = []
            groups[sub_cat].append(f)
        
        assert len(groups) == 3, f"Expected 3 groups, got {len(groups)}: {list(groups.keys())}"
        
        # Verify counts
        spot_count = len(groups.get('Magnetic Spot Light', []))
        linear_count = len(groups.get('Magnetic Linear Light', []))
        pendant_count = len(groups.get('Magnetic Pendant Light', []))
        
        assert spot_count == 24, f"Expected 24 Spot Light, got {spot_count}"
        assert linear_count == 4, f"Expected 4 Linear Light, got {linear_count}"
        assert pendant_count == 6, f"Expected 6 Pendant Light, got {pendant_count}"


class TestIlumeDimRegression:
    """Regression tests for ILUME-DIM"""
    
    def test_ilume_dim_api_works(self):
        """ILUME-DIM API should return valid data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get('family_name') == 'ILUME-DIM'
        
        fixtures = next((c for c in data['components'] if c['component_type'] == 'fixtures'), {}).get('options', [])
        assert len(fixtures) > 0, "ILUME-DIM should have fixtures"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
