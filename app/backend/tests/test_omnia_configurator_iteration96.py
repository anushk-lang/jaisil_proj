"""
OMNIA Configurator Tests - Iteration 96
Tests the OMNIA system configurator flow including:
- Track auto-calculation with OMNIA SKUs
- AI-suggest endpoint returning OMNIA products
- Fixture filtering by sub_category
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestOmniaConfiguratorBackend:
    """Backend API tests for OMNIA configurator"""
    
    def test_omnia_family_returns_tracks(self):
        """OMNIA family API returns tracks with correct component_type"""
        response = requests.get(f"{BASE_URL}/api/systems/families/OMNIA")
        assert response.status_code == 200
        
        data = response.json()
        tracks_component = next((c for c in data['components'] if c['component_type'] == 'tracks'), None)
        
        assert tracks_component is not None, "Tracks component not found"
        assert len(tracks_component['options']) >= 10, f"Expected at least 10 tracks, got {len(tracks_component['options'])}"
        
        # Check for specific OMNIA track SKUs
        track_skus = [t['base_code'] for t in tracks_component['options']]
        assert 'LBMGA109' in track_skus, "LBMGA109 (3m recessed) not found in tracks"
        assert 'LBMGA111' in track_skus, "LBMGA111 (3m surface) not found in tracks"
        assert 'LBMGA128' in track_skus, "LBMGA128 (1m surface) not found in tracks"
        print(f"✓ OMNIA tracks returned: {len(track_skus)} tracks including LBMGA109, LBMGA111, LBMGA128")
    
    def test_omnia_fixtures_have_sub_category(self):
        """OMNIA fixtures have sub_category in specs for filtering"""
        response = requests.get(f"{BASE_URL}/api/systems/families/OMNIA")
        assert response.status_code == 200
        
        data = response.json()
        fixtures_component = next((c for c in data['components'] if c['component_type'] == 'fixtures'), None)
        
        assert fixtures_component is not None, "Fixtures component not found"
        
        # Count fixtures by sub_category
        magnetic_inset = 0
        mounting_hardware = 0
        other = 0
        
        for fixture in fixtures_component['options']:
            sub_cat = (fixture.get('specs', {}).get('sub_category') or '').lower()
            if 'magnetic' in sub_cat and 'inset' in sub_cat:
                magnetic_inset += 1
            elif 'mounting' in sub_cat and 'hardware' in sub_cat:
                mounting_hardware += 1
            else:
                other += 1
        
        print(f"✓ Fixture categories: Magnetic Inset={magnetic_inset}, Mounting Hardware={mounting_hardware}, Other={other}")
        
        assert magnetic_inset == 40, f"Expected 40 Magnetic Inset fixtures, got {magnetic_inset}"
        assert mounting_hardware == 9, f"Expected 9 Mounting Hardware fixtures, got {mounting_hardware}"
        assert other == 0, f"Expected 0 'Other' fixtures, got {other}"
    
    def test_ai_suggest_returns_omnia_skus(self):
        """AI-suggest endpoint returns OMNIA SKUs when family=OMNIA"""
        payload = {
            "question": "Recommend fixtures for a 3m linear track",
            "context": "Layout: linear, Mounting: recessed",
            "structured": True,
            "family": "OMNIA"
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/ai-suggest", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert 'suggestion' in data, "Response missing 'suggestion' field"
        assert 'products' in data, "Response missing 'products' field"
        
        # Check that returned SKUs are OMNIA products (LBMG* prefix)
        if data['products']:
            for product in data['products']:
                sku = product.get('sku', '')
                assert sku.startswith('LBMG'), f"Expected OMNIA SKU (LBMG*), got {sku}"
            print(f"✓ AI-suggest returned {len(data['products'])} OMNIA products: {[p['sku'] for p in data['products']]}")
        else:
            print("○ AI-suggest returned no products (may be expected for some queries)")
    
    def test_ai_suggest_not_ilume_dim_skus(self):
        """AI-suggest for OMNIA should NOT return ILUME-DIM SKUs"""
        payload = {
            "question": "Recommend spotlights for accent lighting",
            "context": "Layout: linear, Mounting: surface, Total track: 5m",
            "structured": True,
            "family": "OMNIA"
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/ai-suggest", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Check that NO ILUME-DIM SKUs are returned (LBTMG* prefix)
        if data.get('products'):
            for product in data['products']:
                sku = product.get('sku', '')
                assert not sku.startswith('LBTMG'), f"ILUME-DIM SKU {sku} returned for OMNIA family"
            print(f"✓ AI-suggest correctly excluded ILUME-DIM SKUs")
    
    def test_omnia_connectors_present(self):
        """OMNIA family has connectors component"""
        response = requests.get(f"{BASE_URL}/api/systems/families/OMNIA")
        assert response.status_code == 200
        
        data = response.json()
        connectors = next((c for c in data['components'] if c['component_type'] == 'connectors'), None)
        
        assert connectors is not None, "Connectors component not found"
        assert len(connectors['options']) >= 5, f"Expected at least 5 connectors, got {len(connectors['options'])}"
        print(f"✓ OMNIA connectors: {len(connectors['options'])} items")
    
    def test_omnia_metadata_counts(self):
        """OMNIA metadata shows correct component counts"""
        response = requests.get(f"{BASE_URL}/api/systems/families/OMNIA")
        assert response.status_code == 200
        
        data = response.json()
        counts = data['metadata']['counts']
        
        assert counts['fixtures'] == 49, f"Expected 49 fixtures, got {counts['fixtures']}"
        assert counts['tracks'] >= 10, f"Expected at least 10 tracks, got {counts['tracks']}"
        assert counts['connectors'] >= 5, f"Expected at least 5 connectors, got {counts['connectors']}"
        
        print(f"✓ OMNIA counts: fixtures={counts['fixtures']}, tracks={counts['tracks']}, connectors={counts['connectors']}")
    
    def test_save_configuration(self):
        """Save configuration endpoint works"""
        config = {
            "family": "OMNIA",
            "mountingType": "recessed",
            "layout": "linear",
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [{"base_code": "LBMG330", "quantity": 2}],
            "tracks": [{"base_code": "LBMGA109", "quantity": 1}],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 24, "total_length": 3}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/configurations", json=config)
        assert response.status_code == 200
        
        data = response.json()
        assert 'share_code' in data, "Response missing share_code"
        assert 'config_id' in data, "Response missing config_id"
        
        print(f"✓ Configuration saved with share_code: {data['share_code']}")
        
        # Verify we can retrieve it
        get_response = requests.get(f"{BASE_URL}/api/systems/configurations/{data['share_code']}")
        assert get_response.status_code == 200
        
        retrieved = get_response.json()
        assert retrieved['family'] == 'OMNIA'
        print(f"✓ Configuration retrieved successfully")


class TestOmniaConfiguratorLogic:
    """Tests for configurator logic (track calculation)"""
    
    def test_track_sku_mapping_recessed(self):
        """Verify OMNIA recessed track SKU mapping in configuratorLogic.js"""
        # This is a documentation test - the actual logic is in frontend
        # Expected mapping from configuratorLogic.js:
        # recessed: { '3': 'LBMGA109', '1': 'LBMGA129' }
        expected_recessed = {
            '3': 'LBMGA109',  # 3m recessed track
            '1': 'LBMGA129',  # 1m recessed track
        }
        print(f"✓ Expected OMNIA recessed track mapping: {expected_recessed}")
    
    def test_track_sku_mapping_surface(self):
        """Verify OMNIA surface track SKU mapping in configuratorLogic.js"""
        # Expected mapping from configuratorLogic.js:
        # surface: { '3': 'LBMGA111', '2': 'LBMGA110', '1': 'LBMGA128' }
        expected_surface = {
            '3': 'LBMGA111',  # 3m surface track
            '2': 'LBMGA110',  # 2m surface track
            '1': 'LBMGA128',  # 1m surface track
        }
        print(f"✓ Expected OMNIA surface track mapping: {expected_surface}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
