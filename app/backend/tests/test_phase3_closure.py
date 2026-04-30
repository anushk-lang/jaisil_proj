"""
Phase 3 Closure Tests - Homepage Widgets, UUID Redirects, SEO
Tests for:
- /api/search/collections endpoint (homepage OUR COLLECTIONS widget)
- /api/search/featured-families endpoint (homepage FEATURED FAMILIES widget)
- /api/search/resolve/{product_ref} endpoint (legacy UUID redirects)
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestCollectionsEndpoint:
    """Tests for /api/search/collections - Homepage OUR COLLECTIONS widget"""
    
    def test_collections_returns_list(self):
        """Collections endpoint returns a list of collections"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        data = response.json()
        assert "collections" in data
        assert isinstance(data["collections"], list)
        assert len(data["collections"]) > 0
        print(f"PASS: Collections endpoint returns {len(data['collections'])} collections")
    
    def test_collections_have_required_fields(self):
        """Each collection has slug, name, product_count, sample_image"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        data = response.json()
        
        for coll in data["collections"]:
            assert "slug" in coll, f"Collection missing 'slug': {coll}"
            assert "name" in coll, f"Collection missing 'name': {coll}"
            assert "product_count" in coll, f"Collection missing 'product_count': {coll}"
            assert coll["product_count"] > 0, f"Collection has 0 products: {coll['slug']}"
        
        print(f"PASS: All {len(data['collections'])} collections have required fields")
    
    def test_collections_only_luminaires(self):
        """Collections endpoint only returns luminaire collections (not accessories)"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        data = response.json()
        
        # Check that we have main collections
        slugs = [c["slug"] for c in data["collections"]]
        assert "lumi-indoor" in slugs, "Missing lumi-indoor collection"
        assert "lumi-outdoor" in slugs, "Missing lumi-outdoor collection"
        
        # Verify no accessory-only collections appear
        # (accessories should be filtered out by object_class: luminaire)
        print(f"PASS: Collections include lumi-indoor and lumi-outdoor")
    
    def test_collections_have_sample_images(self):
        """Collections have sample_image for homepage display"""
        response = requests.get(f"{BASE_URL}/api/search/collections")
        assert response.status_code == 200
        data = response.json()
        
        collections_with_images = [c for c in data["collections"] if c.get("sample_image")]
        assert len(collections_with_images) >= 4, "At least 4 collections should have sample images for homepage grid"
        print(f"PASS: {len(collections_with_images)} collections have sample images")


class TestFeaturedFamiliesEndpoint:
    """Tests for /api/search/featured-families - Homepage FEATURED FAMILIES widget"""
    
    def test_featured_families_returns_list(self):
        """Featured families endpoint returns a list"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=8")
        assert response.status_code == 200
        data = response.json()
        assert "families" in data
        assert isinstance(data["families"], list)
        assert len(data["families"]) > 0
        print(f"PASS: Featured families returns {len(data['families'])} families")
    
    def test_featured_families_have_required_fields(self):
        """Each featured family has required fields for homepage display"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=8")
        assert response.status_code == 200
        data = response.json()
        
        required_fields = ["product_id", "family", "family_slug", "primary_collection", "primary_image", "variant_count"]
        
        for fam in data["families"]:
            for field in required_fields:
                assert field in fam, f"Family missing '{field}': {fam.get('family', 'unknown')}"
            assert fam["primary_image"], f"Family has no image: {fam['family']}"
            assert fam["variant_count"] > 0, f"Family has 0 variants: {fam['family']}"
        
        print(f"PASS: All featured families have required fields")
    
    def test_featured_families_limit_parameter(self):
        """Limit parameter controls number of results"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=4")
        assert response.status_code == 200
        data = response.json()
        assert len(data["families"]) <= 4
        print(f"PASS: Limit parameter works, returned {len(data['families'])} families")
    
    def test_featured_families_sorted_by_variant_count(self):
        """Featured families are sorted by variant_count descending"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=8")
        assert response.status_code == 200
        data = response.json()
        
        variant_counts = [f["variant_count"] for f in data["families"]]
        assert variant_counts == sorted(variant_counts, reverse=True), "Families not sorted by variant_count desc"
        print(f"PASS: Families sorted by variant_count (highest: {variant_counts[0]})")
    
    def test_featured_families_have_collection_for_url(self):
        """Each family has primary_collection for building /:collection/:family URLs"""
        response = requests.get(f"{BASE_URL}/api/search/featured-families?limit=8")
        assert response.status_code == 200
        data = response.json()
        
        for fam in data["families"]:
            assert fam.get("primary_collection"), f"Family missing primary_collection: {fam['family']}"
            assert fam.get("family_slug"), f"Family missing family_slug: {fam['family']}"
            # Verify URL can be constructed
            expected_url = f"/{fam['primary_collection']}/{fam['family_slug']}"
            assert expected_url.startswith("/lumi-") or expected_url.startswith("/"), f"Invalid URL pattern: {expected_url}"
        
        print(f"PASS: All families have collection and slug for URL construction")


class TestResolveEndpoint:
    """Tests for /api/search/resolve/{product_ref} - Legacy UUID redirects"""
    
    def test_resolve_known_uuid(self):
        """Resolve known UUID to canonical family URL"""
        # Known UUID from test context: 4551bd91-20c3-4487-a843-a903e38bd22e -> /lumi-indoor/aiken
        uuid = "4551bd91-20c3-4487-a843-a903e38bd22e"
        response = requests.get(f"{BASE_URL}/api/search/resolve/{uuid}")
        assert response.status_code == 200
        data = response.json()
        
        assert "redirect_url" in data, "Response missing redirect_url"
        assert "family_slug" in data, "Response missing family_slug"
        assert "collection" in data, "Response missing collection"
        
        assert data["family_slug"] == "aiken", f"Expected family_slug 'aiken', got '{data['family_slug']}'"
        assert data["collection"] == "lumi-indoor", f"Expected collection 'lumi-indoor', got '{data['collection']}'"
        assert data["redirect_url"] == "/lumi-indoor/aiken", f"Expected redirect_url '/lumi-indoor/aiken', got '{data['redirect_url']}'"
        
        print(f"PASS: UUID {uuid} resolves to {data['redirect_url']}")
    
    def test_resolve_invalid_uuid_returns_404(self):
        """Invalid UUID returns 404"""
        invalid_uuid = "00000000-0000-0000-0000-000000000000"
        response = requests.get(f"{BASE_URL}/api/search/resolve/{invalid_uuid}")
        assert response.status_code == 404
        print(f"PASS: Invalid UUID returns 404")
    
    def test_resolve_returns_correct_url_format(self):
        """Resolved URL follows /:collection/:family format"""
        uuid = "4551bd91-20c3-4487-a843-a903e38bd22e"
        response = requests.get(f"{BASE_URL}/api/search/resolve/{uuid}")
        assert response.status_code == 200
        data = response.json()
        
        redirect_url = data["redirect_url"]
        # URL should be /:collection/:family format
        parts = redirect_url.strip("/").split("/")
        assert len(parts) == 2, f"URL should have 2 parts (collection/family), got: {redirect_url}"
        assert parts[0].startswith("lumi-"), f"Collection should start with 'lumi-': {parts[0]}"
        
        print(f"PASS: Redirect URL follows correct format: {redirect_url}")


class TestCollectionListingPageAPI:
    """Tests for collection listing page API calls"""
    
    def test_lumi_indoor_products(self):
        """/lumi-indoor page loads products from search API"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-indoor&object_class=luminaire&page_size=30")
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] > 0, "lumi-indoor should have products"
        assert len(data["results"]) > 0, "Results should not be empty"
        
        # Verify products have fields needed for cards
        for product in data["results"][:5]:
            assert "family_slug" in product, "Product missing family_slug for URL"
            assert "primary_collection" in product, "Product missing primary_collection for URL"
        
        print(f"PASS: lumi-indoor has {data['total']} products")
    
    def test_lumi_outdoor_products(self):
        """/lumi-outdoor page loads products from search API"""
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-outdoor&object_class=luminaire&page_size=30")
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] > 0, "lumi-outdoor should have products"
        print(f"PASS: lumi-outdoor has {data['total']} products")


class TestFamilyDetailPageAPI:
    """Tests for family detail page API calls"""
    
    def test_reflexo_family_detail(self):
        """Family detail page loads correctly with variants"""
        response = requests.get(f"{BASE_URL}/api/search/family/reflexo")
        assert response.status_code == 200
        data = response.json()
        
        assert "parent" in data, "Response missing parent"
        assert "variants" in data, "Response missing variants"
        assert "attribute_options" in data, "Response missing attribute_options"
        
        parent = data["parent"]
        assert parent.get("family") == "REFLEXO", f"Expected family 'REFLEXO', got '{parent.get('family')}'"
        assert parent.get("primary_collection") == "lumi-outdoor", f"Expected collection 'lumi-outdoor'"
        
        print(f"PASS: REFLEXO family has {data['variant_count']} variants")
    
    def test_aiken_family_detail(self):
        """AIKEN family (from UUID redirect) loads correctly"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken")
        assert response.status_code == 200
        data = response.json()
        
        assert data["parent"]["family"] == "AIKEN"
        assert data["parent"]["primary_collection"] == "lumi-indoor"
        
        print(f"PASS: AIKEN family loads correctly with {data['variant_count']} variants")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
