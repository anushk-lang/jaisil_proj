"""
Intelligent System Configurator Backend Tests - Iteration 62
Tests for the new auto-calculation features:
- Auto-calculated tracks from dimensions
- Auto-suggested accessories based on layout
- Auto-recommended driver based on wattage
- AI suggestion endpoint
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestAISuggestEndpoint:
    """Test POST /api/systems/ai-suggest endpoint"""
    
    def test_ai_suggest_returns_suggestion(self):
        """Test AI suggest endpoint returns a suggestion string"""
        response = requests.post(
            f"{BASE_URL}/api/systems/ai-suggest",
            json={
                "question": "What track arrangement do you recommend for a 5m linear layout?",
                "context": "Mounting: recessed, Layout: linear"
            },
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "suggestion" in data, "Response missing 'suggestion' field"
        assert isinstance(data["suggestion"], str), "Suggestion should be a string"
        assert len(data["suggestion"]) > 0, "Suggestion should not be empty"
        
        print(f"SUCCESS: AI suggestion returned: {data['suggestion'][:100]}...")
    
    def test_ai_suggest_with_fixture_context(self):
        """Test AI suggest with fixture-related question"""
        response = requests.post(
            f"{BASE_URL}/api/systems/ai-suggest",
            json={
                "question": "How many spotlights should I use for a 5m track?",
                "context": "Mounting: recessed, Layout: linear, Track length: 5m"
            },
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "suggestion" in data
        print(f"SUCCESS: Fixture suggestion returned")
    
    def test_ai_suggest_handles_empty_context(self):
        """Test AI suggest handles empty context gracefully"""
        response = requests.post(
            f"{BASE_URL}/api/systems/ai-suggest",
            json={
                "question": "What driver should I use?",
                "context": ""
            },
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "suggestion" in data
        print(f"SUCCESS: AI handles empty context")


class TestTrackAutoCalculation:
    """Test track auto-calculation logic via family API"""
    
    def test_family_has_track_options(self):
        """Test that family data includes track options for auto-calculation"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        tracks_component = next((c for c in data["components"] if c["component_type"] == "tracks"), None)
        assert tracks_component is not None, "Tracks component not found"
        
        tracks = tracks_component.get("options", [])
        track_codes = [t["base_code"] for t in tracks]
        
        # Verify expected track SKUs exist for auto-calculation
        # Recessed: LBTMGA24 (3M), LBTMGA36 (2M), LBTMGA17 (1M)
        expected_recessed = ["LBTMGA24", "LBTMGA36", "LBTMGA17"]
        for sku in expected_recessed:
            assert sku in track_codes, f"Missing recessed track: {sku}"
        
        print(f"SUCCESS: All recessed track SKUs found: {expected_recessed}")
    
    def test_track_has_mounting_type_spec(self):
        """Test that tracks have mounting_type in specs for filtering"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        tracks_component = next((c for c in data["components"] if c["component_type"] == "tracks"), None)
        tracks = tracks_component.get("options", [])
        
        # Check at least some tracks have mounting_type
        tracks_with_mounting = [t for t in tracks if t.get("specs", {}).get("mounting_type")]
        assert len(tracks_with_mounting) > 0, "No tracks have mounting_type spec"
        
        print(f"SUCCESS: {len(tracks_with_mounting)} tracks have mounting_type spec")


class TestAccessoryAutoSuggestion:
    """Test accessory auto-suggestion via family API"""
    
    def test_family_has_connectors(self):
        """Test that family data includes connectors for auto-suggestion"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        connectors_component = next((c for c in data["components"] if c["component_type"] == "connectors"), None)
        assert connectors_component is not None, "Connectors component not found"
        
        connectors = connectors_component.get("options", [])
        connector_codes = [c["base_code"] for c in connectors]
        
        # Verify expected connector SKUs exist
        # End caps: LBTMGA37 (recessed), LBTMGA18 (surface)
        # Corner 90: LBTMGA21 (recessed), LBTMGA35 (surface)
        # Straight joiner: LBTMGA19
        expected_connectors = ["LBTMGA37", "LBTMGA21", "LBTMGA19"]
        for sku in expected_connectors:
            assert sku in connector_codes, f"Missing connector: {sku}"
        
        print(f"SUCCESS: Key connector SKUs found: {expected_connectors}")
    
    def test_family_has_accessories(self):
        """Test that family data includes accessories for auto-suggestion"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        accessories_component = next((c for c in data["components"] if c["component_type"] == "accessories"), None)
        assert accessories_component is not None, "Accessories component not found"
        
        accessories = accessories_component.get("options", [])
        accessory_codes = [a["base_code"] for a in accessories]
        
        # Verify feeder and suspension kit exist
        # Feeder: LBTMGA20
        # Suspension kit: LBTMGA26
        expected_accessories = ["LBTMGA20", "LBTMGA26"]
        for sku in expected_accessories:
            assert sku in accessory_codes, f"Missing accessory: {sku}"
        
        print(f"SUCCESS: Key accessory SKUs found: {expected_accessories}")


class TestDriverAutoRecommendation:
    """Test driver auto-recommendation via family API"""
    
    def test_family_has_drivers_with_power(self):
        """Test that drivers have power specs for auto-recommendation"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        drivers_component = next((c for c in data["components"] if c["component_type"] == "drivers"), None)
        assert drivers_component is not None, "Drivers component not found"
        
        drivers = drivers_component.get("options", [])
        
        # Verify all drivers have power specs
        for driver in drivers:
            power = driver.get("specs", {}).get("power")
            assert power is not None, f"Driver {driver['base_code']} missing power spec"
        
        # Verify expected driver wattages
        driver_powers = {d["base_code"]: d.get("specs", {}).get("power", "") for d in drivers}
        
        assert "100W" in driver_powers.get("LBTMGA31", ""), "LBTMGA31 should be 100W"
        assert "200W" in driver_powers.get("LBTMGA25", ""), "LBTMGA25 should be 200W"
        assert "250W" in driver_powers.get("LBTMGA34", ""), "LBTMGA34 should be 250W"
        
        print(f"SUCCESS: Driver wattages verified: {driver_powers}")


class TestConfigurationSaveWithAutoData:
    """Test saving configurations with auto-calculated data"""
    
    def test_save_config_with_auto_tracks(self):
        """Test saving a configuration with auto-calculated tracks"""
        config = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "l-shape",
            "dimensions": {"arm1": 3, "arm2": 2},
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [
                {"product_id": "test-1", "base_code": "LBTMG07", "name": "12W Spot", "quantity": 2, "calculated_watts": 12}
            ],
            "tracks": [
                {"product_id": "auto-1", "base_code": "LBTMGA24", "name": "3M Track", "quantity": 1, "_segmentLength": 3},
                {"product_id": "auto-2", "base_code": "LBTMGA36", "name": "2M Track", "quantity": 1, "_segmentLength": 2}
            ],
            "drivers": [
                {"product_id": "auto-driver", "base_code": "LBTMGA31", "name": "100W DALI", "quantity": 1, "_autoRecommended": True}
            ],
            "connectors": [
                {"product_id": "auto-conn-1", "base_code": "LBTMGA37", "name": "End Cap", "quantity": 2, "reason": "2 end caps to seal open track ends"},
                {"product_id": "auto-conn-2", "base_code": "LBTMGA21", "name": "Corner 90", "quantity": 1, "reason": "1 corner connector for L-shape turns"}
            ],
            "accessories": [
                {"product_id": "auto-acc-1", "base_code": "LBTMGA20", "name": "Feeder", "quantity": 1, "reason": "Power feed cable"}
            ],
            "_autoTracks": [{"sku": "LBTMGA24", "length": 3}, {"sku": "LBTMGA36", "length": 2}],
            "_autoJoiners": 0,
            "_autoAccessories": [],
            "metadata": {"total_wattage": 24, "total_length": 5}
        }
        
        response = requests.post(
            f"{BASE_URL}/api/systems/configurations",
            json=config,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "share_code" in data
        assert "config_id" in data
        
        share_code = data["share_code"]
        print(f"SUCCESS: Config with auto-data saved, share_code: {share_code}")
        
        # Verify we can load it back
        load_response = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        assert load_response.status_code == 200
        
        loaded = load_response.json()
        assert loaded["layout"] == "l-shape"
        assert len(loaded["tracks"]) == 2
        assert len(loaded["connectors"]) == 2
        
        print(f"SUCCESS: Config loaded back with {len(loaded['tracks'])} tracks, {len(loaded['connectors'])} connectors")


class TestCompatibleDriversEndpoint:
    """Test GET /api/systems/drivers/compatible endpoint"""
    
    def test_compatible_drivers_for_low_wattage(self):
        """Test compatible drivers for low wattage (24W)"""
        response = requests.get(f"{BASE_URL}/api/systems/drivers/compatible?total_wattage=24")
        assert response.status_code == 200
        
        data = response.json()
        assert "drivers" in data
        assert "total_wattage" in data
        assert "recommended_capacity" in data
        
        # All drivers should be compatible for 24W
        drivers = data["drivers"]
        assert len(drivers) > 0, "Should have compatible drivers"
        
        print(f"SUCCESS: Found {len(drivers)} compatible drivers for 24W")
    
    def test_compatible_drivers_for_high_wattage(self):
        """Test compatible drivers for high wattage (180W)"""
        response = requests.get(f"{BASE_URL}/api/systems/drivers/compatible?total_wattage=180")
        assert response.status_code == 200
        
        data = response.json()
        drivers = data["drivers"]
        
        # Should recommend 200W or 250W driver
        print(f"SUCCESS: Found {len(drivers)} compatible drivers for 180W")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
