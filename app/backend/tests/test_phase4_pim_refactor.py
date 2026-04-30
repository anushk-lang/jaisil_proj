"""
Phase 4 PIM Refactor Tests
Tests for:
- Slug disambiguation (canonical_slug, ambiguous slugs)
- Variant selection configurator
- Accessories endpoint
- Manual review endpoint
- Featured families with canonical_slug
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSlugDisambiguation:
    """Test slug disambiguation logic - Phase 4A"""
    
    def test_unique_slug_returns_direct_family(self):
        """'aiken' is unique slug - should return direct family detail"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Should NOT be disambiguation
        assert data.get("disambiguation") != True, "aiken should return direct family, not disambiguation"
        
        # Should have parent and variants
        assert "parent" in data, "Response should have 'parent' field"
        assert "variants" in data, "Response should have 'variants' field"
        assert data["parent"]["family"].upper() == "AIKEN", f"Expected AIKEN family, got {data['parent'].get('family')}"
    
    def test_canonical_slug_returns_direct_family(self):
        """'reflexo-lb2614' is canonical slug - should return direct family detail"""
        response = requests.get(f"{BASE_URL}/api/search/family/reflexo-lb2614")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Should NOT be disambiguation
        assert data.get("disambiguation") != True, "canonical slug should return direct family"
        
        # Should have parent and variants
        assert "parent" in data, "Response should have 'parent' field"
        assert "variants" in data, "Response should have 'variants' field"
    
    def test_ambiguous_slug_returns_disambiguation(self):
        """'spot' is ambiguous slug (122 entries) - should return disambiguation list"""
        response = requests.get(f"{BASE_URL}/api/search/family/spot")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Should be disambiguation
        assert data.get("disambiguation") == True, "spot should return disambiguation list"
        assert "matches" in data, "Disambiguation should have 'matches' field"
        assert len(data["matches"]) > 1, f"Expected multiple matches, got {len(data.get('matches', []))}"
        
        # Each match should have canonical_slug
        for match in data["matches"][:5]:  # Check first 5
            assert "canonical_slug" in match, f"Match missing canonical_slug: {match}"
            assert match["canonical_slug"] is not None, f"canonical_slug should not be None: {match}"
    
    def test_nonexistent_slug_returns_404(self):
        """Nonexistent slug should return 404"""
        response = requests.get(f"{BASE_URL}/api/search/family/nonexistent-family-xyz")
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    
    def test_disambiguation_matches_have_required_fields(self):
        """Disambiguation matches should have all required fields for UI"""
        response = requests.get(f"{BASE_URL}/api/search/family/spot")
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("disambiguation") == True
        required_fields = ["canonical_slug", "family", "primary_collection", "primary_image", "variant_count"]
        
        for match in data["matches"][:3]:
            for field in required_fields:
                assert field in match, f"Match missing required field '{field}': {match}"


class TestAccessoriesEndpoint:
    """Test accessories endpoint - Phase 4C"""
    
    def test_accessories_returns_results(self):
        """Accessories endpoint should return accessories with categories"""
        response = requests.get(f"{BASE_URL}/api/search/accessories")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert "results" in data, "Response should have 'results' field"
        assert "total" in data, "Response should have 'total' field"
        assert "categories" in data, "Response should have 'categories' field"
        
        # Should have accessories
        assert data["total"] > 0, f"Expected accessories, got total={data['total']}"
        assert len(data["results"]) > 0, "Results should not be empty"
    
    def test_accessories_have_correct_object_class(self):
        """Accessories should have non-luminaire object_class"""
        response = requests.get(f"{BASE_URL}/api/search/accessories")
        assert response.status_code == 200
        data = response.json()
        
        valid_classes = ["accessory", "light_engine", "driver", "connector", "diffuser", "end_cap", "track", "profile"]
        for item in data["results"][:10]:
            assert item.get("object_class") in valid_classes, f"Unexpected object_class: {item.get('object_class')}"
    
    def test_accessories_categories_have_counts(self):
        """Categories should have value and count"""
        response = requests.get(f"{BASE_URL}/api/search/accessories")
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["categories"]) > 0, "Should have category facets"
        for cat in data["categories"]:
            assert "value" in cat, f"Category missing 'value': {cat}"
            assert "count" in cat, f"Category missing 'count': {cat}"
    
    def test_accessories_filter_by_category(self):
        """Should be able to filter accessories by category"""
        # First get categories
        response = requests.get(f"{BASE_URL}/api/search/accessories")
        assert response.status_code == 200
        data = response.json()
        
        if len(data["categories"]) > 0:
            first_cat = data["categories"][0]["value"]
            
            # Filter by category
            filtered_response = requests.get(f"{BASE_URL}/api/search/accessories?category={first_cat}")
            assert filtered_response.status_code == 200
            filtered_data = filtered_response.json()
            
            # Should have fewer or equal results
            assert filtered_data["total"] <= data["total"], "Filtered results should be <= total"


class TestManualReviewEndpoint:
    """Test manual review endpoint - Phase 4D"""
    
    def test_manual_review_returns_counts(self):
        """Manual review endpoint should return edge case counts"""
        response = requests.get(f"{BASE_URL}/api/search/manual-review")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert "summary" in data, "Response should have 'summary' field"
        
        # Check required summary fields
        summary = data["summary"]
        required_fields = ["familyless_products", "orphan_variants", "auto_promoted_parents", "total_review_items"]
        for field in required_fields:
            assert field in summary, f"Summary missing '{field}'"
            assert isinstance(summary[field], int), f"'{field}' should be integer"
    
    def test_manual_review_has_samples(self):
        """Manual review should include sample items"""
        response = requests.get(f"{BASE_URL}/api/search/manual-review")
        assert response.status_code == 200
        data = response.json()
        
        assert "samples" in data, "Response should have 'samples' field"
        assert "familyless" in data["samples"], "Samples should have 'familyless'"
        assert "orphans" in data["samples"], "Samples should have 'orphans'"


class TestFeaturedFamilies:
    """Test featured families endpoint - Phase 4"""
    
    def test_featured_families_have_canonical_slug(self):
        """Featured families should include canonical_slug for URL building"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=8")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert "families" in data, "Response should have 'families' field"
        assert len(data["families"]) > 0, "Should have featured families"
        
        for fam in data["families"]:
            # Should have canonical_slug or family_slug for URL building
            has_slug = fam.get("canonical_slug") or fam.get("family_slug")
            assert has_slug, f"Family missing slug for URL: {fam}"
            assert "primary_collection" in fam, f"Family missing primary_collection: {fam}"


class TestFamilyDetailVariantData:
    """Test family detail endpoint returns proper variant data for configurator - Phase 4B"""
    
    def test_family_detail_has_attribute_options(self):
        """Family detail should return attribute_options for configurator"""
        response = requests.get(f"{BASE_URL}/api/search/family/reflexo-lb2614")
        assert response.status_code == 200
        data = response.json()
        
        assert "attribute_options" in data, "Response should have 'attribute_options'"
        attr_opts = data["attribute_options"]
        
        # Check expected attribute types
        expected_attrs = ["power", "beam_angle", "cct", "ip_rating", "body_finish"]
        for attr in expected_attrs:
            assert attr in attr_opts, f"attribute_options missing '{attr}'"
    
    def test_family_variants_have_filter_fields(self):
        """Variants should have fields needed for configurator filtering"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken")
        assert response.status_code == 200
        data = response.json()
        
        assert "variants" in data
        if len(data["variants"]) > 0:
            variant = data["variants"][0]
            # Check for filterable fields
            filterable_fields = ["power_numeric", "beam_angle_numeric", "cct_values", "ip_rating_normalized", "body_finish_normalized"]
            has_at_least_one = any(variant.get(f) is not None for f in filterable_fields)
            assert has_at_least_one, f"Variant should have at least one filterable field: {variant}"
    
    def test_family_detail_has_sibling_families(self):
        """Family detail should return sibling families for related products"""
        response = requests.get(f"{BASE_URL}/api/search/family/reflexo-lb2614")
        assert response.status_code == 200
        data = response.json()
        
        assert "sibling_families" in data, "Response should have 'sibling_families'"
        # Siblings should have canonical_slug for linking
        for sib in data.get("sibling_families", [])[:3]:
            has_slug = sib.get("canonical_slug") or sib.get("family_slug")
            assert has_slug, f"Sibling missing slug: {sib}"


class TestProductListingCanonicalSlug:
    """Test product listing returns canonical_slug for card links"""
    
    def test_products_have_canonical_slug(self):
        """Products in listing should have canonical_slug for family links"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-indoor&page_size=10")
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data
        for product in data["results"][:5]:
            # Should have canonical_slug or family_slug
            has_slug = product.get("canonical_slug") or product.get("family_slug")
            assert has_slug, f"Product missing slug for family link: {product.get('name')}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
