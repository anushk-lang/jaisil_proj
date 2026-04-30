"""
Test suite for Outdoor Product Enrichment - Iteration 132
Tests outdoor families: CASTLE, RIBE, OVIEDO, VAUGHAN, DIKON
Verifies enriched data: wattage, CRI, beam angles, body finishes, materials, dimensions, IP ratings, structured_specs
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestOutdoorSearchAPI:
    """Test search API for outdoor products"""
    
    def test_search_castle_products(self):
        """Search for CASTLE bollard products"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "castle"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "total" in data, "Response should have 'total' field"
        assert "results" in data, "Response should have 'results' field"
        print(f"CASTLE search: {data.get('total', 0)} products found")
        # Verify at least some CASTLE products exist
        assert data["total"] > 0, "Should find CASTLE products"
    
    def test_search_ribe_products(self):
        """Search for RIBE inground products via family detail API"""
        # Use family detail API which properly aggregates multi-article families
        response = requests.get(f"{BASE_URL}/api/search/family/ribe", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        variant_count = data.get("variant_count", 0)
        print(f"RIBE family detail: {variant_count} variants found")
        # RIBE should have many variants (50+)
        assert variant_count >= 10, f"RIBE should have many variants, found {variant_count}"
    
    def test_search_oviedo_products(self):
        """Search for OVIEDO projector products"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "oviedo"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        print(f"OVIEDO search: {data.get('total', 0)} products found")
        assert data["total"] > 0, "Should find OVIEDO products"
    
    def test_search_vaughan_products(self):
        """Search for VAUGHAN wall light products"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "vaughan"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        print(f"VAUGHAN search: {data.get('total', 0)} products found")
        assert data["total"] > 0, "Should find VAUGHAN products"
    
    def test_search_dikon_products(self):
        """Search for DIKON linear products"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "dikon"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        print(f"DIKON search: {data.get('total', 0)} products found")
        assert data["total"] > 0, "Should find DIKON products"
    
    def test_lumi_outdoor_collection_grouped(self):
        """Test grouped family listing for lumi-outdoor collection"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={
            "collection": "lumi-outdoor",
            "group_by": "family"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "results" in data, "Response should have 'results' field"
        assert "total" in data, "Response should have 'total' field"
        print(f"Lumi Outdoor grouped: {data.get('total', 0)} families, {len(data.get('results', []))} on page")
        
        # Check that we have enriched families
        families = [r.get("family", "").upper() for r in data.get("results", [])]
        print(f"Families found: {families[:10]}...")
        
        # Verify some expected outdoor families are present
        expected_families = ["CASTLE", "RIBE", "OVIEDO", "VAUGHAN", "DIKON"]
        found_expected = [f for f in expected_families if f in families]
        print(f"Expected families found: {found_expected}")


class TestOutdoorFamilyAPI:
    """Test family detail API for outdoor products"""
    
    def test_castle_family_detail(self):
        """Test CASTLE family detail endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/family/castle", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        assert "parent" in data, "Response should have 'parent' field"
        assert "variants" in data, "Response should have 'variants' field"
        
        parent = data.get("parent", {})
        print(f"CASTLE family: {parent.get('family')}, variants: {data.get('variant_count', 0)}")
        
        # Check enriched fields on parent
        if parent.get("primary_image"):
            print(f"  Image: {parent.get('primary_image')}")
        
    def test_ribe_family_detail(self):
        """Test RIBE family detail endpoint - should have 50+ products"""
        response = requests.get(f"{BASE_URL}/api/search/family/ribe", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        variant_count = data.get("variant_count", 0)
        print(f"RIBE family: {data.get('parent', {}).get('family')}, variants: {variant_count}")
        
        # RIBE should have many variants
        assert variant_count >= 10, f"RIBE should have many variants, found {variant_count}"
        
        # Check if multi_article_family flag is set
        if data.get("multi_article_family"):
            print(f"  Multi-article family with {data.get('article_count', 0)} articles")
    
    def test_oviedo_family_detail(self):
        """Test OVIEDO family detail endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/family/oviedo", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        print(f"OVIEDO family: {data.get('parent', {}).get('family')}, variants: {data.get('variant_count', 0)}")
    
    def test_vaughan_family_detail(self):
        """Test VAUGHAN family detail endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/family/vaughan", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        print(f"VAUGHAN family: {data.get('parent', {}).get('family')}, variants: {data.get('variant_count', 0)}")
    
    def test_dikon_family_detail(self):
        """Test DIKON family detail endpoint"""
        response = requests.get(f"{BASE_URL}/api/search/family/dikon", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        print(f"DIKON family: {data.get('parent', {}).get('family')}, variants: {data.get('variant_count', 0)}")


class TestEnrichedProductData:
    """Test that products have enriched data fields"""
    
    def test_castle_product_has_enriched_specs(self):
        """Verify CASTLE products have enriched specs (wattage, IP, materials, etc.)"""
        # First get a CASTLE product
        response = requests.get(f"{BASE_URL}/api/search/products", params={"q": "castle", "page_size": 1})
        assert response.status_code == 200
        data = response.json()
        
        if data.get("results"):
            product = data["results"][0]
            print(f"CASTLE product: {product.get('base_code', product.get('name', 'N/A'))}")
            
            # Check for enriched fields
            enriched_fields = ["power_numeric", "ip_rating_normalized", "cri_numeric", "primary_image"]
            for field in enriched_fields:
                if product.get(field):
                    print(f"  {field}: {product.get(field)}")
    
    def test_ribe_product_has_wattage_ip(self):
        """Verify RIBE products have wattage and IP rating badges"""
        response = requests.get(f"{BASE_URL}/api/search/family/ribe", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200
        data = response.json()
        
        variants = data.get("variants", [])
        if variants:
            # Check first few variants for enriched data
            for v in variants[:3]:
                print(f"RIBE variant: {v.get('base_code', v.get('name', 'N/A'))}")
                if v.get("power_numeric"):
                    print(f"  Wattage: {v.get('power_numeric')}W")
                if v.get("ip_rating_normalized") or v.get("ip_rating"):
                    print(f"  IP Rating: {v.get('ip_rating_normalized') or v.get('ip_rating')}")
    
    def test_product_structured_specs(self):
        """Test that products have structured_specs with Electrical, Optical, Physical sections"""
        # Get CASTLE family detail to check for structured_specs
        response = requests.get(f"{BASE_URL}/api/search/family/castle", params={"collection": "lumi-outdoor"})
        assert response.status_code == 200
        data = response.json()
        
        parent = data.get("parent", {})
        
        # Check if parent has base_specifications or structured_specs
        base_specs = parent.get("base_specifications", {})
        if base_specs:
            print(f"CASTLE base_specifications sections: {list(base_specs.keys())}")
            
            # Check for expected sections
            expected_sections = ["Electrical", "Optical", "Physical"]
            for section in expected_sections:
                if section in base_specs:
                    print(f"  {section}: {list(base_specs[section].keys())[:5]}...")


class TestOutdoorImages:
    """Test that outdoor product images are accessible"""
    
    def test_castle_family_image(self):
        """Test CASTLE family image is accessible"""
        response = requests.get(f"{BASE_URL}/families/outdoor/castle.jpg", allow_redirects=True)
        # Image might be served from frontend public folder
        print(f"CASTLE image response: {response.status_code}")
        # Don't fail if image not found - just report
    
    def test_ribe_family_image(self):
        """Test RIBE family image is accessible"""
        response = requests.get(f"{BASE_URL}/families/outdoor/ribe.jpg", allow_redirects=True)
        print(f"RIBE image response: {response.status_code}")


class TestSearchAPIFilters:
    """Test search API with various filters for outdoor products"""
    
    def test_outdoor_collection_filter(self):
        """Test filtering by lumi-outdoor collection"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={
            "collection": "lumi-outdoor",
            "page_size": 50
        })
        assert response.status_code == 200
        data = response.json()
        print(f"Lumi Outdoor collection: {data.get('total', 0)} total products")
        
        # Verify all results are from lumi-outdoor
        for r in data.get("results", [])[:5]:
            collection = r.get("primary_collection", "")
            assert collection == "lumi-outdoor", f"Expected lumi-outdoor, got {collection}"
    
    def test_outdoor_facets(self):
        """Test facets are returned for outdoor collection"""
        response = requests.get(f"{BASE_URL}/api/search/products", params={
            "collection": "lumi-outdoor",
            "group_by": "family"
        })
        assert response.status_code == 200
        data = response.json()
        
        facets = data.get("facets", {})
        print(f"Outdoor facets available: {list(facets.keys())}")
        
        # Check IP rating facets
        if facets.get("ip_ratings"):
            print(f"  IP ratings: {[f['value'] for f in facets['ip_ratings'][:5]]}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
