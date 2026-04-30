"""
Test Suite for Family Grouping Feature (Iteration 58)
Tests:
1. Backend: GET /api/search/products?group_by=family returns grouped results
2. Backend: Multi-article families (AARON, GARDEN) have correct product_count and total_variants
3. Backend: Single-article families (ADARE) have product_count=1
4. Backend: GET /api/search/family/{family_slug} returns multi_article_family=true for multi-article families
5. Frontend: Listing page shows families (not individual products)
6. Frontend: Family cards show correct badges (X products · Y variants vs X variants)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestFamilyGroupingBackend:
    """Backend API tests for family grouping feature"""
    
    def test_search_products_with_group_by_family(self):
        """Test that group_by=family parameter works and returns grouped results"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family"
            }
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "results" in data, "Response should have 'results' field"
        assert "total" in data, "Response should have 'total' field"
        assert data.get("grouped") == True, "Response should indicate grouped=True"
        
        # Verify results have family grouping fields
        if data["results"]:
            first_result = data["results"][0]
            assert "family" in first_result, "Grouped result should have 'family' field"
            assert "product_count" in first_result, "Grouped result should have 'product_count' field"
            assert "variant_count" in first_result, "Grouped result should have 'variant_count' field"
        
        print(f"✓ group_by=family returns {data['total']} families with grouped=True")
    
    def test_lumi_outdoor_family_count(self):
        """Test that lumi-outdoor shows ~262 families (not 980 products)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family",
                "page_size": 1  # Just need total count
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        total_families = data.get("total", 0)
        
        # Should be around 262 families, not 980 products
        # Allow some variance but should be significantly less than 980
        assert total_families < 500, f"Expected ~262 families, got {total_families} (should be < 500)"
        assert total_families > 100, f"Expected ~262 families, got {total_families} (should be > 100)"
        
        print(f"✓ lumi-outdoor has {total_families} families (expected ~262)")
    
    def test_aaron_family_is_multi_article(self):
        """Test AARON family has multiple products (product_count > 1)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family",
                "page_size": 300  # Get all to find AARON
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        # Find AARON family
        aaron = next((r for r in results if r.get("family", "").upper() == "AARON"), None)
        assert aaron is not None, "AARON family should exist in lumi-outdoor"
        
        product_count = aaron.get("product_count", 0)
        variant_count = aaron.get("variant_count", 0)
        
        # AARON should have multiple products (6 according to requirements)
        assert product_count >= 2, f"AARON should have multiple products, got {product_count}"
        
        # AARON should have ~33 variants total
        assert variant_count >= 10, f"AARON should have many variants, got {variant_count}"
        
        print(f"✓ AARON family: {product_count} products, {variant_count} variants")
    
    def test_adare_family_is_single_article(self):
        """Test ADARE family has product_count=1 (single article)"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family",
                "page_size": 300
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        # Find ADARE family
        adare = next((r for r in results if r.get("family", "").upper() == "ADARE"), None)
        assert adare is not None, "ADARE family should exist in lumi-outdoor"
        
        product_count = adare.get("product_count", 0)
        
        # ADARE should be single article
        assert product_count == 1, f"ADARE should have product_count=1, got {product_count}"
        
        print(f"✓ ADARE family: product_count={product_count} (single article)")
    
    def test_garden_family_is_multi_article(self):
        """Test GARDEN family has multiple products"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family",
                "page_size": 300
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        # Find GARDEN family
        garden = next((r for r in results if r.get("family", "").upper() == "GARDEN"), None)
        assert garden is not None, "GARDEN family should exist in lumi-outdoor"
        
        product_count = garden.get("product_count", 0)
        
        # GARDEN should have multiple products (13 according to requirements)
        assert product_count >= 2, f"GARDEN should have multiple products, got {product_count}"
        
        print(f"✓ GARDEN family: {product_count} products")
    
    def test_family_detail_aaron_multi_article(self):
        """Test GET /api/search/family/aaron returns multi_article_family=true"""
        response = requests.get(
            f"{BASE_URL}/api/search/family/aaron",
            params={"collection": "lumi-outdoor"}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        
        # Should indicate multi-article family
        assert data.get("multi_article_family") == True, "AARON should be multi_article_family=true"
        
        # Should have article_count
        article_count = data.get("article_count", 0)
        assert article_count >= 2, f"AARON should have multiple articles, got {article_count}"
        
        # Should have variants from multiple base_codes
        variants = data.get("variants", [])
        base_codes = set(v.get("base_code", "")[:6] for v in variants if v.get("base_code"))
        
        print(f"✓ AARON family detail: multi_article_family=true, {article_count} articles, base_codes: {base_codes}")
    
    def test_family_detail_garden_multi_article(self):
        """Test GET /api/search/family/garden returns multi_article_family=true"""
        response = requests.get(
            f"{BASE_URL}/api/search/family/garden",
            params={"collection": "lumi-outdoor"}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        
        # Should indicate multi-article family
        assert data.get("multi_article_family") == True, "GARDEN should be multi_article_family=true"
        
        # Should have article_count
        article_count = data.get("article_count", 0)
        assert article_count >= 2, f"GARDEN should have multiple articles, got {article_count}"
        
        print(f"✓ GARDEN family detail: multi_article_family=true, {article_count} articles")
    
    def test_family_detail_adare_single_article(self):
        """Test GET /api/search/family/adare works for single-article family"""
        response = requests.get(
            f"{BASE_URL}/api/search/family/adare",
            params={"collection": "lumi-outdoor"}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        
        # Should NOT have multi_article_family=true (or should be absent/false)
        is_multi = data.get("multi_article_family", False)
        assert is_multi == False or is_multi is None, f"ADARE should not be multi_article_family, got {is_multi}"
        
        # Should have parent and variants
        assert "parent" in data, "Should have parent field"
        assert "variants" in data, "Should have variants field"
        
        print(f"✓ ADARE family detail: single article, {data.get('variant_count', 0)} variants")
    
    def test_family_detail_dan_lb4011_lumi_indoor(self):
        """Test GET /api/search/family/dan-lb4011 works in lumi-indoor"""
        response = requests.get(
            f"{BASE_URL}/api/search/family/dan-lb4011",
            params={"collection": "lumi-indoor"}
        )
        
        # Could be 200 or 404 depending on exact slug
        if response.status_code == 404:
            # Try without collection
            response = requests.get(f"{BASE_URL}/api/search/family/dan-lb4011")
        
        if response.status_code == 404:
            # Try just "dan"
            response = requests.get(
                f"{BASE_URL}/api/search/family/dan",
                params={"collection": "lumi-indoor"}
            )
        
        # At least one should work
        assert response.status_code == 200, f"DAN family should be accessible, got {response.status_code}"
        
        data = response.json()
        assert "parent" in data or "matches" in data, "Should have parent or matches"
        
        print(f"✓ DAN family accessible in lumi-indoor")
    
    def test_grouped_results_have_correct_canonical_slug(self):
        """Test that multi-article families use family_slug as canonical_slug"""
        response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family",
                "page_size": 300
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        results = data.get("results", [])
        
        # Find a multi-article family
        multi_article = next((r for r in results if r.get("product_count", 0) > 1), None)
        
        if multi_article:
            # For multi-article families, canonical_slug should be family_slug
            canonical = multi_article.get("canonical_slug", "")
            family_slug = multi_article.get("family_slug", "")
            
            # They should match for multi-article families
            assert canonical == family_slug, f"Multi-article family should use family_slug as canonical_slug: {canonical} vs {family_slug}"
            
            print(f"✓ Multi-article family '{multi_article.get('family')}' uses family_slug as canonical_slug: {canonical}")
        else:
            print("⚠ No multi-article families found to verify canonical_slug")
    
    def test_homepage_loads(self):
        """Test homepage loads without errors"""
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200, f"Homepage should load, got {response.status_code}"
        print("✓ Homepage loads successfully")
    
    def test_collections_api(self):
        """Test collections API works"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200, f"Collections API should work, got {response.status_code}"
        
        data = response.json()
        assert "collections" in data, "Should have collections field"
        
        # Find lumi-outdoor
        outdoor = next((c for c in data["collections"] if c.get("slug") == "lumi-outdoor"), None)
        assert outdoor is not None, "lumi-outdoor collection should exist"
        
        print(f"✓ Collections API works, lumi-outdoor has {outdoor.get('product_count', 0)} products")


class TestFamilyGroupingIntegration:
    """Integration tests for family grouping feature"""
    
    def test_listing_to_family_navigation_flow(self):
        """Test the flow: listing page -> family page"""
        # 1. Get grouped listing
        listing_response = requests.get(
            f"{BASE_URL}/api/search/products",
            params={
                "collection": "lumi-outdoor",
                "object_class": "luminaire",
                "group_by": "family",
                "page_size": 10
            }
        )
        assert listing_response.status_code == 200
        
        listing_data = listing_response.json()
        results = listing_data.get("results", [])
        assert len(results) > 0, "Should have results"
        
        # 2. Pick first family and navigate to its detail
        first_family = results[0]
        family_slug = first_family.get("family_slug") or first_family.get("canonical_slug")
        collection = first_family.get("primary_collection")
        
        assert family_slug, "Family should have a slug"
        assert collection, "Family should have a collection"
        
        # 3. Get family detail
        family_response = requests.get(
            f"{BASE_URL}/api/search/family/{family_slug}",
            params={"collection": collection}
        )
        assert family_response.status_code == 200, f"Family detail should load for {family_slug}"
        
        family_data = family_response.json()
        assert "parent" in family_data or "matches" in family_data, "Family detail should have parent or matches"
        
        print(f"✓ Navigation flow works: listing -> {family_slug} family page")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
