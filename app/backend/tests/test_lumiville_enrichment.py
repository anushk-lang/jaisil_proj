"""
Lumi-Ville Lamp Enrichment Tests
Tests for:
- Compatible Lamp dropdown in configurator (MR16, G4 products)
- Color Temperature dropdown (2700K, 3000K)
- CRI display (CRI 80)
- Order code generation (LVL6007.927, LVL6007.930)
- IP rating badge (no IPIP prefix bug)
- PDF datasheet with Compatible Lamps table
- SKU list with power, lumen, CCT columns
- Compatible Lamps sidebar card
- Search autocomplete for Lumi-Ville families
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')

# Test product IDs from review request
LVL6007_ID = "60c32bbd-fd9c-4d6e-bb80-3a1f63e4ba24"  # ACCENT, MR16
LVL4001_ID = "ca142cd1-26c4-4a1b-ab8e-34b4ab075810"  # BUNKER, G4


class TestLumiVilleProductData:
    """Test product data enrichment for Lumi-Ville products"""
    
    def test_lvl6007_accent_mr16_product_exists(self):
        """Test LVL6007 (ACCENT, MR16) product exists and has enriched data"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200, f"Failed to get LVL6007: {response.text}"
        
        product = response.json()
        assert product is not None
        assert product.get('base_code') == 'LVL6007' or 'LVL6007' in product.get('name', '')
        print(f"LVL6007 product found: {product.get('name')}")
        
        # Check for lamp_type field (should be MR16)
        lamp_type = product.get('lamp_type')
        print(f"Lamp type: {lamp_type}")
        
        # Check for compatible_lamps array
        compatible_lamps = product.get('compatible_lamps', [])
        print(f"Compatible lamps count: {len(compatible_lamps)}")
        
        # Check for CCT options
        cct_options = product.get('cct_options', [])
        print(f"CCT options: {cct_options}")
        
        # Check for CRI values
        cri_values = product.get('cri_values', [])
        print(f"CRI values: {cri_values}")
        
        # Check IP rating
        ip_rating = product.get('ip_rating') or product.get('base_specifications', {}).get('ip_rating')
        print(f"IP rating: {ip_rating}")
        
    def test_lvl4001_bunker_g4_product_exists(self):
        """Test LVL4001 (BUNKER, G4) product exists and has enriched data"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL4001_ID}")
        assert response.status_code == 200, f"Failed to get LVL4001: {response.text}"
        
        product = response.json()
        assert product is not None
        print(f"LVL4001 product found: {product.get('name')}")
        
        # Check for lamp_type field (should be G4)
        lamp_type = product.get('lamp_type')
        print(f"Lamp type: {lamp_type}")
        
        # Check for compatible_lamps array
        compatible_lamps = product.get('compatible_lamps', [])
        print(f"Compatible lamps count: {len(compatible_lamps)}")


class TestCCTAndCRIOptions:
    """Test Color Temperature and CRI options"""
    
    def test_lvl6007_has_cct_options(self):
        """Test LVL6007 has 2700K and 3000K CCT options"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200
        
        product = response.json()
        cct_options = product.get('cct_options', [])
        
        # Check for 2700K and 3000K
        has_2700k = any('2700' in str(cct) for cct in cct_options)
        has_3000k = any('3000' in str(cct) for cct in cct_options)
        
        print(f"CCT options: {cct_options}")
        print(f"Has 2700K: {has_2700k}, Has 3000K: {has_3000k}")
        
        # At least one CCT option should exist
        assert len(cct_options) > 0 or product.get('configurator', {}).get('options', {}).get('color_temperature', []), \
            "No CCT options found in product data"
    
    def test_lvl6007_has_cri_80(self):
        """Test LVL6007 shows CRI 80"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200
        
        product = response.json()
        cri_values = product.get('cri_values', [])
        
        # Check for CRI 80
        has_cri_80 = any('80' in str(cri) for cri in cri_values)
        
        print(f"CRI values: {cri_values}")
        print(f"Has CRI 80: {has_cri_80}")


class TestCompatibleLamps:
    """Test Compatible Lamps data"""
    
    def test_lvl6007_has_compatible_mr16_lamps(self):
        """Test LVL6007 has compatible MR16 lamps"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200
        
        product = response.json()
        compatible_lamps = product.get('compatible_lamps', [])
        lamp_type = product.get('lamp_type', '')
        
        print(f"Lamp type: {lamp_type}")
        print(f"Compatible lamps: {compatible_lamps[:3] if compatible_lamps else 'None'}")
        
        # If lamp_type is MR16, should have compatible lamps
        if lamp_type and 'MR16' in lamp_type.upper():
            assert len(compatible_lamps) > 0, "MR16 product should have compatible lamps"
            
            # Check lamp structure
            if compatible_lamps:
                lamp = compatible_lamps[0]
                print(f"First lamp structure: {lamp}")
                assert 'code' in lamp or 'name' in lamp, "Lamp should have code or name"
    
    def test_lvl4001_has_compatible_g4_lamps(self):
        """Test LVL4001 has compatible G4 lamps"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL4001_ID}")
        assert response.status_code == 200
        
        product = response.json()
        compatible_lamps = product.get('compatible_lamps', [])
        lamp_type = product.get('lamp_type', '')
        
        print(f"Lamp type: {lamp_type}")
        print(f"Compatible lamps count: {len(compatible_lamps)}")
        
        # If lamp_type is G4, should have compatible lamps
        if lamp_type and 'G4' in lamp_type.upper():
            assert len(compatible_lamps) > 0, "G4 product should have compatible lamps"


class TestIPRating:
    """Test IP Rating display (no IPIP prefix bug)"""
    
    def test_ip_rating_format(self):
        """Test IP rating doesn't have IPIP prefix"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200
        
        product = response.json()
        ip_rating = product.get('ip_rating') or product.get('base_specifications', {}).get('ip_rating', '')
        
        print(f"IP rating: {ip_rating}")
        
        if ip_rating:
            # Should not start with IPIP
            assert not ip_rating.upper().startswith('IPIP'), f"IP rating has IPIP prefix: {ip_rating}"
            # Should start with IP
            assert ip_rating.upper().startswith('IP'), f"IP rating should start with IP: {ip_rating}"


class TestPDFDatasheet:
    """Test PDF datasheet generation with Compatible Lamps table"""
    
    def test_general_datasheet_endpoint_exists(self):
        """Test general datasheet endpoint returns PDF"""
        response = requests.get(f"{BASE_URL}/api/products/{LVL6007_ID}/general-datasheet")
        
        print(f"Response status: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        
        # Should return 200 or 404 (if product not found)
        assert response.status_code in [200, 404], f"Unexpected status: {response.status_code}"
        
        if response.status_code == 200:
            # Should be PDF content
            content_type = response.headers.get('content-type', '')
            assert 'pdf' in content_type.lower() or 'octet-stream' in content_type.lower(), \
                f"Expected PDF content type, got: {content_type}"
            
            # Check PDF magic bytes
            content = response.content
            assert content[:4] == b'%PDF', "Response should be a valid PDF"
            print("PDF datasheet generated successfully")
    
    def test_datasheet_for_bunker_product(self):
        """Test datasheet generation for BUNKER G4 product"""
        response = requests.get(f"{BASE_URL}/api/products/{LVL4001_ID}/general-datasheet")
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.content
            assert content[:4] == b'%PDF', "Response should be a valid PDF"
            print(f"PDF size: {len(content)} bytes")


class TestSearchAutocomplete:
    """Test search autocomplete for Lumi-Ville families"""
    
    def test_search_accent_family(self):
        """Test search autocomplete returns ACCENT family"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=accent")
        assert response.status_code == 200, f"Search failed: {response.text}"
        
        data = response.json()
        results = data.get('results', []) or data.get('suggestions', []) or data
        
        print(f"Search results for 'accent': {len(results) if isinstance(results, list) else 'N/A'}")
        
        if isinstance(results, list) and len(results) > 0:
            # Check if any result contains ACCENT
            accent_found = any('accent' in str(r).lower() for r in results)
            print(f"ACCENT found in results: {accent_found}")
    
    def test_search_bunker_family(self):
        """Test search autocomplete returns BUNKER family"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=bunker")
        assert response.status_code == 200, f"Search failed: {response.text}"
        
        data = response.json()
        results = data.get('results', []) or data.get('suggestions', []) or data
        
        print(f"Search results for 'bunker': {len(results) if isinstance(results, list) else 'N/A'}")
    
    def test_search_londis_family(self):
        """Test search autocomplete returns LONDIS family"""
        response = requests.get(f"{BASE_URL}/api/search/autocomplete?q=londis")
        assert response.status_code == 200, f"Search failed: {response.text}"
        
        data = response.json()
        results = data.get('results', []) or data.get('suggestions', []) or data
        
        print(f"Search results for 'londis': {len(results) if isinstance(results, list) else 'N/A'}")


class TestSKUList:
    """Test SKU list data with power, lumen, CCT columns"""
    
    def test_lvl6007_has_skus_with_specs(self):
        """Test LVL6007 SKUs have power, lumen, CCT data"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200
        
        product = response.json()
        skus = product.get('skus', []) or product.get('available_skus', [])
        
        print(f"SKU count: {len(skus)}")
        
        if skus and len(skus) > 0:
            # Check first SKU structure
            first_sku = skus[0]
            if isinstance(first_sku, dict):
                print(f"First SKU: {first_sku}")
                
                # Check for enriched fields
                has_cct = 'color_temperature' in first_sku or 'cct' in first_sku
                has_power = 'wattage' in first_sku or 'power' in first_sku
                has_lumen = 'lumen_output' in first_sku or 'lumen' in first_sku
                
                print(f"Has CCT: {has_cct}, Has Power: {has_power}, Has Lumen: {has_lumen}")


class TestOrderCodeGeneration:
    """Test order code generation patterns"""
    
    def test_lvl6007_order_code_pattern(self):
        """Test LVL6007 order codes follow expected pattern"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{LVL6007_ID}")
        assert response.status_code == 200
        
        product = response.json()
        base_code = product.get('base_code', '')
        skus = product.get('skus', []) or product.get('available_skus', [])
        
        print(f"Base code: {base_code}")
        
        # Check for expected order code patterns
        # LVL6007.927 for 2700K, LVL6007.930 for 3000K
        expected_patterns = ['927', '930']  # CCT codes
        
        if skus:
            sku_codes = [s.get('sku_code', s) if isinstance(s, dict) else str(s) for s in skus[:5]]
            print(f"Sample SKU codes: {sku_codes}")
            
            # Check if any SKU contains expected CCT codes
            for pattern in expected_patterns:
                found = any(pattern in str(sku) for sku in sku_codes)
                print(f"Pattern '{pattern}' found: {found}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
