"""
ILUME-DIM Systems API Tests
Tests the systems API endpoints for the ILUME-DIM magnetic track lighting system family
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSystemsFamiliesEndpoint:
    """Test GET /api/systems/families - List all system families"""
    
    def test_families_list_returns_200(self):
        """Verify families list endpoint returns success"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ GET /api/systems/families returns 200")
    
    def test_families_list_contains_ilume_dim(self):
        """Verify ILUME-DIM family is in the list"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        data = response.json()
        
        assert 'families' in data, "Response missing 'families' key"
        family_names = [f['family_name'] for f in data['families']]
        assert 'ILUME-DIM' in family_names, f"ILUME-DIM not found in families: {family_names}"
        print("✓ ILUME-DIM present in families list")
    
    def test_ilume_dim_has_component_counts(self):
        """Verify ILUME-DIM family has proper component counts in list"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        data = response.json()
        
        ilume_family = next((f for f in data['families'] if f['family_name'] == 'ILUME-DIM'), None)
        assert ilume_family is not None, "ILUME-DIM family not found"
        
        counts = ilume_family.get('counts', {})
        assert 'fixtures' in counts, "Missing fixtures count"
        assert 'tracks' in counts, "Missing tracks count"
        assert counts['fixtures'] > 0, f"Expected fixtures > 0, got {counts['fixtures']}"
        print(f"✓ ILUME-DIM has fixtures: {counts['fixtures']}, tracks: {counts['tracks']}")


class TestIlumeDimFamilyDetail:
    """Test GET /api/systems/families/ILUME-DIM - Family detail endpoint"""
    
    def test_ilume_dim_detail_returns_200(self):
        """Verify ILUME-DIM detail endpoint returns success"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ GET /api/systems/families/ILUME-DIM returns 200")
    
    def test_ilume_dim_detail_has_correct_structure(self):
        """Verify response has required fields"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        assert 'family_name' in data, "Missing family_name"
        assert 'metadata' in data, "Missing metadata"
        assert 'components' in data, "Missing components array"
        assert data['family_name'] == 'ILUME-DIM', f"Expected ILUME-DIM, got {data['family_name']}"
        print("✓ Response structure is correct")
    
    def test_ilume_dim_has_all_5_component_types(self):
        """Verify all 5 component types are present: fixtures, tracks, drivers, connectors, accessories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        component_types = [c['component_type'] for c in data['components']]
        expected_types = ['fixtures', 'tracks', 'drivers', 'connectors', 'accessories']
        
        for ctype in expected_types:
            assert ctype in component_types, f"Missing component type: {ctype}"
        
        print(f"✓ All 5 component types present: {component_types}")
    
    def test_ilume_dim_component_counts_non_zero(self):
        """Verify all components have non-zero counts"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        counts = data['metadata']['counts']
        assert counts['fixtures'] > 0, f"Fixtures should be > 0, got {counts['fixtures']}"
        assert counts['tracks'] > 0, f"Tracks should be > 0, got {counts['tracks']}"
        assert counts['drivers'] > 0, f"Drivers should be > 0, got {counts['drivers']}"
        assert counts['connectors'] > 0, f"Connectors should be > 0, got {counts['connectors']}"
        assert counts['accessories'] > 0, f"Accessories should be > 0, got {counts['accessories']}"
        
        print(f"✓ All component counts > 0: fixtures={counts['fixtures']}, tracks={counts['tracks']}, drivers={counts['drivers']}, connectors={counts['connectors']}, accessories={counts['accessories']}")


class TestIlumeDimTracks:
    """Test ILUME-DIM track components"""
    
    def test_ilume_dim_has_6_tracks(self):
        """Verify ILUME-DIM has exactly 6 tracks (3 Recessed + 3 Surface)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        tracks_component = next((c for c in data['components'] if c['component_type'] == 'tracks'), None)
        assert tracks_component is not None, "Tracks component not found"
        
        track_count = len(tracks_component['options'])
        assert track_count == 6, f"Expected 6 tracks, got {track_count}"
        print(f"✓ ILUME-DIM has exactly 6 tracks")
    
    def test_tracks_include_recessed_and_surface(self):
        """Verify tracks include both Recessed and Surface mounting types"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        tracks_component = next((c for c in data['components'] if c['component_type'] == 'tracks'), None)
        tracks = tracks_component['options']
        
        # Check mounting types
        recessed_count = sum(1 for t in tracks if 'Recessed' in (t['specs'].get('mounting_type') or ''))
        surface_count = sum(1 for t in tracks if 'Surface' in (t['specs'].get('mounting_type') or ''))
        
        assert recessed_count == 3, f"Expected 3 Recessed tracks, got {recessed_count}"
        assert surface_count == 3, f"Expected 3 Surface tracks, got {surface_count}"
        print(f"✓ Tracks include 3 Recessed and 3 Surface mounting types")
    
    def test_tracks_have_mounting_type_info(self):
        """Verify each track has mounting_type in specs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        tracks_component = next((c for c in data['components'] if c['component_type'] == 'tracks'), None)
        
        for track in tracks_component['options']:
            mount_type = track['specs'].get('mounting_type')
            assert mount_type is not None and mount_type != '', f"Track {track['name'][:50]} missing mounting_type"
        
        print(f"✓ All tracks have mounting_type info")


class TestIlumeDimDrivers:
    """Test ILUME-DIM driver components"""
    
    def test_ilume_dim_has_3_drivers(self):
        """Verify ILUME-DIM has 3 drivers (100W, 200W, 250W)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        drivers_component = next((c for c in data['components'] if c['component_type'] == 'drivers'), None)
        assert drivers_component is not None, "Drivers component not found"
        
        driver_count = len(drivers_component['options'])
        assert driver_count == 3, f"Expected 3 drivers, got {driver_count}"
        print(f"✓ ILUME-DIM has exactly 3 drivers")
    
    def test_drivers_have_correct_wattages(self):
        """Verify drivers include 100W, 200W, 250W DALI"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        drivers_component = next((c for c in data['components'] if c['component_type'] == 'drivers'), None)
        drivers = drivers_component['options']
        
        wattages = [d['specs'].get('power', '') for d in drivers]
        
        assert any('100W' in w for w in wattages), f"Missing 100W driver, got: {wattages}"
        assert any('200W' in w for w in wattages), f"Missing 200W driver, got: {wattages}"
        assert any('250W' in w for w in wattages), f"Missing 250W driver, got: {wattages}"
        print(f"✓ Drivers include 100W, 200W, 250W: {wattages}")


class TestIlumeDimFixtures:
    """Test ILUME-DIM fixture components with enriched data"""
    
    def test_fixtures_have_sub_category(self):
        """Verify fixtures include sub_category from Excel data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        # Check at least some fixtures have sub_category
        fixtures_with_subcategory = [f for f in fixtures if f['specs'].get('sub_category')]
        assert len(fixtures_with_subcategory) > 0, "No fixtures have sub_category"
        
        # Verify sub_categories include expected values
        sub_categories = set(f['specs']['sub_category'] for f in fixtures_with_subcategory)
        print(f"✓ Fixtures have sub_categories: {sub_categories}")
    
    def test_fixtures_have_power_specs(self):
        """Verify fixtures include power from Excel data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        fixtures_with_power = [f for f in fixtures if f['specs'].get('power')]
        assert len(fixtures_with_power) > 0, "No fixtures have power specs"
        
        # Sample some power values
        sample_powers = [f['specs']['power'] for f in fixtures_with_power[:5]]
        print(f"✓ Fixtures have power specs. Sample: {sample_powers}")
    
    def test_fixtures_have_dimensions(self):
        """Verify fixtures include dimension from Excel data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        fixtures_with_dimension = [f for f in fixtures if f['specs'].get('dimension')]
        assert len(fixtures_with_dimension) > 0, "No fixtures have dimension"
        
        sample_dims = [f['specs']['dimension'] for f in fixtures_with_dimension[:5]]
        print(f"✓ Fixtures have dimensions. Sample: {sample_dims}")
    
    def test_fixtures_include_linear_and_spot_lights(self):
        """Verify fixtures include both linear_light and spot_light component types"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ILUME-DIM")
        data = response.json()
        
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        fixtures = fixtures_component['options']
        
        comp_types = set(f['specs'].get('component_type') for f in fixtures if f['specs'].get('component_type'))
        
        assert 'linear_light' in comp_types, f"Missing linear_light, got: {comp_types}"
        assert 'spot_light' in comp_types, f"Missing spot_light, got: {comp_types}"
        print(f"✓ Fixtures include both linear_light and spot_light: {comp_types}")


class TestCaseInsensitiveFamilyLookup:
    """Test that family lookup is case-insensitive"""
    
    def test_lowercase_family_name(self):
        """Verify lowercase family name works"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200, f"Expected 200 for lowercase, got {response.status_code}"
        print("✓ Lowercase 'ilume-dim' returns 200")
    
    def test_mixed_case_family_name(self):
        """Verify mixed case family name works"""
        response = requests.get(f"{BASE_URL}/api/systems/families/Ilume-Dim")
        assert response.status_code == 200, f"Expected 200 for mixed case, got {response.status_code}"
        print("✓ Mixed case 'Ilume-Dim' returns 200")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
