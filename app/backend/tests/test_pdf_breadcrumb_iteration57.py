"""
Test Suite for PDF Generation and Breadcrumb Fixes - Iteration 57
Tests:
1. Breadcrumb navigation with collection and family links
2. General Product Overview PDF generation with product image
3. Per-variant datasheet PDF generation
4. Collection badge link functionality
5. Regression tests for AIKEN product
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')

# Test product IDs
DUSTIN_PRODUCT_ID = "68813923-06c4-4b93-9eba-8e286826a488"
DUSTIN_FAMILY_SLUG = "dustin"
DUSTIN_COLLECTION = "lumi-arc"


class TestFamilyResolution:
    """Test family resolution API for breadcrumb data"""
    
    def test_dustin_family_resolution(self):
        """Test DUSTIN family resolves correctly with collection context"""
        response = requests.get(f"{BASE_URL}/api/search/family/{DUSTIN_FAMILY_SLUG}?collection={DUSTIN_COLLECTION}")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "parent" in data, "Response should contain 'parent' field"
        
        parent = data["parent"]
        assert parent["product_id"] == DUSTIN_PRODUCT_ID, f"Expected product_id {DUSTIN_PRODUCT_ID}"
        assert parent["family"] == "DUSTIN", "Family should be DUSTIN"
        assert parent["primary_collection"] == "lumi-arc", "Collection should be lumi-arc"
        assert parent["canonical_slug"] == "dustin", "Canonical slug should be dustin"
        print(f"✓ DUSTIN family resolution: product_id={parent['product_id']}, family={parent['family']}")
    
    def test_dustin_family_has_primary_image(self):
        """Test DUSTIN family has primary_image for PDF generation"""
        response = requests.get(f"{BASE_URL}/api/search/family/{DUSTIN_FAMILY_SLUG}?collection={DUSTIN_COLLECTION}")
        assert response.status_code == 200
        
        data = response.json()
        parent = data["parent"]
        assert "primary_image" in parent, "Parent should have primary_image field"
        assert parent["primary_image"], "primary_image should not be empty"
        assert parent["primary_image"].startswith("/product-images/"), f"Image path should start with /product-images/, got {parent['primary_image']}"
        print(f"✓ DUSTIN primary_image: {parent['primary_image']}")


class TestProductCatalogAPI:
    """Test product catalog API for breadcrumb and product data"""
    
    def test_dustin_product_catalog_by_id(self):
        """Test fetching DUSTIN product by product_id"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{DUSTIN_PRODUCT_ID}")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        product = response.json()
        assert product["product_id"] == DUSTIN_PRODUCT_ID
        assert product["family"] == "DUSTIN"
        assert "collection_slug" in product or "collection" in product
        print(f"✓ Product catalog: {product['name']}")
    
    def test_dustin_product_has_skus(self):
        """Test DUSTIN product has SKUs for per-variant PDF buttons"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{DUSTIN_PRODUCT_ID}")
        assert response.status_code == 200
        
        product = response.json()
        skus = product.get("skus") or product.get("available_skus") or []
        assert len(skus) > 0, "Product should have SKUs for per-variant PDF buttons"
        print(f"✓ DUSTIN has {len(skus)} SKUs")
    
    def test_dustin_product_has_image(self):
        """Test DUSTIN product has image for PDF generation"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/{DUSTIN_PRODUCT_ID}")
        assert response.status_code == 200
        
        product = response.json()
        primary_image = product.get("primary_image") or (product.get("images", []) or [""])[0]
        assert primary_image, "Product should have primary_image"
        print(f"✓ DUSTIN image: {primary_image}")


class TestGeneralDatasheetPDF:
    """Test General Product Overview PDF generation"""
    
    def test_general_datasheet_returns_200(self):
        """Test general datasheet endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/general-datasheet")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ General datasheet returns 200")
    
    def test_general_datasheet_returns_pdf(self):
        """Test general datasheet returns PDF content type"""
        response = requests.get(f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/general-datasheet")
        assert response.status_code == 200
        
        content_type = response.headers.get("content-type", "")
        assert "application/pdf" in content_type, f"Expected PDF content type, got {content_type}"
        print("✓ General datasheet returns PDF content type")
    
    def test_general_datasheet_size_over_100kb(self):
        """Test general datasheet PDF is > 100KB (indicates image is included)"""
        response = requests.get(f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/general-datasheet")
        assert response.status_code == 200
        
        pdf_size = len(response.content)
        assert pdf_size > 100000, f"PDF should be > 100KB (with image), got {pdf_size} bytes"
        print(f"✓ General datasheet size: {pdf_size} bytes (> 100KB)")


class TestPerVariantDatasheetPDF:
    """Test Per-Variant Datasheet PDF generation"""
    
    def test_per_variant_datasheet_returns_200(self):
        """Test per-variant datasheet endpoint returns 200"""
        payload = {
            "order_code": "LA1163.W.830.SSS.050",
            "configuration": {
                "cct": "3000K",
                "finish": "SSS",
                "beam_angle": "110°",
                "length": "500mm",
                "light_type": "W"
            }
        }
        response = requests.post(
            f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/datasheet",
            json=payload
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ Per-variant datasheet returns 200")
    
    def test_per_variant_datasheet_returns_pdf(self):
        """Test per-variant datasheet returns PDF content type"""
        payload = {
            "order_code": "LA1163.W.830.SSS.050",
            "configuration": {
                "cct": "3000K",
                "finish": "SSS",
                "beam_angle": "110°",
                "length": "500mm",
                "light_type": "W"
            }
        }
        response = requests.post(
            f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/datasheet",
            json=payload
        )
        assert response.status_code == 200
        
        content_type = response.headers.get("content-type", "")
        assert "application/pdf" in content_type, f"Expected PDF content type, got {content_type}"
        print("✓ Per-variant datasheet returns PDF content type")
    
    def test_per_variant_datasheet_size_over_100kb(self):
        """Test per-variant datasheet PDF is > 100KB (indicates image is included)"""
        payload = {
            "order_code": "LA1163.W.830.SSS.050",
            "configuration": {
                "cct": "3000K",
                "finish": "SSS",
                "beam_angle": "110°",
                "length": "500mm",
                "light_type": "W"
            }
        }
        response = requests.post(
            f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/datasheet",
            json=payload
        )
        assert response.status_code == 200
        
        pdf_size = len(response.content)
        assert pdf_size > 100000, f"PDF should be > 100KB (with image), got {pdf_size} bytes"
        print(f"✓ Per-variant datasheet size: {pdf_size} bytes (> 100KB)")
    
    def test_per_variant_datasheet_rgb_variant(self):
        """Test per-variant datasheet for RGB variant"""
        payload = {
            "order_code": "LA1163.RGB.000.SSS.050",
            "configuration": {
                "cct": "RGB",
                "finish": "SSS",
                "beam_angle": "110°",
                "length": "500mm",
                "light_type": "RGB"
            }
        }
        response = requests.post(
            f"{BASE_URL}/api/products/{DUSTIN_PRODUCT_ID}/datasheet",
            json=payload
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ Per-variant datasheet for RGB variant returns 200")


class TestCollectionAPI:
    """Test collection API for breadcrumb links"""
    
    def test_lumi_arc_collection_exists(self):
        """Test lumi-arc collection exists"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-arc")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "collection" in data, "Response should contain 'collection' field"
        print(f"✓ lumi-arc collection exists: {data['collection'].get('name', 'LUMI ARC')}")
    
    def test_lumi_arc_has_products(self):
        """Test lumi-arc collection has products"""
        response = requests.get(f"{BASE_URL}/api/product-collections/lumi-arc")
        assert response.status_code == 200
        
        data = response.json()
        total_products = data.get("total_products", 0)
        assert total_products > 0, "lumi-arc should have products"
        print(f"✓ lumi-arc has {total_products} products")


class TestRegressionAIKEN:
    """Regression tests for AIKEN product (second test product)"""
    
    def test_aiken_family_resolution(self):
        """Test AIKEN family resolves correctly"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "parent" in data, "Response should contain 'parent' field"
        
        parent = data["parent"]
        assert parent["family"] == "AIKEN", f"Family should be AIKEN, got {parent.get('family')}"
        print(f"✓ AIKEN family resolution: product_id={parent['product_id']}")
    
    def test_aiken_general_datasheet(self):
        """Test AIKEN general datasheet generation"""
        # First get the product_id
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        product_id = data["parent"]["product_id"]
        
        # Test general datasheet
        response = requests.get(f"{BASE_URL}/api/products/{product_id}/general-datasheet")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        pdf_size = len(response.content)
        print(f"✓ AIKEN general datasheet: {pdf_size} bytes")


class TestHomepage:
    """Test homepage still loads correctly"""
    
    def test_homepage_loads(self):
        """Test homepage returns 200"""
        response = requests.get(BASE_URL)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ Homepage loads correctly")
    
    def test_collections_api(self):
        """Test collections API for homepage"""
        response = requests.get(f"{BASE_URL}/api/product-collections")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "collections" in data, "Response should contain 'collections' field"
        assert len(data["collections"]) > 0, "Should have at least one collection"
        print(f"✓ Collections API: {len(data['collections'])} collections")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
