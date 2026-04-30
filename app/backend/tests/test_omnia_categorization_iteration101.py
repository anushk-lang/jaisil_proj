"""
Test OMNIA Categorization Fix - Iteration 101
Tests that OMNIA luminaires are properly categorized into Spot Light and Linear Light,
and that connectors/tracks/accessories are NOT mixed into fixtures.
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestOMNIACategorization:
    """Tests for OMNIA family categorization fix"""
    
    def test_omnia_api_returns_200(self):
        """OMNIA family API should return 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: OMNIA API returns 200")
    
    def test_omnia_fixtures_count_is_31(self):
        """OMNIA should have exactly 31 fixtures (27 Spot + 4 Linear)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        fixtures = counts.get('fixtures', 0)
        assert fixtures == 31, f"Expected 31 fixtures, got {fixtures}"
        print(f"PASS: OMNIA has {fixtures} fixtures")
    
    def test_omnia_spot_light_count_is_27(self):
        """OMNIA should have 27 Magnetic Spot Light fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        spot_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Spot Light']
        assert len(spot_lights) == 27, f"Expected 27 Magnetic Spot Light, got {len(spot_lights)}"
        print(f"PASS: OMNIA has {len(spot_lights)} Magnetic Spot Light fixtures")
    
    def test_omnia_linear_light_count_is_4(self):
        """OMNIA should have 4 Magnetic Linear Light fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        linear_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Linear Light']
        assert len(linear_lights) == 4, f"Expected 4 Magnetic Linear Light, got {len(linear_lights)}"
        print(f"PASS: OMNIA has {len(linear_lights)} Magnetic Linear Light fixtures")
    
    def test_omnia_connectors_count_is_8(self):
        """OMNIA should have exactly 8 connectors"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        connectors = counts.get('connectors', 0)
        assert connectors == 8, f"Expected 8 connectors, got {connectors}"
        print(f"PASS: OMNIA has {connectors} connectors")
    
    def test_omnia_tracks_count_is_6(self):
        """OMNIA should have exactly 6 tracks"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        tracks = counts.get('tracks', 0)
        assert tracks == 6, f"Expected 6 tracks, got {tracks}"
        print(f"PASS: OMNIA has {tracks} tracks")
    
    def test_omnia_drivers_count_is_6(self):
        """OMNIA should have exactly 6 drivers (not 30)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        drivers = counts.get('drivers', 0)
        assert drivers == 6, f"Expected 6 drivers, got {drivers}"
        print(f"PASS: OMNIA has {drivers} drivers")
    
    def test_omnia_no_connectors_in_fixtures(self):
        """Connector products should NOT appear in fixtures section"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        connector_skus = ['LBMGA120', 'LBMGA121', 'LBMGA112', 'LBMGA113', 'LBMGA114', 'LBMGA115', 'LBMGA116', 'LBMGA123']
        
        found_connectors = []
        for f in fixtures:
            base_code = f.get('base_code', '')
            if any(sku in base_code for sku in connector_skus):
                found_connectors.append(base_code)
        
        assert len(found_connectors) == 0, f"Connector products found in fixtures: {found_connectors}"
        print("PASS: No connector products in fixtures section")
    
    def test_omnia_no_tracks_in_fixtures(self):
        """Track products should NOT appear in fixtures section"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        track_skus = ['LBMGA108', 'LBMGA109', 'LBMGA110', 'LBMGA111', 'LBMGA128', 'LBMGA129']
        
        found_tracks = []
        for f in fixtures:
            base_code = f.get('base_code', '')
            if any(sku in base_code for sku in track_skus):
                found_tracks.append(base_code)
        
        assert len(found_tracks) == 0, f"Track products found in fixtures: {found_tracks}"
        print("PASS: No track products in fixtures section")


class TestILUMEDIMNoRegression:
    """Tests to ensure ILUME-DIM is not affected by OMNIA changes"""
    
    def test_ilume_dim_api_returns_200(self):
        """ILUME-DIM family API should return 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: ILUME-DIM API returns 200")
    
    def test_ilume_dim_fixtures_count_is_30(self):
        """ILUME-DIM should have exactly 30 fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        fixtures = counts.get('fixtures', 0)
        assert fixtures == 30, f"Expected 30 fixtures, got {fixtures}"
        print(f"PASS: ILUME-DIM has {fixtures} fixtures")
    
    def test_ilume_dim_spot_light_count_is_10(self):
        """ILUME-DIM should have 10 Spot Light fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        spot_lights = [f for f in fixtures if 'Spot' in (f.get('specs', {}).get('sub_category') or '')]
        assert len(spot_lights) == 10, f"Expected 10 Spot Light, got {len(spot_lights)}"
        print(f"PASS: ILUME-DIM has {len(spot_lights)} Spot Light fixtures")
    
    def test_ilume_dim_linear_light_count_is_20(self):
        """ILUME-DIM should have 20 Linear Light fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        data = response.json()
        components = data.get('components', [])
        fixtures_comp = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures_comp, "Fixtures component not found"
        
        fixtures = fixtures_comp.get('options', [])
        linear_lights = [f for f in fixtures if 'Lin' in (f.get('specs', {}).get('sub_category') or '')]
        assert len(linear_lights) == 20, f"Expected 20 Linear Light, got {len(linear_lights)}"
        print(f"PASS: ILUME-DIM has {len(linear_lights)} Linear Light fixtures")
    
    def test_ilume_dim_tracks_count_is_6(self):
        """ILUME-DIM should have exactly 6 tracks"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        tracks = counts.get('tracks', 0)
        assert tracks == 6, f"Expected 6 tracks, got {tracks}"
        print(f"PASS: ILUME-DIM has {tracks} tracks")
    
    def test_ilume_dim_drivers_count_is_3(self):
        """ILUME-DIM should have exactly 3 drivers"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        drivers = counts.get('drivers', 0)
        assert drivers == 3, f"Expected 3 drivers, got {drivers}"
        print(f"PASS: ILUME-DIM has {drivers} drivers")
    
    def test_ilume_dim_connectors_count_is_14(self):
        """ILUME-DIM should have exactly 14 connectors"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        connectors = counts.get('connectors', 0)
        assert connectors == 14, f"Expected 14 connectors, got {connectors}"
        print(f"PASS: ILUME-DIM has {connectors} connectors")


class TestConfiguratorsWork:
    """Tests to ensure both configurators are accessible"""
    
    def test_omnia_configurator_endpoint(self):
        """OMNIA configurator data should be accessible"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        data = response.json()
        # Check presets exist
        presets = data.get('presets', [])
        assert len(presets) > 0, "OMNIA should have presets for configurator"
        print(f"PASS: OMNIA configurator has {len(presets)} presets")
    
    def test_ilume_dim_configurator_endpoint(self):
        """ILUME-DIM configurator data should be accessible"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        data = response.json()
        # Check presets exist
        presets = data.get('presets', [])
        assert len(presets) > 0, "ILUME-DIM should have presets for configurator"
        print(f"PASS: ILUME-DIM configurator has {len(presets)} presets")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
