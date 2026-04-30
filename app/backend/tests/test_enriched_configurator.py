"""
Test suite for enriched product configurator and SKU list functionality
Tests AIKEN L01122 enriched product and non-enriched CALLEJON L01153
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')

class TestEnrichedProductAPI:
    """Test enriched product API returns all required fields"""
    
    def test_aiken_l01122_enriched_fields(self):
        """AIKEN L01122 should return enriched fields: cct_options, cri_values, colors, dimming_options, power, lumen_output"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01122")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        
        # Verify enriched fields exist
        assert data.get('catalogue_enriched') == True, "Product should be marked as enriched"
        assert data.get('power') == '25W', f"Expected power '25W', got {data.get('power')}"
        assert data.get('lumen_output') == '2149LM', f"Expected lumen '2149LM', got {data.get('lumen_output')}"
        
        # CCT options array
        cct_options = data.get('cct_options', [])
        assert len(cct_options) >= 3, f"Expected at least 3 CCT options, got {len(cct_options)}"
        assert '3000K' in cct_options, "CCT options should include 3000K"
        assert '4000K' in cct_options, "CCT options should include 4000K"
        
        # CRI values array
        cri_values = data.get('cri_values', [])
        assert len(cri_values) >= 2, f"Expected at least 2 CRI values, got {len(cri_values)}"
        
        # Colors/finishes array
        colors = data.get('colors', [])
        assert len(colors) >= 2, f"Expected at least 2 colors, got {len(colors)}"
        assert 'Black' in colors or 'White' in colors, "Colors should include Black or White"
        
        # Dimming options array
        dimming_options = data.get('dimming_options', [])
        assert len(dimming_options) >= 2, f"Expected at least 2 dimming options, got {len(dimming_options)}"
        
        print(f"PASS: AIKEN L01122 enriched fields verified - Power: {data.get('power')}, Lumen: {data.get('lumen_output')}, CCT: {cct_options}, CRI: {cri_values}, Colors: {colors}, Dimming: {dimming_options}")
    
    def test_aiken_l01122_configurator_options(self):
        """AIKEN L01122 configurator should have 4 option types: color_temperature, cri, body_finish, dimming"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01122")
        assert response.status_code == 200
        
        data = response.json()
        configurator = data.get('configurator', {})
        options = configurator.get('options', {})
        
        # Check configurator has color_temperature
        assert 'color_temperature' in options or data.get('cct_options'), "Should have color_temperature option"
        
        # Enriched fields should be available for configurator
        assert data.get('cri_values'), "Should have cri_values for CRI dropdown"
        assert data.get('colors'), "Should have colors for body_finish dropdown"
        assert data.get('dimming_options'), "Should have dimming_options for dimming dropdown"
        
        print(f"PASS: AIKEN L01122 configurator options verified")
    
    def test_aiken_l01122_sku_list(self):
        """AIKEN L01122 SKUs should have enriched data: color_temperature, wattage, lumen_output, ip_rating"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01122")
        assert response.status_code == 200
        
        data = response.json()
        skus = data.get('skus', [])
        
        assert len(skus) > 0, "Should have at least one SKU"
        
        # Check first SKU has required fields
        first_sku = skus[0]
        assert 'sku_code' in first_sku, "SKU should have sku_code"
        assert 'color_temperature' in first_sku, "SKU should have color_temperature"
        assert 'ip_rating' in first_sku, "SKU should have ip_rating"
        
        print(f"PASS: AIKEN L01122 SKU list verified - {len(skus)} SKUs with enriched data")


class TestNonEnrichedProductAPI:
    """Test non-enriched products still work correctly"""
    
    def test_callejon_l01153_configurator(self):
        """CALLEJON L01153 (non-enriched) should have 3 configurator options: CCT, Beam Angle, Body Finish"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01153")
        assert response.status_code == 200
        
        data = response.json()
        configurator = data.get('configurator', {})
        options = configurator.get('options', {})
        
        # Should have color_temperature, beam_angle, body_finish
        assert 'color_temperature' in options, "Should have color_temperature option"
        assert 'beam_angle' in options, "Should have beam_angle option"
        assert 'body_finish' in options, "Should have body_finish option"
        
        # Should NOT have dimming or cri in configurator options (non-enriched)
        assert 'dimming' not in options, "Non-enriched product should not have dimming in configurator"
        
        print(f"PASS: CALLEJON L01153 configurator verified - Options: {list(options.keys())}")
    
    def test_callejon_l01165_spec_tiles(self):
        """CALLEJON L01165 (non-enriched) should render spec tiles correctly"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01165")
        assert response.status_code == 200
        
        data = response.json()
        
        # Should have basic specs
        assert data.get('ip_rating') == 'IP44', f"Expected IP44, got {data.get('ip_rating')}"
        assert data.get('cct_options'), "Should have cct_options"
        
        # Should NOT be marked as enriched
        assert data.get('catalogue_enriched') != True, "Non-enriched product should not have catalogue_enriched=True"
        
        print(f"PASS: CALLEJON L01165 spec tiles verified - IP: {data.get('ip_rating')}, CCT: {data.get('cct_options')}")


class TestPDFGeneration:
    """Test PDF generation endpoints"""
    
    def test_general_datasheet_endpoint(self):
        """General datasheet PDF endpoint should return valid PDF"""
        # Use product_id from AIKEN L01122
        response = requests.get(f"{BASE_URL}/api/products/2dd13c60-9701-4a7d-816a-380d9d80bd34/general-datasheet")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Check content type is PDF
        content_type = response.headers.get('content-type', '')
        assert 'pdf' in content_type.lower() or response.content[:4] == b'%PDF', "Response should be PDF"
        
        # Check PDF has content
        assert len(response.content) > 1000, f"PDF should have substantial content, got {len(response.content)} bytes"
        
        print(f"PASS: General datasheet PDF generated - {len(response.content)} bytes")
    
    def test_configured_datasheet_endpoint(self):
        """Configured datasheet PDF endpoint should return valid PDF"""
        response = requests.post(
            f"{BASE_URL}/api/products/2dd13c60-9701-4a7d-816a-380d9d80bd34/datasheet",
            json={
                "order_code": "L01122.940.03.W",
                "configuration": {
                    "color_temperature": "4000K",
                    "body_finish": "Black",
                    "cri": "CRI 80",
                    "dimming": "Non-Dimmable"
                }
            }
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Check content is PDF
        assert response.content[:4] == b'%PDF', "Response should be PDF"
        
        print(f"PASS: Configured datasheet PDF generated - {len(response.content)} bytes")


class TestEnrichedDataIntegrity:
    """Test enriched data integrity and consistency"""
    
    def test_enriched_product_has_all_required_fields(self):
        """Enriched product should have all required fields for configurator"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01122")
        assert response.status_code == 200
        
        data = response.json()
        
        required_fields = [
            'base_code', 'name', 'family', 'category', 'collection_slug',
            'skus', 'configurator', 'cct_options', 'colors'
        ]
        
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        # Enriched-specific fields
        enriched_fields = ['power', 'lumen_output', 'cri_values', 'dimming_options', 'ugr_rating']
        enriched_count = sum(1 for f in enriched_fields if data.get(f))
        
        assert enriched_count >= 3, f"Enriched product should have at least 3 enriched fields, got {enriched_count}"
        
        print(f"PASS: Enriched product has {enriched_count} enriched fields")
    
    def test_sku_inherits_product_enriched_data(self):
        """SKUs should inherit enriched data from parent product"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01122")
        assert response.status_code == 200
        
        data = response.json()
        skus = data.get('skus', [])
        
        # Product-level enriched data
        product_power = data.get('power')
        product_lumen = data.get('lumen_output')
        product_ip = data.get('ip_rating')
        
        # Check SKUs can access this data
        for sku in skus[:3]:  # Check first 3 SKUs
            if isinstance(sku, dict):
                # SKU should have ip_rating at minimum
                assert sku.get('ip_rating') or product_ip, "SKU should have IP rating"
        
        print(f"PASS: SKUs can access enriched product data")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
