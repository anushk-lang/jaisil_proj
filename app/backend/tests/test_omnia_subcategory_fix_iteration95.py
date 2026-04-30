"""
Test OMNIA Sub-Category Fix - Iteration 95
Verifies that OMNIA products are correctly grouped by sub_category
instead of falling into 'Other' category.

Root cause: sub_category was null for all OMNIA products in MongoDB.
Fix: Copied sub_object_class values to sub_category (452 'Magnetic Inset' + 31 'Mounting Hardware')
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestOmniaSubCategoryFix:
    """Tests for OMNIA sub-category grouping fix"""
    
    def test_omnia_api_returns_fixtures_with_sub_category(self):
        """Verify OMNIA API returns fixtures with correct sub_category values"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        fixtures = data.get('components', [{}])[0].get('options', [])
        
        # Count sub-categories
        sub_cats = {}
        for f in fixtures:
            cat = f.get('specs', {}).get('sub_category') or 'Other'
            sub_cats[cat] = sub_cats.get(cat, 0) + 1
        
        # Verify expected sub-categories exist
        assert 'Magnetic Inset' in sub_cats, "Expected 'Magnetic Inset' sub-category"
        assert 'Mounting Hardware' in sub_cats, "Expected 'Mounting Hardware' sub-category"
        
        # Verify counts match expected values
        assert sub_cats.get('Magnetic Inset', 0) == 40, f"Expected 40 Magnetic Inset, got {sub_cats.get('Magnetic Inset', 0)}"
        assert sub_cats.get('Mounting Hardware', 0) == 9, f"Expected 9 Mounting Hardware, got {sub_cats.get('Mounting Hardware', 0)}"
        
        # Verify no 'Other' category
        assert sub_cats.get('Other', 0) == 0, f"Expected 0 'Other', got {sub_cats.get('Other', 0)}"
    
    def test_omnia_api_returns_correct_fixture_count(self):
        """Verify OMNIA API returns correct total fixture count"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = data.get('components', [{}])[0].get('options', [])
        
        # Total should be 49 (40 Magnetic Inset + 9 Mounting Hardware)
        assert len(fixtures) == 49, f"Expected 49 fixtures, got {len(fixtures)}"
    
    def test_omnia_metadata_counts(self):
        """Verify OMNIA metadata counts are correct"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        counts = data.get('metadata', {}).get('counts', {})
        
        # Verify fixture count in metadata
        assert counts.get('fixtures', 0) == 49, f"Expected 49 fixtures in metadata, got {counts.get('fixtures', 0)}"
    
    def test_omnia_fixture_specs_include_sub_category(self):
        """Verify each fixture has sub_category in specs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = data.get('components', [{}])[0].get('options', [])
        
        # Check that all fixtures have sub_category
        fixtures_without_sub_cat = []
        for f in fixtures:
            sub_cat = f.get('specs', {}).get('sub_category')
            if not sub_cat:
                fixtures_without_sub_cat.append(f.get('base_code', 'unknown'))
        
        assert len(fixtures_without_sub_cat) == 0, f"Fixtures without sub_category: {fixtures_without_sub_cat}"


class TestOtherSystemsNotAffected:
    """Verify other system pages still work correctly"""
    
    def test_ilume_dim_system_loads(self):
        """Verify ILUME-DIM system API still works"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data.get('family_name') == 'ILUME-DIM', f"Expected ILUME-DIM, got {data.get('family_name')}"
    
    def test_systems_families_list(self):
        """Verify systems families list API works"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        families = data.get('families', [])
        
        # Should have multiple families
        assert len(families) > 0, "Expected at least one family"
        
        # OMNIA should be in the list
        family_names = [f.get('family_name') for f in families]
        assert 'OMNIA' in family_names, "Expected OMNIA in families list"


class TestOmniaPageSections:
    """Test that all OMNIA page sections have required data"""
    
    def test_omnia_has_connectors(self):
        """Verify OMNIA has connectors section"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        
        connectors_component = next((c for c in components if c.get('component_type') == 'connectors'), None)
        assert connectors_component is not None, "Expected connectors component"
        
        connectors = connectors_component.get('options', [])
        assert len(connectors) > 0, "Expected at least one connector"
    
    def test_omnia_has_drivers(self):
        """Verify OMNIA has drivers section"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200
        
        data = response.json()
        components = data.get('components', [])
        
        drivers_component = next((c for c in components if c.get('component_type') == 'drivers'), None)
        assert drivers_component is not None, "Expected drivers component"
        
        drivers = drivers_component.get('options', [])
        assert len(drivers) > 0, "Expected at least one driver"
