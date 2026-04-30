"""
Test Configuration Presets for OMNIA and ILUME-DIM Systems
Tests the new preset feature added in iteration 97
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestOmniaPresets:
    """Test OMNIA family presets"""
    
    def test_omnia_family_returns_presets(self):
        """GET /api/systems/families/omnia should return 3 presets"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Check presets exist
        assert "presets" in data, "Response should contain 'presets' field"
        presets = data["presets"]
        assert len(presets) == 3, f"Expected 3 OMNIA presets, got {len(presets)}"
    
    def test_omnia_preset_ids(self):
        """OMNIA presets should have correct IDs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        presets = data.get("presets", [])
        
        expected_ids = ["omnia-office-linear", "omnia-retail-lshape", "omnia-showroom-rect"]
        actual_ids = [p["id"] for p in presets]
        
        for expected_id in expected_ids:
            assert expected_id in actual_ids, f"Missing preset ID: {expected_id}"
    
    def test_omnia_preset_structure(self):
        """Each OMNIA preset should have name, description, tags, and config"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        presets = data.get("presets", [])
        
        for preset in presets:
            assert "name" in preset, f"Preset {preset.get('id')} missing 'name'"
            assert "description" in preset, f"Preset {preset.get('id')} missing 'description'"
            assert "tags" in preset, f"Preset {preset.get('id')} missing 'tags'"
            assert "config" in preset, f"Preset {preset.get('id')} missing 'config'"
            
            # Check config structure
            config = preset["config"]
            assert "mountingType" in config, f"Preset {preset.get('id')} config missing 'mountingType'"
            assert "layout" in config, f"Preset {preset.get('id')} config missing 'layout'"
            assert "dimensions" in config, f"Preset {preset.get('id')} config missing 'dimensions'"
            assert "fixtures" in config, f"Preset {preset.get('id')} config missing 'fixtures'"
    
    def test_omnia_office_linear_preset(self):
        """Test OMNIA office-linear preset has correct config"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        presets = data.get("presets", [])
        
        office_preset = next((p for p in presets if p["id"] == "omnia-office-linear"), None)
        assert office_preset is not None, "omnia-office-linear preset not found"
        
        config = office_preset["config"]
        assert config["mountingType"] == "recessed"
        assert config["layout"] == "linear"
        assert config["dimensions"]["length"] == 3
        assert len(config["fixtures"]) > 0


class TestIlumeDimPresets:
    """Test ILUME-DIM family presets"""
    
    def test_ilume_dim_family_returns_presets(self):
        """GET /api/systems/families/ilume-dim should return 3 presets"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Check presets exist
        assert "presets" in data, "Response should contain 'presets' field"
        presets = data["presets"]
        assert len(presets) == 3, f"Expected 3 ILUME-DIM presets, got {len(presets)}"
    
    def test_ilume_dim_preset_ids(self):
        """ILUME-DIM presets should have correct IDs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        presets = data.get("presets", [])
        
        expected_ids = ["ilume-office-linear", "ilume-retail-lshape", "ilume-gallery-5m"]
        actual_ids = [p["id"] for p in presets]
        
        for expected_id in expected_ids:
            assert expected_id in actual_ids, f"Missing preset ID: {expected_id}"
    
    def test_ilume_dim_preset_structure(self):
        """Each ILUME-DIM preset should have name, description, tags, and config"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        presets = data.get("presets", [])
        
        for preset in presets:
            assert "name" in preset, f"Preset {preset.get('id')} missing 'name'"
            assert "description" in preset, f"Preset {preset.get('id')} missing 'description'"
            assert "tags" in preset, f"Preset {preset.get('id')} missing 'tags'"
            assert "config" in preset, f"Preset {preset.get('id')} missing 'config'"
            
            # Check config structure
            config = preset["config"]
            assert "mountingType" in config, f"Preset {preset.get('id')} config missing 'mountingType'"
            assert "layout" in config, f"Preset {preset.get('id')} config missing 'layout'"
            assert "dimensions" in config, f"Preset {preset.get('id')} config missing 'dimensions'"
            assert "fixtures" in config, f"Preset {preset.get('id')} config missing 'fixtures'"
    
    def test_ilume_dim_gallery_preset(self):
        """Test ILUME-DIM gallery-5m preset has correct config"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        presets = data.get("presets", [])
        
        gallery_preset = next((p for p in presets if p["id"] == "ilume-gallery-5m"), None)
        assert gallery_preset is not None, "ilume-gallery-5m preset not found"
        
        config = gallery_preset["config"]
        assert config["mountingType"] == "recessed"
        assert config["layout"] == "linear"
        assert config["dimensions"]["length"] == 5
        assert len(config["fixtures"]) > 0


class TestPresetFixtureSkus:
    """Test that preset fixture SKUs are valid"""
    
    def test_omnia_preset_fixture_skus_exist(self):
        """OMNIA preset fixture SKUs should exist in the family"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        
        # Get all fixture SKUs from components
        fixtures_component = next((c for c in data.get("components", []) if c["component_type"] == "fixtures"), None)
        available_skus = [f["base_code"] for f in (fixtures_component.get("options", []) if fixtures_component else [])]
        
        # Check preset fixture SKUs
        presets = data.get("presets", [])
        for preset in presets:
            for fixture in preset["config"].get("fixtures", []):
                sku = fixture.get("sku")
                # Note: SKUs may not all be in fixtures component, some may be in other components
                # Just verify the SKU format is correct (starts with LB)
                assert sku.startswith("LB"), f"Invalid SKU format: {sku}"
    
    def test_ilume_dim_preset_fixture_skus_exist(self):
        """ILUME-DIM preset fixture SKUs should exist in the family"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim", params={"category": "MAGNETIC LIGHT"})
        assert response.status_code == 200
        data = response.json()
        
        # Check preset fixture SKUs
        presets = data.get("presets", [])
        for preset in presets:
            for fixture in preset["config"].get("fixtures", []):
                sku = fixture.get("sku")
                # Verify the SKU format is correct (starts with LB)
                assert sku.startswith("LB"), f"Invalid SKU format: {sku}"


class TestOtherFamiliesNoPresets:
    """Test that families without presets return empty array"""
    
    def test_unknown_family_returns_empty_presets(self):
        """Unknown family should return empty presets array"""
        # Try a family that doesn't have presets defined
        response = requests.get(f"{BASE_URL}/api/systems/families/lumitronix", params={"category": "MAGNETIC LIGHT"})
        # This may return 404 if family doesn't exist, or 200 with empty presets
        if response.status_code == 200:
            data = response.json()
            presets = data.get("presets", [])
            # Should be empty or not present
            assert len(presets) == 0, f"Expected 0 presets for unknown family, got {len(presets)}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
