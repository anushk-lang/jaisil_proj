"""
Test ILUME-DIM Sub-Category Fix - Iteration 110
Tests:
1. ILUME-DIM typo fix: 'Magnetic Liner Light' → 'Magnetic Linear Light'
2. ILUME-DIM spotlights correctly classified (LBTMG16,17,20,21,28,41,42)
3. OMNIA regression check (still 3 groups: Spot 24, Linear 4, Pendant 6)
4. Other system pages load without errors
5. No 'Magnetic Liner Light' typo anywhere in database
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestILUMEDIMTypoFix:
    """Test that 'Magnetic Liner Light' typo is fixed to 'Magnetic Linear Light'"""
    
    def test_ilume_dim_api_no_liner_typo(self):
        """GET /api/systems/families/ilume-dim should NOT contain 'Liner' typo"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200, f"API returned {response.status_code}"
        
        data = response.json()
        # Check all fixtures for the typo
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        assert fixtures_component is not None, "No fixtures component found"
        
        for option in fixtures_component.get('options', []):
            sub_cat = option.get('specs', {}).get('sub_category', '')
            assert 'Liner' not in sub_cat, f"Found typo 'Liner' in sub_category: {sub_cat} for product {option.get('base_code')}"
            
    def test_ilume_dim_has_magnetic_linear_light(self):
        """ILUME-DIM should have 'Magnetic Linear Light' (correct spelling)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        
        sub_categories = set()
        for option in fixtures_component.get('options', []):
            sub_cat = option.get('specs', {}).get('sub_category', '')
            if sub_cat:
                sub_categories.add(sub_cat)
        
        # Should have 'Magnetic Linear Light' (not 'Liner')
        has_linear = any('Linear' in sc for sc in sub_categories)
        assert has_linear, f"Expected 'Magnetic Linear Light' in sub_categories. Found: {sub_categories}"


class TestILUMEDIMSpotlightClassification:
    """Test that ILUME-DIM spotlights are correctly classified"""
    
    def test_ilume_dim_spot_products_in_spot_category(self):
        """LBTMG16,17,20,21,28,41,42 should be in Spot Light section, NOT Linear Light"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        
        spot_base_codes = ['LBTMG16', 'LBTMG17', 'LBTMG20', 'LBTMG21', 'LBTMG28', 'LBTMG41', 'LBTMG42']
        
        for option in fixtures_component.get('options', []):
            base_code = option.get('base_code', '')
            sub_cat = option.get('specs', {}).get('sub_category', '')
            component_type = option.get('specs', {}).get('component_type', '')
            
            if base_code in spot_base_codes:
                # Should be spot_light, NOT linear_light
                assert 'Linear' not in sub_cat, f"{base_code} should be Spot Light, but found in: {sub_cat}"
                assert component_type == 'spot_light', f"{base_code} should have component_type='spot_light', got: {component_type}"
    
    def test_ilume_dim_fixture_counts(self):
        """ILUME-DIM should have ~10 spots and ~20 linears (deduplicated by base_code)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        
        spot_count = 0
        linear_count = 0
        
        for option in fixtures_component.get('options', []):
            component_type = option.get('specs', {}).get('component_type', '')
            if component_type == 'spot_light':
                spot_count += 1
            elif component_type == 'linear_light':
                linear_count += 1
        
        # Expected: ~10 spots, ~20 linears (deduplicated)
        print(f"ILUME-DIM fixture counts: Spots={spot_count}, Linears={linear_count}")
        assert spot_count >= 8, f"Expected at least 8 spot lights, got {spot_count}"
        assert linear_count >= 15, f"Expected at least 15 linear lights, got {linear_count}"


class TestOMNIARegression:
    """Verify OMNIA still has correct groupings after ILUME-DIM fix"""
    
    def test_omnia_three_fixture_groups(self):
        """OMNIA should still have 3 groups: Spot (24), Linear (4), Pendant (6)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        
        sub_category_counts = {}
        for option in fixtures_component.get('options', []):
            sub_cat = option.get('specs', {}).get('sub_category', 'Unknown')
            sub_category_counts[sub_cat] = sub_category_counts.get(sub_cat, 0) + 1
        
        print(f"OMNIA sub-category counts: {sub_category_counts}")
        
        # Should have 3 distinct groups
        assert len(sub_category_counts) >= 3, f"Expected 3 fixture groups, got {len(sub_category_counts)}: {sub_category_counts}"
        
        # Verify specific counts (deduplicated)
        spot_count = sub_category_counts.get('Magnetic Spot Light', 0)
        linear_count = sub_category_counts.get('Magnetic Linear Light', 0)
        pendant_count = sub_category_counts.get('Magnetic Pendant Light', 0)
        
        assert spot_count >= 20, f"Expected ~24 spots, got {spot_count}"
        assert linear_count >= 3, f"Expected ~4 linears, got {linear_count}"
        assert pendant_count >= 5, f"Expected ~6 pendants, got {pendant_count}"
    
    def test_omnia_no_liner_typo(self):
        """OMNIA should also not have 'Liner' typo"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        
        for option in fixtures_component.get('options', []):
            sub_cat = option.get('specs', {}).get('sub_category', '')
            assert 'Liner' not in sub_cat, f"Found typo 'Liner' in OMNIA: {sub_cat}"


class TestOtherSystemPages:
    """Test that other system pages load without errors"""
    
    def test_tazyin_loads(self):
        """GET /api/systems/families/tazyin should return 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/tazyin")
        assert response.status_code == 200, f"TAZYIN returned {response.status_code}"
        data = response.json()
        assert 'family_name' in data
        assert data['family_name'].upper() == 'TAZYIN'
    
    def test_slimpsy_loads(self):
        """GET /api/systems/families/slimpsy should return 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/slimpsy")
        assert response.status_code == 200, f"SLIMPSY returned {response.status_code}"
        data = response.json()
        assert 'family_name' in data
        assert data['family_name'].upper() == 'SLIMPSY'
    
    def test_magnetic_family_loads(self):
        """GET /api/systems/families/magnetic should return 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/magnetic")
        assert response.status_code == 200, f"MAGNETIC returned {response.status_code}"
        data = response.json()
        assert 'family_name' in data


class TestNoLinerTypoAnywhere:
    """Verify no 'Magnetic Liner Light' typo exists in any system family"""
    
    def test_families_list_no_liner_typo(self):
        """Check all families for 'Liner' typo"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        assert response.status_code == 200
        
        data = response.json()
        families = data.get('families', [])
        
        for family in families:
            family_name = family.get('family_name', '')
            # Get detail for each family
            detail_response = requests.get(f"{BASE_URL}/api/systems/families/{family_name.lower()}")
            if detail_response.status_code == 200:
                detail = detail_response.json()
                components = detail.get('components', [])
                fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
                
                if fixtures_component:
                    for option in fixtures_component.get('options', []):
                        sub_cat = option.get('specs', {}).get('sub_category', '')
                        assert 'Liner' not in sub_cat, f"Found 'Liner' typo in {family_name}: {sub_cat}"


class TestMAGNETICFamilyPendant:
    """Test MAGNETIC family LBMG348 pendant classification"""
    
    def test_magnetic_family_pendant_products(self):
        """MAGNETIC family should have pendant products correctly classified"""
        response = requests.get(f"{BASE_URL}/api/systems/families/magnetic")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        fixtures_component = next((c for c in components if c['component_type'] == 'fixtures'), None)
        
        if fixtures_component:
            pendant_found = False
            for option in fixtures_component.get('options', []):
                component_type = option.get('specs', {}).get('component_type', '')
                sub_cat = option.get('specs', {}).get('sub_category', '')
                if component_type == 'pendant_light' or 'Pendant' in sub_cat:
                    pendant_found = True
                    print(f"Found pendant in MAGNETIC: {option.get('base_code')} - {sub_cat}")
            
            # Note: This test documents the state - pendant may or may not exist in MAGNETIC family
            print(f"MAGNETIC family has pendant products: {pendant_found}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
