"""
Test iteration 100: Image path migration and OMNIA variant count fixes
Tests:
1. ILUME-DIM fixtures have no /files/ paths in images
2. OMNIA fixtures show proper variant_count > 1 (e.g., LBMG330 should have ~12 variants)
3. OMNIA accessories count reduced (should be ~47, not 411)
4. External drivers deduplicated (should be ~30, not 50+)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestIlumeDimImagePaths:
    """Verify ILUME-DIM fixtures have migrated image paths (no /files/)"""
    
    def test_ilume_dim_api_returns_200(self):
        """GET /api/systems/families/ilume-dim returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: ILUME-DIM API returns 200")
    
    def test_ilume_dim_fixtures_no_files_path(self):
        """All ILUME-DIM fixtures should NOT have /files/ in image path"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        fixtures = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'fixtures':
                fixtures = comp.get('options', [])
                break
        
        assert len(fixtures) > 0, "No fixtures found in ILUME-DIM"
        print(f"Found {len(fixtures)} fixtures in ILUME-DIM")
        
        files_path_count = 0
        null_image_count = 0
        valid_image_count = 0
        
        for f in fixtures:
            image = f.get('image')
            if image is None:
                null_image_count += 1
            elif '/files/' in image:
                files_path_count += 1
                print(f"  FAIL: {f.get('base_code')} has /files/ path: {image}")
            else:
                valid_image_count += 1
        
        print(f"  Valid images: {valid_image_count}")
        print(f"  Null images: {null_image_count}")
        print(f"  /files/ paths: {files_path_count}")
        
        assert files_path_count == 0, f"Found {files_path_count} fixtures with /files/ path"
        assert null_image_count == 0, f"Found {null_image_count} fixtures with null images"
        print("PASS: All ILUME-DIM fixtures have valid image paths (no /files/)")
    
    def test_ilume_dim_has_30_fixtures(self):
        """ILUME-DIM should have 30 deduplicated fixtures"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        fixtures = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'fixtures':
                fixtures = comp.get('options', [])
                break
        
        fixture_count = len(fixtures)
        print(f"ILUME-DIM fixture count: {fixture_count}")
        assert fixture_count == 30, f"Expected 30 fixtures, got {fixture_count}"
        print("PASS: ILUME-DIM has 30 fixtures")


class TestOmniaVariantCounts:
    """Verify OMNIA fixtures show proper variant counts from global data"""
    
    def test_omnia_api_returns_200(self):
        """GET /api/systems/families/omnia returns 200"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: OMNIA API returns 200")
    
    def test_omnia_lbmg330_has_multiple_variants(self):
        """LBMG330 should have variant_count > 1 (expected ~12)"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'fixtures':
                fixtures = comp.get('options', [])
                break
        
        lbmg330 = None
        for f in fixtures:
            if f.get('base_code') == 'LBMG330':
                lbmg330 = f
                break
        
        assert lbmg330 is not None, "LBMG330 not found in OMNIA fixtures"
        
        variant_count = lbmg330.get('specs', {}).get('variant_count', 0)
        print(f"LBMG330 variant_count: {variant_count}")
        
        assert variant_count > 1, f"LBMG330 should have variant_count > 1, got {variant_count}"
        assert variant_count >= 10, f"LBMG330 should have ~12 variants, got {variant_count}"
        print(f"PASS: LBMG330 has {variant_count} variants (expected ~12)")
    
    def test_omnia_fixtures_have_variant_badges(self):
        """Multiple OMNIA fixtures should have variant_count > 1"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'fixtures':
                fixtures = comp.get('options', [])
                break
        
        fixtures_with_variants = []
        for f in fixtures:
            vc = f.get('specs', {}).get('variant_count', 0)
            if vc > 1:
                fixtures_with_variants.append({
                    'base_code': f.get('base_code'),
                    'variant_count': vc
                })
        
        print(f"Fixtures with variant_count > 1: {len(fixtures_with_variants)}")
        for fv in fixtures_with_variants[:10]:
            print(f"  {fv['base_code']}: {fv['variant_count']} var.")
        
        assert len(fixtures_with_variants) > 5, f"Expected multiple fixtures with variants, got {len(fixtures_with_variants)}"
        print(f"PASS: {len(fixtures_with_variants)} fixtures have variant badges")


class TestOmniaAccessoriesDeduplication:
    """Verify OMNIA accessories are deduplicated (should be ~47, not 411)"""
    
    def test_omnia_accessories_count_reduced(self):
        """OMNIA accessories should be ~47 (deduplicated), not 411"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        accessories = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'accessories':
                accessories = comp.get('options', [])
                break
        
        acc_count = len(accessories)
        print(f"OMNIA accessories count: {acc_count}")
        
        # Should be around 47, definitely not 411
        assert acc_count < 100, f"Accessories should be deduplicated (~47), got {acc_count}"
        assert acc_count >= 30, f"Accessories count too low, got {acc_count}"
        print(f"PASS: OMNIA accessories deduplicated to {acc_count} (expected ~47)")
    
    def test_omnia_metadata_accessories_count(self):
        """Metadata should reflect deduplicated accessories count"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        metadata_acc_count = data.get('metadata', {}).get('counts', {}).get('accessories', 0)
        print(f"OMNIA metadata accessories count: {metadata_acc_count}")
        
        # Metadata count should match actual deduplicated count
        assert metadata_acc_count < 100, f"Metadata accessories should be ~47, got {metadata_acc_count}"
        print(f"PASS: OMNIA metadata accessories count is {metadata_acc_count}")


class TestExternalDriversDeduplication:
    """Verify external drivers are deduplicated (should be ~30, not 50+)"""
    
    def test_omnia_drivers_deduplicated(self):
        """OMNIA should have ~30 deduplicated external drivers"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        drivers = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'drivers':
                drivers = comp.get('options', [])
                break
        
        driver_count = len(drivers)
        print(f"OMNIA drivers count: {driver_count}")
        
        # Should be around 30 (deduplicated from ~50)
        assert driver_count <= 35, f"Drivers should be deduplicated (~30), got {driver_count}"
        assert driver_count >= 20, f"Drivers count too low, got {driver_count}"
        print(f"PASS: OMNIA drivers deduplicated to {driver_count} (expected ~30)")


class TestOmniaImagePaths:
    """Verify OMNIA fixtures have migrated image paths (no /files/)"""
    
    def test_omnia_fixtures_no_files_path(self):
        """All OMNIA fixtures should NOT have /files/ in image path"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        fixtures = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'fixtures':
                fixtures = comp.get('options', [])
                break
        
        files_path_count = 0
        for f in fixtures:
            image = f.get('image')
            if image and '/files/' in image:
                files_path_count += 1
                print(f"  FAIL: {f.get('base_code')} has /files/ path: {image}")
        
        assert files_path_count == 0, f"Found {files_path_count} fixtures with /files/ path"
        print("PASS: All OMNIA fixtures have valid image paths (no /files/)")


class TestInfrastructureComponents:
    """Verify infrastructure components render correctly"""
    
    def test_ilume_dim_tracks(self):
        """ILUME-DIM should have 6 track profiles"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        tracks = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'tracks':
                tracks = comp.get('options', [])
                break
        
        track_count = len(tracks)
        print(f"ILUME-DIM tracks count: {track_count}")
        assert track_count == 6, f"Expected 6 tracks, got {track_count}"
        print("PASS: ILUME-DIM has 6 track profiles")
    
    def test_ilume_dim_power_supplies(self):
        """ILUME-DIM should have 3 native power supplies"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        drivers = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'drivers':
                drivers = comp.get('options', [])
                break
        
        driver_count = len(drivers)
        print(f"ILUME-DIM drivers count: {driver_count}")
        assert driver_count == 3, f"Expected 3 drivers, got {driver_count}"
        print("PASS: ILUME-DIM has 3 power supplies")
    
    def test_ilume_dim_connectors(self):
        """ILUME-DIM should have connectors"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        connectors = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'connectors':
                connectors = comp.get('options', [])
                break
        
        connector_count = len(connectors)
        print(f"ILUME-DIM connectors count: {connector_count}")
        assert connector_count > 0, "Expected connectors, got 0"
        print(f"PASS: ILUME-DIM has {connector_count} connectors")
    
    def test_omnia_tracks(self):
        """OMNIA should have 6 track profiles"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        tracks = []
        for comp in data.get('components', []):
            if comp.get('component_type') == 'tracks':
                tracks = comp.get('options', [])
                break
        
        track_count = len(tracks)
        print(f"OMNIA tracks count: {track_count}")
        assert track_count == 6, f"Expected 6 tracks, got {track_count}"
        print("PASS: OMNIA has 6 track profiles")


class TestConfiguratorsWork:
    """Verify configurators still work with presets"""
    
    def test_ilume_dim_has_presets(self):
        """ILUME-DIM should have presets"""
        response = requests.get(f"{BASE_URL}/api/systems/families/ilume-dim")
        data = response.json()
        
        presets = data.get('presets', [])
        print(f"ILUME-DIM presets count: {len(presets)}")
        assert len(presets) >= 3, f"Expected at least 3 presets, got {len(presets)}"
        
        for p in presets:
            print(f"  Preset: {p.get('name')}")
        
        print("PASS: ILUME-DIM has presets")
    
    def test_omnia_has_presets(self):
        """OMNIA should have presets"""
        response = requests.get(f"{BASE_URL}/api/systems/families/omnia")
        data = response.json()
        
        presets = data.get('presets', [])
        print(f"OMNIA presets count: {len(presets)}")
        assert len(presets) >= 3, f"Expected at least 3 presets, got {len(presets)}"
        
        for p in presets:
            print(f"  Preset: {p.get('name')}")
        
        print("PASS: OMNIA has presets")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
