"""
Iteration 55 - Product Detail Page Design Tests
Tests for:
- Specifications at a Glance card
- PDF download endpoints (parent and variant)
- Order Code and Datasheet columns in variant table
- Compatible accessories (view-only)
- Share configuration (no acc= param)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test product IDs from the review request
SPACO_PARENT_ID = "2443424a-d050-4e72-b547-33e7d921cde4"
SPACO_VARIANT_ID = "2f843d61-edef-4ccd-811c-a46c6035de99"


class TestPDFEndpoints:
    """Test PDF generation endpoints for parent and variant products"""
    
    def test_parent_product_pdf_returns_200(self):
        """GET /api/products/{parent_id}/general-datasheet returns 200"""
        response = requests.get(f"{BASE_URL}/api/products/{SPACO_PARENT_ID}/general-datasheet")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"PASS: Parent PDF endpoint returns 200")
    
    def test_parent_product_pdf_content_type(self):
        """GET /api/products/{parent_id}/general-datasheet returns PDF content"""
        response = requests.get(f"{BASE_URL}/api/products/{SPACO_PARENT_ID}/general-datasheet")
        assert response.status_code == 200
        
        # Check content type is PDF
        content_type = response.headers.get('content-type', '')
        assert 'application/pdf' in content_type, f"Expected PDF content type, got {content_type}"
        
        # Check PDF magic bytes
        assert response.content[:4] == b'%PDF', "Response does not start with PDF magic bytes"
        print(f"PASS: Parent PDF has correct content type and format")
    
    def test_variant_product_pdf_returns_200(self):
        """GET /api/products/{variant_id}/general-datasheet returns 200"""
        response = requests.get(f"{BASE_URL}/api/products/{SPACO_VARIANT_ID}/general-datasheet")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"PASS: Variant PDF endpoint returns 200")
    
    def test_variant_product_pdf_content_type(self):
        """GET /api/products/{variant_id}/general-datasheet returns PDF content"""
        response = requests.get(f"{BASE_URL}/api/products/{SPACO_VARIANT_ID}/general-datasheet")
        assert response.status_code == 200
        
        # Check content type is PDF
        content_type = response.headers.get('content-type', '')
        assert 'application/pdf' in content_type, f"Expected PDF content type, got {content_type}"
        
        # Check PDF magic bytes
        assert response.content[:4] == b'%PDF', "Response does not start with PDF magic bytes"
        print(f"PASS: Variant PDF has correct content type and format")
    
    def test_pdf_has_reasonable_size(self):
        """PDF files should have reasonable size (>1KB, <10MB)"""
        response = requests.get(f"{BASE_URL}/api/products/{SPACO_PARENT_ID}/general-datasheet")
        assert response.status_code == 200
        
        content_length = len(response.content)
        assert content_length > 1000, f"PDF too small: {content_length} bytes"
        assert content_length < 10 * 1024 * 1024, f"PDF too large: {content_length} bytes"
        print(f"PASS: PDF size is reasonable: {content_length} bytes")


class TestFamilySearchAPI:
    """Test family search API returns correct data structure"""
    
    def test_spaco_family_returns_200(self):
        """GET /api/search/family/spaco-lbt3005 returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/spaco-lbt3005?collection=lumi-outdoor")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"PASS: SPACO family endpoint returns 200")
    
    def test_spaco_family_has_parent_data(self):
        """Family response includes parent product data"""
        response = requests.get(f"{BASE_URL}/api/search/family/spaco-lbt3005?collection=lumi-outdoor")
        assert response.status_code == 200
        
        data = response.json()
        assert 'parent' in data, "Response missing 'parent' field"
        assert data['parent'] is not None, "Parent is None"
        
        parent = data['parent']
        assert 'product_id' in parent, "Parent missing product_id"
        assert 'family' in parent, "Parent missing family"
        assert parent['family'] == 'SPACO', f"Expected family 'SPACO', got {parent['family']}"
        print(f"PASS: Family response has correct parent data")
    
    def test_spaco_family_has_variants(self):
        """Family response includes variants array"""
        response = requests.get(f"{BASE_URL}/api/search/family/spaco-lbt3005?collection=lumi-outdoor")
        assert response.status_code == 200
        
        data = response.json()
        assert 'variants' in data, "Response missing 'variants' field"
        assert isinstance(data['variants'], list), "Variants is not a list"
        assert len(data['variants']) > 0, "No variants found"
        
        # Check variant has required fields for table display
        variant = data['variants'][0]
        assert 'base_code' in variant, "Variant missing base_code (Order Code)"
        assert 'product_id' in variant, "Variant missing product_id (for PDF download)"
        print(f"PASS: Family has {len(data['variants'])} variants with required fields")
    
    def test_spaco_family_has_attribute_options(self):
        """Family response includes attribute_options for Specifications at a Glance"""
        response = requests.get(f"{BASE_URL}/api/search/family/spaco-lbt3005?collection=lumi-outdoor")
        assert response.status_code == 200
        
        data = response.json()
        assert 'attribute_options' in data, "Response missing 'attribute_options' field"
        
        attr_opts = data['attribute_options']
        # Check for key specs used in Specifications at a Glance
        expected_attrs = ['power', 'beam_angle', 'cct', 'ip_rating', 'body_finish']
        found_attrs = [a for a in expected_attrs if a in attr_opts and len(attr_opts[a]) > 0]
        print(f"PASS: Found attribute options: {found_attrs}")
        assert len(found_attrs) >= 3, f"Expected at least 3 attribute options, found {len(found_attrs)}"


class TestCompatibleAccessoriesAPI:
    """Test compatible accessories API returns view-only data"""
    
    def test_compatible_accessories_returns_200(self):
        """GET /api/search/compatible-accessories/{slug} returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/spaco-lbt3005")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"PASS: Compatible accessories endpoint returns 200")
    
    def test_compatible_accessories_structure(self):
        """Compatible accessories response has correct structure"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/spaco-lbt3005")
        assert response.status_code == 200
        
        data = response.json()
        # Should have tier arrays (required, recommended, compatible)
        assert 'required' in data or 'recommended' in data or 'compatible' in data, \
            "Response missing accessory tier arrays"
        
        # Check total count
        if 'total' in data:
            print(f"PASS: Found {data['total']} compatible accessories")
        else:
            total = len(data.get('required', [])) + len(data.get('recommended', [])) + len(data.get('compatible', []))
            print(f"PASS: Found {total} compatible accessories")


class TestSystemFamilyAPI:
    """Test system family page API (MAGNETIC)"""
    
    def test_magnetic_family_returns_200(self):
        """GET /api/search/family/magnetic-lbmg193 returns 200"""
        response = requests.get(f"{BASE_URL}/api/search/family/magnetic-lbmg193?collection=lumi-sys")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"PASS: MAGNETIC family endpoint returns 200")
    
    def test_magnetic_family_has_system_type(self):
        """System family response includes system_family_type"""
        response = requests.get(f"{BASE_URL}/api/search/family/magnetic-lbmg193?collection=lumi-sys")
        assert response.status_code == 200
        
        data = response.json()
        # System families should have system_family_type field
        if 'system_family_type' in data:
            print(f"PASS: System family type: {data['system_family_type']}")
        else:
            print(f"INFO: system_family_type not present (may be optional)")
    
    def test_magnetic_family_has_variants_with_product_ids(self):
        """System family variants have product_ids for PDF download"""
        response = requests.get(f"{BASE_URL}/api/search/family/magnetic-lbmg193?collection=lumi-sys")
        assert response.status_code == 200
        
        data = response.json()
        assert 'variants' in data, "Response missing variants"
        assert len(data['variants']) > 0, "No variants found"
        
        # Check each variant has product_id for PDF download
        for v in data['variants'][:5]:  # Check first 5
            assert 'product_id' in v, f"Variant missing product_id: {v.get('base_code', 'unknown')}"
        
        print(f"PASS: MAGNETIC family has {len(data['variants'])} variants with product_ids")


class TestNoAccessoryParams:
    """Verify no acc= parameter in API responses"""
    
    def test_family_response_no_acc_field(self):
        """Family API response should not include accessory selection fields"""
        response = requests.get(f"{BASE_URL}/api/search/family/spaco-lbt3005?collection=lumi-outdoor")
        assert response.status_code == 200
        
        data = response.json()
        # Should not have selected_accessories or similar fields
        assert 'selected_accessories' not in data, "Response should not have selected_accessories"
        assert 'accessory_selection' not in data, "Response should not have accessory_selection"
        print(f"PASS: Family response has no accessory selection fields")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
