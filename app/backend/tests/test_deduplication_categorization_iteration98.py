"""
Test suite for ILUME-DIM deduplication and categorization changes (iteration 98)
Tests:
1. GET /api/systems/families/ilume-dim returns ~30 unique products (deduplicated from 162)
2. Fixtures are categorized: ~10 'Magnetic Spot Light' + ~20 'Magnetic Liner Light' — no NULL sub_category
3. Each fixture option includes variant_count, available_powers, available_beams in specs
4. OMNIA regression test: still shows 'Magnetic Inset' and 'Mounting Hardware' groups
5. Configurator filter badges work correctly
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestIlumeDimDeduplication:
    """Test ILUME-DIM deduplication and categorization"""
    
    def test_ilume_dim_fixture_count_deduplicated(self):
        """ILUME-DIM should return ~30 unique fixtures (deduplicated from 162)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures_component = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), None)
        assert fixtures_component is not None, "Fixtures component not found"
        
        fixtures = fixtures_component.get('options', [])
        # Should be around 30 unique products (deduplicated from 162)
        assert 25 <= len(fixtures) <= 35, f"Expected ~30 fixtures, got {len(fixtures)}"
        print(f"PASS: ILUME-DIM has {len(fixtures)} deduplicated fixtures")
    
    def test_ilume_dim_spot_light_category(self):
        """ILUME-DIM should have ~10 'Magnetic Spot Light' fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        spot_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Spot Light']
        assert 8 <= len(spot_lights) <= 15, f"Expected ~10 Magnetic Spot Light, got {len(spot_lights)}"
        print(f"PASS: ILUME-DIM has {len(spot_lights)} Magnetic Spot Light fixtures")
    
    def test_ilume_dim_liner_light_category(self):
        """ILUME-DIM should have ~20 'Magnetic Liner Light' fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        liner_lights = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Liner Light']
        assert 15 <= len(liner_lights) <= 25, f"Expected ~20 Magnetic Liner Light, got {len(liner_lights)}"
        print(f"PASS: ILUME-DIM has {len(liner_lights)} Magnetic Liner Light fixtures")
    
    def test_ilume_dim_no_null_sub_category(self):
        """ILUME-DIM fixtures should have no NULL sub_category"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        null_sub_cat = [f for f in fixtures if not f.get('specs', {}).get('sub_category')]
        assert len(null_sub_cat) == 0, f"Found {len(null_sub_cat)} fixtures with NULL sub_category: {[f.get('base_code') for f in null_sub_cat]}"
        print(f"PASS: All {len(fixtures)} ILUME-DIM fixtures have sub_category")
    
    def test_ilume_dim_variant_count_present(self):
        """Each ILUME-DIM fixture should have variant_count in specs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        missing_variant_count = [f for f in fixtures if not f.get('specs', {}).get('variant_count')]
        assert len(missing_variant_count) == 0, f"Found {len(missing_variant_count)} fixtures without variant_count"
        
        # Verify variant_count is a positive integer
        for f in fixtures:
            vc = f.get('specs', {}).get('variant_count')
            assert isinstance(vc, int) and vc >= 1, f"Invalid variant_count for {f.get('base_code')}: {vc}"
        
        print(f"PASS: All {len(fixtures)} ILUME-DIM fixtures have variant_count")
    
    def test_ilume_dim_available_powers_present(self):
        """Each ILUME-DIM fixture should have available_powers in specs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        missing_powers = [f for f in fixtures if not f.get('specs', {}).get('available_powers')]
        assert len(missing_powers) == 0, f"Found {len(missing_powers)} fixtures without available_powers"
        
        # Verify available_powers is a list
        for f in fixtures:
            powers = f.get('specs', {}).get('available_powers')
            assert isinstance(powers, list), f"available_powers should be list for {f.get('base_code')}"
        
        print(f"PASS: All {len(fixtures)} ILUME-DIM fixtures have available_powers")
    
    def test_ilume_dim_available_beams_present(self):
        """Most ILUME-DIM fixtures should have available_beams in specs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        has_beams = [f for f in fixtures if f.get('specs', {}).get('available_beams')]
        # Most fixtures should have beam angles (some linear lights may not)
        assert len(has_beams) >= len(fixtures) * 0.8, f"Expected at least 80% fixtures with available_beams, got {len(has_beams)}/{len(fixtures)}"
        
        print(f"PASS: {len(has_beams)}/{len(fixtures)} ILUME-DIM fixtures have available_beams")


class TestOmniaRegression:
    """Test OMNIA system to ensure no regression"""
    
    def test_omnia_fixture_count(self):
        """OMNIA should still have ~49 fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        assert 45 <= len(fixtures) <= 55, f"Expected ~49 fixtures, got {len(fixtures)}"
        print(f"PASS: OMNIA has {len(fixtures)} fixtures")
    
    def test_omnia_magnetic_inset_category(self):
        """OMNIA should have ~40 'Magnetic Inset' fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        magnetic_inset = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Magnetic Inset']
        assert 35 <= len(magnetic_inset) <= 45, f"Expected ~40 Magnetic Inset, got {len(magnetic_inset)}"
        print(f"PASS: OMNIA has {len(magnetic_inset)} Magnetic Inset fixtures")
    
    def test_omnia_mounting_hardware_category(self):
        """OMNIA should have ~9 'Mounting Hardware' fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        mounting_hardware = [f for f in fixtures if f.get('specs', {}).get('sub_category') == 'Mounting Hardware']
        assert 7 <= len(mounting_hardware) <= 12, f"Expected ~9 Mounting Hardware, got {len(mounting_hardware)}"
        print(f"PASS: OMNIA has {len(mounting_hardware)} Mounting Hardware fixtures")
    
    def test_omnia_no_null_sub_category(self):
        """OMNIA fixtures should have no NULL sub_category"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        null_sub_cat = [f for f in fixtures if not f.get('specs', {}).get('sub_category')]
        assert len(null_sub_cat) == 0, f"Found {len(null_sub_cat)} fixtures with NULL sub_category"
        print(f"PASS: All {len(fixtures)} OMNIA fixtures have sub_category")
    
    def test_omnia_variant_count_present(self):
        """Each OMNIA fixture should have variant_count in specs"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        missing_variant_count = [f for f in fixtures if not f.get('specs', {}).get('variant_count')]
        assert len(missing_variant_count) == 0, f"Found {len(missing_variant_count)} fixtures without variant_count"
        print(f"PASS: All {len(fixtures)} OMNIA fixtures have variant_count")


class TestDeduplicationLogic:
    """Test the deduplication logic details"""
    
    def test_ilume_dim_base_code_uniqueness(self):
        """Each fixture should have a unique base_code (deduplication working)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        base_codes = [f.get('base_code') for f in fixtures]
        unique_base_codes = set(base_codes)
        
        assert len(base_codes) == len(unique_base_codes), f"Duplicate base_codes found: {len(base_codes)} total, {len(unique_base_codes)} unique"
        print(f"PASS: All {len(fixtures)} ILUME-DIM fixtures have unique base_codes")
    
    def test_ilume_dim_variant_count_reflects_grouping(self):
        """Fixtures with variant_count > 1 should indicate multiple variants were grouped"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        multi_variant = [f for f in fixtures if f.get('specs', {}).get('variant_count', 1) > 1]
        single_variant = [f for f in fixtures if f.get('specs', {}).get('variant_count', 1) == 1]
        
        print(f"PASS: {len(multi_variant)} fixtures with multiple variants, {len(single_variant)} with single variant")
        
        # At least some fixtures should have multiple variants (since we deduplicated from 162 to ~30)
        assert len(multi_variant) > 0, "Expected some fixtures with variant_count > 1"
    
    def test_tracks_also_deduplicated(self):
        """Tracks should also be deduplicated by base_code"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        tracks = next((c for c in data.get('components', []) if c.get('component_type') == 'tracks'), {}).get('options', [])
        
        base_codes = [t.get('base_code') for t in tracks]
        unique_base_codes = set(base_codes)
        
        assert len(base_codes) == len(unique_base_codes), f"Duplicate track base_codes found"
        print(f"PASS: All {len(tracks)} ILUME-DIM tracks have unique base_codes")
    
    def test_connectors_also_deduplicated(self):
        """Connectors should also be deduplicated by base_code"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        connectors = next((c for c in data.get('components', []) if c.get('component_type') == 'connectors'), {}).get('options', [])
        
        base_codes = [c.get('base_code') for c in connectors]
        unique_base_codes = set(base_codes)
        
        assert len(base_codes) == len(unique_base_codes), f"Duplicate connector base_codes found"
        print(f"PASS: All {len(connectors)} ILUME-DIM connectors have unique base_codes")
    
    def test_drivers_also_deduplicated(self):
        """Drivers should also be deduplicated by base_code"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        drivers = next((c for c in data.get('components', []) if c.get('component_type') == 'drivers'), {}).get('options', [])
        
        base_codes = [d.get('base_code') for d in drivers]
        unique_base_codes = set(base_codes)
        
        assert len(base_codes) == len(unique_base_codes), f"Duplicate driver base_codes found"
        print(f"PASS: All {len(drivers)} ILUME-DIM drivers have unique base_codes")


class TestMetadataCounts:
    """Test that metadata counts reflect deduplicated values"""
    
    def test_ilume_dim_metadata_fixture_count(self):
        """Metadata fixture count should match actual deduplicated fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim?category=MAGNETIC%20LIGHT")
        assert response.status_code == 200
        
        data = response.json()
        metadata = data.get('metadata', {})
        counts = metadata.get('counts', {})
        
        fixtures = next((c for c in data.get('components', []) if c.get('component_type') == 'fixtures'), {}).get('options', [])
        
        assert counts.get('fixtures') == len(fixtures), f"Metadata count {counts.get('fixtures')} != actual {len(fixtures)}"
        print(f"PASS: Metadata fixture count ({counts.get('fixtures')}) matches actual ({len(fixtures)})")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
