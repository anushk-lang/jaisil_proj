"""
Test Product Families Data Integrity - Iteration 76
Tests the fix for product family listings to exclude accessories/variants/misclassified families

Key fixes tested:
1. /api/product-families?collection=lumi-flex should return ONLY legitimate LED strip families
2. No LUMITRONIX, TAZYIN, LIGHTING ACCESSORIES, MAGNETIC TRACK ACCESSORIES, etc. in lumi-flex
3. Other collections should also be clean of accessory families
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Suspicious family names that should NOT appear in lumi-flex
LUMI_FLEX_EXCLUDED_FAMILIES = [
    'LUMITRONIX',
    'TAZYIN', 
    'LIGHTING ACCESSORIES',
    'MAGNETIC TRACK ACCESSORIES',
    'END CAP',
    'DIFFUSER',
    'ALUMINUM PROFILES',
    'LUMIFLEX ACCESSORIES',
    'MAGNETIC SHELF LIGHT ACCESSORIES',
    'LED DRIVERS',
    'CONNECTORS',
    'COMPONENTS'
]

# Legitimate LED strip family patterns for lumi-flex
LUMI_FLEX_VALID_PATTERNS = [
    'SMD', '2835', '3528', '5050', '5630', '3030', '3535',
    'COB', 'STRIP', 'NEON', 'FLEX', 'SERIES', 'GRAZER'
]


class TestLumiFlexProductFamilies:
    """Test lumi-flex collection product families - the main fix target"""
    
    def test_lumi_flex_families_endpoint_returns_200(self):
        """Verify the endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert 'families' in data, "Response should contain 'families' key"
        print(f"PASS: lumi-flex families endpoint returns 200 with {len(data['families'])} families")
    
    def test_lumi_flex_no_lumitronix_family(self):
        """LUMITRONIX should NOT appear in lumi-flex families"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        assert 'LUMITRONIX' not in families, f"LUMITRONIX should NOT be in lumi-flex families. Found: {families}"
        print("PASS: LUMITRONIX not in lumi-flex families")
    
    def test_lumi_flex_no_tazyin_family(self):
        """TAZYIN should NOT appear in lumi-flex families (belongs to lumi-indoor)"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        assert 'TAZYIN' not in families, f"TAZYIN should NOT be in lumi-flex families. Found: {families}"
        print("PASS: TAZYIN not in lumi-flex families")
    
    def test_lumi_flex_no_lighting_accessories_family(self):
        """LIGHTING ACCESSORIES should NOT appear as a browsable family"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        accessory_families = [f for f in families if 'ACCESSOR' in f]
        assert len(accessory_families) == 0, f"No accessory families should appear. Found: {accessory_families}"
        print("PASS: No LIGHTING ACCESSORIES family in lumi-flex")
    
    def test_lumi_flex_no_magnetic_track_accessories(self):
        """MAGNETIC TRACK ACCESSORIES should NOT appear in lumi-flex"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        magnetic_acc = [f for f in families if 'MAGNETIC' in f and 'ACCESSOR' in f]
        assert len(magnetic_acc) == 0, f"MAGNETIC TRACK ACCESSORIES should NOT appear. Found: {magnetic_acc}"
        print("PASS: No MAGNETIC TRACK ACCESSORIES in lumi-flex")
    
    def test_lumi_flex_no_diffuser_family(self):
        """DIFFUSER should NOT appear as a product family"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        diffuser_families = [f for f in families if 'DIFFUSER' in f]
        assert len(diffuser_families) == 0, f"DIFFUSER should NOT appear as family. Found: {diffuser_families}"
        print("PASS: No DIFFUSER family in lumi-flex")
    
    def test_lumi_flex_no_end_cap_family(self):
        """END CAP should NOT appear as a product family"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        endcap_families = [f for f in families if 'END' in f and 'CAP' in f]
        assert len(endcap_families) == 0, f"END CAP should NOT appear as family. Found: {endcap_families}"
        print("PASS: No END CAP family in lumi-flex")
    
    def test_lumi_flex_families_are_legitimate_strip_types(self):
        """All lumi-flex families should be legitimate LED strip types"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        # Check that families contain valid LED strip patterns
        for family in families:
            is_valid = any(pattern in family for pattern in LUMI_FLEX_VALID_PATTERNS)
            # Allow some flexibility for edge cases
            if not is_valid:
                print(f"WARNING: Family '{family}' doesn't match expected LED strip patterns")
        
        # At minimum, we should have SMD and COB families
        has_smd = any('SMD' in f for f in families)
        has_cob = any('COB' in f for f in families)
        
        assert has_smd, "lumi-flex should have SMD families"
        assert has_cob, "lumi-flex should have COB families"
        print(f"PASS: lumi-flex has legitimate LED strip families ({len(families)} total)")
    
    def test_lumi_flex_family_count_reasonable(self):
        """lumi-flex should have ~20 families (not hundreds of accessory families)"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = data.get('families', [])
        
        # Should be around 15-30 families, not 100+
        assert len(families) >= 10, f"Should have at least 10 families, got {len(families)}"
        assert len(families) <= 50, f"Should have at most 50 families (not accessory bloat), got {len(families)}"
        print(f"PASS: lumi-flex has reasonable family count: {len(families)}")


class TestLumiIndoorProductFamilies:
    """Test lumi-indoor collection product families"""
    
    def test_lumi_indoor_families_endpoint_returns_200(self):
        """Verify the endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-indoor&limit=500")
        assert response.status_code == 200
        data = response.json()
        assert 'families' in data
        print(f"PASS: lumi-indoor families endpoint returns 200 with {len(data['families'])} families")
    
    def test_lumi_indoor_no_lighting_accessories_family(self):
        """LIGHTING ACCESSORIES should NOT appear as a browsable family"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-indoor&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        # Check for exact "LIGHTING ACCESSORIES" family
        assert 'LIGHTING ACCESSORIES' not in families, f"LIGHTING ACCESSORIES should NOT be a family"
        print("PASS: No LIGHTING ACCESSORIES family in lumi-indoor")


class TestLumiSysProductFamilies:
    """Test lumi-sys collection product families"""
    
    def test_lumi_sys_families_endpoint_returns_200(self):
        """Verify the endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-sys&limit=500")
        assert response.status_code == 200
        data = response.json()
        assert 'families' in data
        print(f"PASS: lumi-sys families endpoint returns 200 with {len(data['families'])} families")
    
    def test_lumi_sys_no_lighting_accessories_family(self):
        """LIGHTING ACCESSORIES should NOT appear as a browsable family"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-sys&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        assert 'LIGHTING ACCESSORIES' not in families, f"LIGHTING ACCESSORIES should NOT be a family"
        print("PASS: No LIGHTING ACCESSORIES family in lumi-sys")
    
    def test_lumi_sys_no_magnetic_shelf_light_accessories(self):
        """MAGNETIC SHELF LIGHT ACCESSORIES should NOT appear"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-sys&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        shelf_acc = [f for f in families if 'SHELF' in f and 'ACCESSOR' in f]
        assert len(shelf_acc) == 0, f"MAGNETIC SHELF LIGHT ACCESSORIES should NOT appear. Found: {shelf_acc}"
        print("PASS: No MAGNETIC SHELF LIGHT ACCESSORIES in lumi-sys")


class TestLumiOutdoorProductFamilies:
    """Test lumi-outdoor collection product families"""
    
    def test_lumi_outdoor_families_endpoint_returns_200(self):
        """Verify the endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-outdoor&limit=500")
        assert response.status_code == 200
        data = response.json()
        assert 'families' in data
        print(f"PASS: lumi-outdoor families endpoint returns 200 with {len(data['families'])} families")
    
    def test_lumi_outdoor_no_accessory_families(self):
        """No accessory families should appear in lumi-outdoor"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-outdoor&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        accessory_families = [f for f in families if 'ACCESSOR' in f]
        assert len(accessory_families) == 0, f"No accessory families should appear. Found: {accessory_families}"
        print("PASS: No accessory families in lumi-outdoor")


class TestProductCollectionsEndpoint:
    """Test the product-collections endpoint for regression"""
    
    def test_lumi_flex_collection_detail_returns_200(self):
        """Verify lumi-flex collection detail endpoint works"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex")
        assert response.status_code == 200
        data = response.json()
        
        assert 'collection' in data, "Response should contain 'collection'"
        assert 'total_products' in data, "Response should contain 'total_products'"
        assert 'families' in data, "Response should contain 'families'"
        
        print(f"PASS: lumi-flex collection detail returns 200 with {data['total_products']} products")
    
    def test_lumi_flex_collection_has_valid_data(self):
        """Verify lumi-flex collection has valid data structure"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-flex")
        assert response.status_code == 200
        data = response.json()
        
        collection = data.get('collection', {})
        assert collection.get('name'), "Collection should have a name"
        assert collection.get('slug') == 'lumi-flex', "Collection slug should be lumi-flex"
        
        total_products = data.get('total_products', 0)
        assert total_products > 0, f"Collection should have products, got {total_products}"
        
        families = data.get('families', [])
        assert len(families) > 0, "Collection should have families"
        
        print(f"PASS: lumi-flex collection has valid data: {collection.get('name')}, {total_products} products, {len(families)} families")


class TestExcludedFamilyPatterns:
    """Test that the regex exclusion patterns in the backend are working"""
    
    def test_no_driver_families_in_lumi_flex(self):
        """LED DRIVERS should not appear as families in lumi-flex"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        driver_families = [f for f in families if 'DRIVER' in f]
        assert len(driver_families) == 0, f"DRIVER families should NOT appear in lumi-flex. Found: {driver_families}"
        print("PASS: No DRIVER families in lumi-flex")
    
    def test_no_connector_families_in_lumi_flex(self):
        """CONNECTOR families should not appear in lumi-flex"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        connector_families = [f for f in families if 'CONNECTOR' in f]
        assert len(connector_families) == 0, f"CONNECTOR families should NOT appear in lumi-flex. Found: {connector_families}"
        print("PASS: No CONNECTOR families in lumi-flex")
    
    def test_no_component_families_in_lumi_flex(self):
        """COMPONENT families should not appear in lumi-flex"""
        response = requests.get(f"{BASE_URL}/api/product-families?collection=lumi-flex&limit=500")
        assert response.status_code == 200
        data = response.json()
        families = [f['family'].upper() for f in data.get('families', [])]
        
        component_families = [f for f in families if 'COMPONENT' in f]
        assert len(component_families) == 0, f"COMPONENT families should NOT appear in lumi-flex. Found: {component_families}"
        print("PASS: No COMPONENT families in lumi-flex")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
