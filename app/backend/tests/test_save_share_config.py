"""
Test Save & Share Configuration Feature
Tests POST /api/systems/configurations and GET /api/systems/configurations/{share_code}
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL')


class TestSaveAndShareConfiguration:
    """Tests for saving and retrieving shared configurations"""

    def test_save_configuration_returns_share_code(self):
        """POST /api/systems/configurations saves a config and returns config_id + share_code"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "surface",
            "layout": "linear",
            "bodyFinish": "black",
            "fixtures": [
                {"product_id": "FIX001", "name": "Test Fixture", "quantity": 2}
            ],
            "tracks": [
                {"product_id": "TRK001", "name": "Test Track 3M", "quantity": 1}
            ],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {
                "total_wattage": 50,
                "total_length": 3.0
            }
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/configurations", json=payload)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        # Verify config_id is returned
        assert "config_id" in data, "Response missing config_id"
        assert isinstance(data["config_id"], str), "config_id should be a string"
        assert len(data["config_id"]) > 0, "config_id should not be empty"
        
        # Verify share_code is returned
        assert "share_code" in data, "Response missing share_code"
        assert isinstance(data["share_code"], str), "share_code should be a string"
        assert len(data["share_code"]) == 8, f"share_code should be 8 chars, got {len(data['share_code'])}"

    def test_get_configuration_by_share_code(self):
        """GET /api/systems/configurations/{share_code} retrieves the saved config with all components"""
        # First, save a configuration
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "l-shape",
            "bodyFinish": "white",
            "fixtures": [
                {"product_id": "FIX002", "name": "Linear Light Module", "quantity": 3}
            ],
            "tracks": [
                {"product_id": "TRK002", "name": "ILUME-DIM Track 2M", "quantity": 2}
            ],
            "drivers": [
                {"product_id": "DRV001", "name": "LED Driver 100W", "quantity": 1}
            ],
            "connectors": [
                {"product_id": "CON001", "name": "Corner Connector", "quantity": 1}
            ],
            "accessories": [],
            "metadata": {
                "total_wattage": 75,
                "total_length": 4.0
            }
        }
        
        # Save configuration
        save_response = requests.post(f"{BASE_URL}/api/systems/configurations", json=payload)
        assert save_response.status_code == 200
        share_code = save_response.json()["share_code"]
        
        # Retrieve configuration
        get_response = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        assert get_response.status_code == 200, f"Expected 200, got {get_response.status_code}"
        
        data = get_response.json()
        
        # Verify all fields are returned
        assert data["family"] == "ILUME-DIM"
        assert data["mounting_type"] == "recessed"
        assert data["layout"] == "l-shape"
        assert data["body_finish"] == "white"
        
        # Verify components
        assert len(data["fixtures"]) == 1
        assert data["fixtures"][0]["name"] == "Linear Light Module"
        assert data["fixtures"][0]["quantity"] == 3
        
        assert len(data["tracks"]) == 1
        assert data["tracks"][0]["name"] == "ILUME-DIM Track 2M"
        
        assert len(data["drivers"]) == 1
        assert data["drivers"][0]["name"] == "LED Driver 100W"
        
        assert len(data["connectors"]) == 1
        assert data["connectors"][0]["name"] == "Corner Connector"
        
        # Verify metadata
        assert data["metadata"]["total_wattage"] == 75
        assert data["metadata"]["total_length"] == 4.0
        
        # Verify created_at exists
        assert "created_at" in data

    def test_view_count_increments_on_get(self):
        """View count increments on each GET request"""
        # Save a configuration
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "suspended",
            "layout": "rectangle",
            "bodyFinish": "black",
            "fixtures": [],
            "tracks": [{"product_id": "TRK003", "name": "Test Track", "quantity": 1}],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {}
        }
        
        save_response = requests.post(f"{BASE_URL}/api/systems/configurations", json=payload)
        share_code = save_response.json()["share_code"]
        
        # First GET - view count should be 0 initially but incremented to 1 after
        get1 = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        views_after_first = get1.json().get("views", 0)
        
        # Second GET - view count should increment
        get2 = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        views_after_second = get2.json().get("views", 0)
        
        # Third GET - view count should increment again
        get3 = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        views_after_third = get3.json().get("views", 0)
        
        # Views should be incrementing
        assert views_after_second > views_after_first, f"Views not incrementing: {views_after_first} -> {views_after_second}"
        assert views_after_third > views_after_second, f"Views not incrementing: {views_after_second} -> {views_after_third}"

    def test_invalid_share_code_returns_404(self):
        """Invalid share code returns 404 error"""
        invalid_code = "INVALID123"
        response = requests.get(f"{BASE_URL}/api/systems/configurations/{invalid_code}")
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"

    def test_existing_share_code_s3x8s068(self):
        """Test the pre-existing share code S3X8S068"""
        share_code = "S3X8S068"
        response = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        
        # This share code should exist per the test context
        if response.status_code == 200:
            data = response.json()
            assert "family" in data
            assert "mounting_type" in data
            assert "layout" in data
            assert "fixtures" in data
            assert "tracks" in data
            print(f"Share code S3X8S068 exists with family: {data.get('family')}")
        else:
            # If it doesn't exist, that's also valuable info for the test
            print(f"Share code S3X8S068 not found (status: {response.status_code})")
            pytest.skip("Pre-existing share code S3X8S068 not found in database")


class TestConfigurationValidation:
    """Tests for configuration payload validation"""

    def test_empty_configuration_saves_successfully(self):
        """Minimal configuration with empty arrays saves successfully"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "surface",
            "layout": "linear",
            "bodyFinish": "black",
            "fixtures": [],
            "tracks": [],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/configurations", json=payload)
        assert response.status_code == 200
        assert "share_code" in response.json()

    def test_configuration_with_all_component_types(self):
        """Configuration with all component types saves and retrieves correctly"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "u-shape",
            "bodyFinish": "white",
            "fixtures": [
                {"product_id": "FIX001", "name": "Spot Light", "quantity": 4},
                {"product_id": "FIX002", "name": "Linear Light", "quantity": 2}
            ],
            "tracks": [
                {"product_id": "TRK001", "name": "Track 1M", "quantity": 3},
                {"product_id": "TRK002", "name": "Track 2M", "quantity": 1}
            ],
            "drivers": [
                {"product_id": "DRV001", "name": "Driver 75W", "quantity": 1}
            ],
            "connectors": [
                {"product_id": "CON001", "name": "L-Connector", "quantity": 2},
                {"product_id": "CON002", "name": "End Cap", "quantity": 2}
            ],
            "accessories": [
                {"product_id": "ACC001", "name": "Suspension Kit", "quantity": 4}
            ],
            "metadata": {
                "total_wattage": 120,
                "total_length": 5.0,
                "notes": "Test configuration"
            }
        }
        
        # Save
        save_response = requests.post(f"{BASE_URL}/api/systems/configurations", json=payload)
        assert save_response.status_code == 200
        share_code = save_response.json()["share_code"]
        
        # Retrieve and verify
        get_response = requests.get(f"{BASE_URL}/api/systems/configurations/{share_code}")
        assert get_response.status_code == 200
        
        data = get_response.json()
        assert len(data["fixtures"]) == 2
        assert len(data["tracks"]) == 2
        assert len(data["drivers"]) == 1
        assert len(data["connectors"]) == 2
        assert len(data["accessories"]) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
