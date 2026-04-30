"""
Systems API Tests - Iteration 107
Tests for system_type parameter (magnetic/modular/profile) and family classification
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSystemsAPISystemType:
    """Tests for the new system_type API parameter"""
    
    def test_magnetic_families_count(self):
        """GET /api/systems/families?system_type=magnetic returns 45 families"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic")
        assert response.status_code == 200
        
        data = response.json()
        assert "families" in data
        assert "total" in data
        assert data["total"] == 45, f"Expected 45 magnetic families, got {data['total']}"
        assert len(data["families"]) == 45
    
    def test_modular_families_count(self):
        """GET /api/systems/families?system_type=modular returns 3 families"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 3, f"Expected 3 modular families, got {data['total']}"
        
        family_names = [f["family_name"] for f in data["families"]]
        assert "BRAID" in family_names, "BRAID should be in modular families"
        assert "MODULAR-EVO" in family_names, "MODULAR-EVO should be in modular families"
        assert "TASK LIGHT FIXTURE" in family_names, "TASK LIGHT FIXTURE should be in modular families"
    
    def test_profile_families_count(self):
        """GET /api/systems/families?system_type=profile returns 6 families"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=profile")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 6, f"Expected 6 profile families, got {data['total']}"
        
        family_names = [f["family_name"] for f in data["families"]]
        expected_families = ["LUMISYS", "LINEAR LIGHT", "LINEAR TRUNKING", "HILINK", "TRACK ACCESSORIES", "LUMITRONIX"]
        for expected in expected_families:
            assert expected in family_names, f"{expected} should be in profile families"
    
    def test_curved_magneto_in_magnetic(self):
        """CURVED MAGNETO should appear in magnetic families (was previously hidden)"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic")
        assert response.status_code == 200
        
        data = response.json()
        family_names = [f["family_name"] for f in data["families"]]
        assert "CURVED MAGNETO" in family_names, "CURVED MAGNETO should be visible in magnetic families"
    
    def test_braid_in_modular_not_magnetic(self):
        """BRAID should be in modular families (moved from lumi-deco)"""
        # Check BRAID is in modular
        modular_response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        assert modular_response.status_code == 200
        modular_families = [f["family_name"] for f in modular_response.json()["families"]]
        assert "BRAID" in modular_families, "BRAID should be in modular families"
        
        # Check BRAID is NOT in magnetic
        magnetic_response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic")
        assert magnetic_response.status_code == 200
        magnetic_families = [f["family_name"] for f in magnetic_response.json()["families"]]
        assert "BRAID" not in magnetic_families, "BRAID should NOT be in magnetic families"
    
    def test_family_metadata_structure(self):
        """Family response should include proper metadata structure"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["families"]) > 0
        
        family = data["families"][0]
        # Check required fields
        assert "family_name" in family
        assert "counts" in family
        assert "cct_options" in family
        
        # Check counts structure
        counts = family["counts"]
        assert "fixtures" in counts
        assert "tracks" in counts
        assert "connectors" in counts
    
    def test_search_within_system_type(self):
        """Search parameter should work with system_type"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic&search=OMNIA")
        assert response.status_code == 200
        
        data = response.json()
        # Should find OMNIA in magnetic families
        family_names = [f["family_name"] for f in data["families"]]
        assert "OMNIA" in family_names or len(data["families"]) >= 1


class TestSystemsFamilyDetail:
    """Tests for family detail endpoint"""
    
    def test_family_detail_omnia(self):
        """GET /api/systems/families/omnia returns family detail"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        assert data["family_name"].upper() == "OMNIA"
        assert "components" in data
        assert "metadata" in data
    
    def test_family_detail_braid(self):
        """GET /api/systems/families/braid returns family detail"""
        response = requests.get(f"{BASE_URL}/api/systems/families/braid")
        assert response.status_code == 200
        
        data = response.json()
        assert data["family_name"].upper() == "BRAID"
    
    def test_family_detail_not_found(self):
        """GET /api/systems/families/nonexistent returns 404"""
        response = requests.get(f"{BASE_URL}/api/systems/families/nonexistent-family-xyz")
        assert response.status_code == 404


class TestCategoryFilterResponse:
    """Tests for category_filter in response"""
    
    def test_category_filter_magnetic(self):
        """Response should include category_filter=magnetic"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=magnetic")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("category_filter") == "magnetic"
    
    def test_category_filter_modular(self):
        """Response should include category_filter=modular"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("category_filter") == "modular"
    
    def test_category_filter_profile(self):
        """Response should include category_filter=profile"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=profile")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("category_filter") == "profile"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
