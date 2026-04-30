"""
Test BRAID and BISTRO modular systems API endpoints
Tests for iteration 120 - BRAID/BISTRO categorization and modular systems
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestBraidSystemAPI:
    """BRAID system family API tests"""
    
    def test_braid_family_endpoint_returns_200(self):
        """Test /api/systems/families/BRAID returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BRAID")
        assert response.status_code == 200
        print("✓ BRAID family endpoint returns 200")
    
    def test_braid_fixtures_count(self):
        """Test BRAID has 27 fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BRAID")
        data = response.json()
        fixtures_count = data['metadata']['counts']['fixtures']
        assert fixtures_count == 27, f"Expected 27 fixtures, got {fixtures_count}"
        print(f"✓ BRAID fixtures count: {fixtures_count}")
    
    def test_braid_drivers_count(self):
        """Test BRAID has 10 drivers"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BRAID")
        data = response.json()
        drivers_count = data['metadata']['counts']['drivers']
        assert drivers_count == 10, f"Expected 10 drivers, got {drivers_count}"
        print(f"✓ BRAID drivers count: {drivers_count}")
    
    def test_braid_connectors_count(self):
        """Test BRAID has 2 connectors"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BRAID")
        data = response.json()
        connectors_count = data['metadata']['counts']['connectors']
        assert connectors_count == 2, f"Expected 2 connectors, got {connectors_count}"
        print(f"✓ BRAID connectors count: {connectors_count}")
    
    def test_braid_accessories_count(self):
        """Test BRAID has 19 accessories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BRAID")
        data = response.json()
        accessories_count = data['metadata']['counts']['accessories']
        assert accessories_count == 19, f"Expected 19 accessories, got {accessories_count}"
        print(f"✓ BRAID accessories count: {accessories_count}")
    
    def test_braid_has_components(self):
        """Test BRAID has components array with fixtures, drivers, connectors, accessories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BRAID")
        data = response.json()
        components = data.get('components', [])
        component_types = [c['component_type'] for c in components]
        
        assert 'fixtures' in component_types, "Missing fixtures component"
        assert 'drivers' in component_types, "Missing drivers component"
        assert 'connectors' in component_types, "Missing connectors component"
        assert 'accessories' in component_types, "Missing accessories component"
        print(f"✓ BRAID has all component types: {component_types}")


class TestBistroSystemAPI:
    """BISTRO system family API tests"""
    
    def test_bistro_family_endpoint_returns_200(self):
        """Test /api/systems/families/BISTRO returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BISTRO")
        assert response.status_code == 200
        print("✓ BISTRO family endpoint returns 200")
    
    def test_bistro_fixtures_count(self):
        """Test BISTRO has 15 fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BISTRO")
        data = response.json()
        fixtures_count = data['metadata']['counts']['fixtures']
        assert fixtures_count == 15, f"Expected 15 fixtures, got {fixtures_count}"
        print(f"✓ BISTRO fixtures count: {fixtures_count}")
    
    def test_bistro_accessories_count(self):
        """Test BISTRO has 21 accessories"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BISTRO")
        data = response.json()
        accessories_count = data['metadata']['counts']['accessories']
        assert accessories_count == 21, f"Expected 21 accessories, got {accessories_count}"
        print(f"✓ BISTRO accessories count: {accessories_count}")
    
    def test_bistro_has_hero_image(self):
        """Test BISTRO has hero image"""
        response = requests.get(f"{BASE_URL}/api/systems/families/BISTRO")
        data = response.json()
        hero_image = data['metadata'].get('hero_image')
        assert hero_image is not None, "BISTRO should have hero_image"
        assert 'BISTRO' in hero_image, f"Hero image should contain BISTRO: {hero_image}"
        print(f"✓ BISTRO hero image: {hero_image}")


class TestModularSystemsAPI:
    """Modular systems category API tests"""
    
    def test_modular_families_endpoint_returns_200(self):
        """Test /api/systems/families?system_type=modular returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        assert response.status_code == 200
        print("✓ Modular families endpoint returns 200")
    
    def test_modular_families_count_is_4(self):
        """Test modular system_type returns 4 families"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        data = response.json()
        total = data.get('total', 0)
        assert total == 4, f"Expected 4 modular families, got {total}"
        print(f"✓ Modular families count: {total}")
    
    def test_modular_families_include_braid(self):
        """Test modular families include BRAID"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        data = response.json()
        family_names = [f['family_name'] for f in data.get('families', [])]
        assert 'BRAID' in family_names, f"BRAID not in modular families: {family_names}"
        print(f"✓ BRAID in modular families")
    
    def test_modular_families_include_bistro(self):
        """Test modular families include BISTRO"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        data = response.json()
        family_names = [f['family_name'] for f in data.get('families', [])]
        assert 'BISTRO' in family_names, f"BISTRO not in modular families: {family_names}"
        print(f"✓ BISTRO in modular families")
    
    def test_modular_families_include_element(self):
        """Test modular families include ELEMENT"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        data = response.json()
        family_names = [f['family_name'] for f in data.get('families', [])]
        assert 'ELEMENT' in family_names, f"ELEMENT not in modular families: {family_names}"
        print(f"✓ ELEMENT in modular families")
    
    def test_modular_families_include_modular_evo(self):
        """Test modular families include MODULAR-EVO"""
        response = requests.get(f"{BASE_URL}/api/systems/families?system_type=modular")
        data = response.json()
        family_names = [f['family_name'] for f in data.get('families', [])]
        assert 'MODULAR-EVO' in family_names, f"MODULAR-EVO not in modular families: {family_names}"
        print(f"✓ MODULAR-EVO in modular families")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
