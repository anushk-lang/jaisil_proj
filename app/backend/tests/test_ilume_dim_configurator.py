"""
ILUME-DIM Configurator Backend Tests
Tests for the magnetic track lighting system configurator API
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestIlumeDimFamilyAPI:
    """Test the family detail API for ILUME-DIM system"""
    
    def test_family_endpoint_returns_data(self):
        """Test GET /api/systems/families/ilume-dim returns family data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "family_name" in data
        assert data["family_name"] == "ILUME-DIM"
        print(f"SUCCESS: Family endpoint returns ILUME-DIM data")
    
    def test_family_has_5_component_types(self):
        """Test that family data includes all 5 component types"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get("components", [])
        component_types = [c["component_type"] for c in components]
        
        expected_types = ["fixtures", "tracks", "drivers", "connectors", "accessories"]
        for expected in expected_types:
            assert expected in component_types, f"Missing component type: {expected}"
        
        print(f"SUCCESS: All 5 component types present: {component_types}")
    
    def test_fixtures_count(self):
        """Test that fixtures count is 163"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures_component = next((c for c in data["components"] if c["component_type"] == "fixtures"), None)
        assert fixtures_component is not None
        
        fixtures_count = len(fixtures_component.get("options", []))
        assert fixtures_count == 163, f"Expected 163 fixtures, got {fixtures_count}"
        print(f"SUCCESS: Fixtures count is {fixtures_count}")
    
    def test_tracks_count(self):
        """Test that tracks count is 6 total"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        tracks_component = next((c for c in data["components"] if c["component_type"] == "tracks"), None)
        assert tracks_component is not None
        
        tracks = tracks_component.get("options", [])
        tracks_count = len(tracks)
        assert tracks_count == 6, f"Expected 6 tracks, got {tracks_count}"
        print(f"SUCCESS: Tracks count is {tracks_count}")
        
        # Print track base codes for verification
        track_codes = [t["base_code"] for t in tracks]
        print(f"Track base codes: {track_codes}")
    
    def test_drivers_are_family_specific(self):
        """Test that drivers are ILUME-DIM specific (LBTMGA25, LBTMGA34, LBTMGA31)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        drivers_component = next((c for c in data["components"] if c["component_type"] == "drivers"), None)
        assert drivers_component is not None
        
        drivers = drivers_component.get("options", [])
        driver_codes = [d["base_code"] for d in drivers]
        
        # Should have 3 family-specific drivers
        assert len(drivers) == 3, f"Expected 3 drivers, got {len(drivers)}"
        
        # Check for expected driver codes
        expected_drivers = ["LBTMGA25", "LBTMGA34", "LBTMGA31"]
        for expected in expected_drivers:
            assert expected in driver_codes, f"Missing expected driver: {expected}"
        
        # Should NOT have generic LUMITRONIX drivers
        for code in driver_codes:
            assert "LUMITRONIX" not in code.upper(), f"Found generic driver: {code}"
        
        print(f"SUCCESS: Family-specific drivers found: {driver_codes}")
    
    def test_connectors_count(self):
        """Test that connectors count is 27"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        connectors_component = next((c for c in data["components"] if c["component_type"] == "connectors"), None)
        assert connectors_component is not None
        
        connectors_count = len(connectors_component.get("options", []))
        assert connectors_count == 27, f"Expected 27 connectors, got {connectors_count}"
        print(f"SUCCESS: Connectors count is {connectors_count}")
    
    def test_accessories_count(self):
        """Test that accessories count is 85"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        accessories_component = next((c for c in data["components"] if c["component_type"] == "accessories"), None)
        assert accessories_component is not None
        
        accessories_count = len(accessories_component.get("options", []))
        assert accessories_count == 85, f"Expected 85 accessories, got {accessories_count}"
        print(f"SUCCESS: Accessories count is {accessories_count}")
    
    def test_metadata_counts_match(self):
        """Test that metadata counts match component option counts"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        metadata = data.get("metadata", {})
        counts = metadata.get("counts", {})
        
        # Verify metadata counts
        assert counts.get("fixtures") == 163, f"Metadata fixtures count mismatch"
        assert counts.get("tracks") == 6, f"Metadata tracks count mismatch"
        assert counts.get("drivers") == 3, f"Metadata drivers count mismatch"
        assert counts.get("connectors") == 27, f"Metadata connectors count mismatch"
        assert counts.get("accessories") == 85, f"Metadata accessories count mismatch"
        
        print(f"SUCCESS: Metadata counts match: {counts}")


class TestTrackFiltering:
    """Test track filtering by mounting type"""
    
    def test_recessed_tracks_exist(self):
        """Test that recessed tracks exist in the data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        tracks_component = next((c for c in data["components"] if c["component_type"] == "tracks"), None)
        tracks = tracks_component.get("options", [])
        
        # Check for recessed tracks
        recessed_tracks = [t for t in tracks if "recessed" in (t.get("specs", {}).get("mounting_type", "") or "").lower()]
        print(f"Recessed tracks found: {[t['base_code'] for t in recessed_tracks]}")
        
        # Should have recessed tracks
        assert len(recessed_tracks) >= 3, f"Expected at least 3 recessed tracks, got {len(recessed_tracks)}"
        print(f"SUCCESS: Found {len(recessed_tracks)} recessed tracks")
    
    def test_surface_tracks_exist(self):
        """Test that surface tracks exist in the data"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        tracks_component = next((c for c in data["components"] if c["component_type"] == "tracks"), None)
        tracks = tracks_component.get("options", [])
        
        # Check for surface tracks
        surface_tracks = [t for t in tracks if "surface" in (t.get("specs", {}).get("mounting_type", "") or "").lower()]
        print(f"Surface tracks found: {[t['base_code'] for t in surface_tracks]}")
        
        # Should have surface tracks
        assert len(surface_tracks) >= 3, f"Expected at least 3 surface tracks, got {len(surface_tracks)}"
        print(f"SUCCESS: Found {len(surface_tracks)} surface tracks")


class TestFixtureData:
    """Test fixture data structure"""
    
    def test_fixture_has_required_fields(self):
        """Test that fixtures have required fields for configurator"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures_component = next((c for c in data["components"] if c["component_type"] == "fixtures"), None)
        fixtures = fixtures_component.get("options", [])
        
        # Check first fixture has required fields
        fixture = fixtures[0]
        required_fields = ["product_id", "base_code", "name", "specs"]
        for field in required_fields:
            assert field in fixture, f"Missing required field: {field}"
        
        # Check specs has power for wattage calculation
        specs = fixture.get("specs", {})
        assert "power" in specs, "Fixture specs missing power field"
        
        print(f"SUCCESS: Fixture has required fields: {list(fixture.keys())}")
    
    def test_fixture_lbtmg07_exists(self):
        """Test that LBTMG07 12W spot light exists"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures_component = next((c for c in data["components"] if c["component_type"] == "fixtures"), None)
        fixtures = fixtures_component.get("options", [])
        
        lbtmg07 = next((f for f in fixtures if f["base_code"] == "LBTMG07"), None)
        assert lbtmg07 is not None, "LBTMG07 fixture not found"
        
        # Verify it's a 12W spot light
        assert "12W" in lbtmg07.get("specs", {}).get("power", ""), "LBTMG07 should be 12W"
        assert "spot" in lbtmg07.get("specs", {}).get("sub_category", "").lower(), "LBTMG07 should be a spot light"
        
        print(f"SUCCESS: LBTMG07 found with power: {lbtmg07['specs']['power']}")


class TestDriverData:
    """Test driver data structure"""
    
    def test_driver_has_power_specs(self):
        """Test that drivers have power specifications"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        drivers_component = next((c for c in data["components"] if c["component_type"] == "drivers"), None)
        drivers = drivers_component.get("options", [])
        
        for driver in drivers:
            specs = driver.get("specs", {})
            power = specs.get("power")
            # Power should exist and contain wattage
            assert power is not None, f"Driver {driver['base_code']} missing power spec"
            print(f"Driver {driver['base_code']}: {power}")
        
        print(f"SUCCESS: All drivers have power specifications")
    
    def test_driver_wattages(self):
        """Test that drivers have expected wattages (200W, 250W, 100W)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        drivers_component = next((c for c in data["components"] if c["component_type"] == "drivers"), None)
        drivers = drivers_component.get("options", [])
        
        driver_powers = {}
        for driver in drivers:
            power = driver.get("specs", {}).get("power", "")
            driver_powers[driver["base_code"]] = power
        
        # Check expected wattages
        expected_wattages = {"LBTMGA25": "200W", "LBTMGA34": "250W", "LBTMGA31": "100W"}
        for code, expected_power in expected_wattages.items():
            if code in driver_powers:
                assert expected_power in driver_powers[code], f"{code} should have {expected_power}"
        
        print(f"SUCCESS: Driver wattages verified: {driver_powers}")


class TestConfigurationSaveLoad:
    """Test configuration save and load functionality"""
    
    def test_save_configuration(self):
        """Test POST /api/systems/configurations saves and returns share_code"""
        config = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "linear",
            "bodyFinish": "black",
            "fixtures": [
                {"product_id": "test-fixture-1", "base_code": "LBTMG07", "name": "Test Fixture", "quantity": 2}
            ],
            "tracks": [
                {"product_id": "test-track-1", "base_code": "LBTMGA24", "name": "3M Track", "quantity": 1}
            ],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 24, "total_length": 3}
        }
        
        response = requests.post(
            f"{BASE_URL}/api/systems/configurations",
            json=config,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "share_code" in data, "Response missing share_code"
        assert "config_id" in data, "Response missing config_id"
        
        share_code = data["share_code"]
        assert len(share_code) == 8, f"Share code should be 8 characters, got {len(share_code)}"
        
        print(f"SUCCESS: Configuration saved with share_code: {share_code}")
        return share_code
    
    def test_load_configuration(self):
        """Test GET /api/systems/configurations/{share_code} loads saved config"""
        # First save a configuration
        config = {
            "family": "ILUME-DIM",
            "mountingType": "surface",
            "layout": "l-shape",
            "bodyFinish": "white",
            "fixtures": [{"product_id": "test-1", "base_code": "TEST01", "name": "Test", "quantity": 1}],
            "tracks": [],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 12, "total_length": 2}
        }
        
        save_response = requests.post(
            f"{BASE_URL}/api/systems/configurations",
            json=config,
            headers={"Content-Type": "application/json"}
        )
        assert save_response.status_code == 200
        share_code = save_response.json()["share_code"]
        
        # Now load it
        load_response = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        assert load_response.status_code == 200, f"Expected 200, got {load_response.status_code}"
        
        loaded_config = load_response.json()
        assert loaded_config["family"] == "ILUME-DIM"
        assert loaded_config["mounting_type"] == "surface"
        assert loaded_config["layout"] == "l-shape"
        assert loaded_config["body_finish"] == "white"
        
        print(f"SUCCESS: Configuration loaded successfully")
    
    def test_load_nonexistent_configuration(self):
        """Test loading a non-existent configuration returns 404"""
        response = requests.get(f"{BASE_URL}/api/systems/configurations/NOTEXIST")
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print(f"SUCCESS: Non-existent config returns 404")


class TestFamiliesListAPI:
    """Test the families list API"""
    
    def test_families_list_endpoint(self):
        """Test GET /api/systems/families returns list of families"""
        response = requests.get(f"{BASE_URL}/api/systems/families?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "families" in data
        assert "total" in data
        
        families = data["families"]
        assert len(families) > 0, "No families returned"
        
        # Check ILUME-DIM is in the list
        ilume_dim = next((f for f in families if f["family_name"] == "ILUME-DIM"), None)
        assert ilume_dim is not None, "ILUME-DIM not found in families list"
        
        print(f"SUCCESS: Families list returned {len(families)} families")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
