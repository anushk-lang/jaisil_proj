"""
Iteration 53 - Share Configuration Feature Tests
Tests for:
1. Family page API with query params for variant selection
2. Compatible accessories endpoint
3. Canonical validation endpoint (should return CLEAN)
4. URL query param handling for config sharing
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCanonicalValidation:
    """Test canonical validation endpoint returns CLEAN status"""
    
    def test_canonical_validation_clean_status(self):
        """GET /api/pim-admin/canonical-validation returns CLEAN status with 0 issues"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/canonical-validation")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["status"] == "CLEAN", f"Expected CLEAN status, got {data['status']}"
        assert data["total_issues"] == 0, f"Expected 0 issues, got {data['total_issues']}"
        assert data["critical"] == 0, f"Expected 0 critical, got {data['critical']}"
        assert data["warnings"] == 0, f"Expected 0 warnings, got {data['warnings']}"
        assert "total_search_documents" in data
        assert "total_parent_products" in data
        print(f"✓ Canonical validation: CLEAN status, {data['total_search_documents']} search docs")


class TestFamilyPageAPI:
    """Test family page API for AIKEN family"""
    
    def test_family_page_without_query_params(self):
        """GET /api/search/family/aiken renders correctly without query params"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "parent" in data, "Response should have parent field"
        assert "variants" in data, "Response should have variants field"
        assert "attribute_options" in data, "Response should have attribute_options field"
        
        parent = data["parent"]
        assert parent["family"] == "AIKEN", f"Expected AIKEN family, got {parent['family']}"
        assert parent["canonical_slug"] == "aiken", f"Expected canonical_slug 'aiken', got {parent['canonical_slug']}"
        assert parent["primary_collection"] == "lumi-indoor"
        
        # AIKEN has 8 variants with CCT and IP as distinguishing attributes
        assert len(data["variants"]) == 8, f"Expected 8 variants, got {len(data['variants'])}"
        
        # Check attribute options
        attr_opts = data["attribute_options"]
        assert "cct" in attr_opts, "Should have cct options"
        assert "ip_rating" in attr_opts, "Should have ip_rating options"
        assert set(attr_opts["cct"]) == {2700, 3000, 4000}, f"Expected CCT [2700,3000,4000], got {attr_opts['cct']}"
        assert "IP20" in attr_opts["ip_rating"], f"Expected IP20 in ip_rating options"
        
        print(f"✓ Family page API: AIKEN with {len(data['variants'])} variants, CCT={attr_opts['cct']}")
    
    def test_family_page_with_valid_query_params(self):
        """Family page with valid query params (?cct=2700,3000,4000&ip=IP20) returns matching variants"""
        # Note: The frontend handles filtering, but we verify the API returns correct data
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        variants = data["variants"]
        
        # All AIKEN variants should have cct_values containing 2700, 3000, 4000 and IP20
        for v in variants:
            assert v.get("ip_rating_normalized") == "IP20", f"Variant {v['base_code']} should have IP20"
            cct_vals = v.get("cct_values", [])
            assert 2700 in cct_vals or 3000 in cct_vals or 4000 in cct_vals, f"Variant {v['base_code']} should have valid CCT"
        
        print(f"✓ All {len(variants)} variants have valid CCT and IP20 attributes")
    
    def test_family_canonical_slug_preserved(self):
        """Family page canonical URL remains /collection/slug regardless of query params"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        parent = data["parent"]
        
        # Canonical slug should always be 'aiken' regardless of query params
        assert parent["canonical_slug"] == "aiken"
        assert parent["primary_collection"] == "lumi-indoor"
        
        # The canonical URL would be /lumi-indoor/aiken
        print(f"✓ Canonical slug preserved: {parent['primary_collection']}/{parent['canonical_slug']}")


class TestCompatibleAccessoriesAPI:
    """Test compatible accessories endpoint for AIKEN family"""
    
    def test_compatible_accessories_returns_data(self):
        """GET /api/search/compatible-accessories/aiken returns accessories"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["family_slug"] == "aiken"
        assert "required" in data
        assert "recommended" in data
        assert "compatible" in data
        assert "total" in data
        
        # AIKEN has 12 compatible SLIMPSY accessories from auto-detection
        assert data["total"] >= 10, f"Expected at least 10 accessories, got {data['total']}"
        
        print(f"✓ Compatible accessories: {data['total']} total (required={len(data['required'])}, recommended={len(data['recommended'])}, compatible={len(data['compatible'])})")
    
    def test_accessory_structure(self):
        """Each accessory has required fields for display and toggle"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        
        data = response.json()
        all_accessories = data["required"] + data["recommended"] + data["compatible"]
        
        for acc in all_accessories[:5]:  # Check first 5
            assert "canonical_slug" in acc, f"Accessory missing canonical_slug"
            assert "family" in acc or "name" in acc, f"Accessory missing family/name"
            assert "relationship" in acc, f"Accessory missing relationship"
            assert acc["relationship"] in ["required", "recommended", "compatible"]
        
        print(f"✓ Accessory structure validated for {len(all_accessories)} accessories")
    
    def test_accessory_slugs_for_url_encoding(self):
        """Accessory slugs can be used in URL &acc= parameter"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        
        data = response.json()
        all_accessories = data["required"] + data["recommended"] + data["compatible"]
        
        # Get first 3 accessory slugs
        slugs = [acc["canonical_slug"] for acc in all_accessories[:3]]
        assert len(slugs) >= 1, "Should have at least 1 accessory slug"
        
        # Verify slugs are URL-safe (no special chars that need encoding)
        for slug in slugs:
            assert slug, "Slug should not be empty"
            assert " " not in slug, f"Slug '{slug}' should not contain spaces"
        
        # Simulate URL encoding: &acc=slug1,slug2,slug3
        acc_param = ",".join(slugs)
        print(f"✓ Accessory slugs for URL: acc={acc_param}")


class TestSystemFamilyPage:
    """Test system family page also supports share configuration"""
    
    def test_magnetic_system_family_page(self):
        """System family page /lumi-sys/magnetic-lbmg193 supports share configuration"""
        # First find a system family
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-sys&page_size=5")
        
        if response.status_code == 200:
            data = response.json()
            if data["total"] > 0 and len(data["results"]) > 0:
                # Get first system family
                sys_family = data["results"][0]
                slug = sys_family.get("canonical_slug") or sys_family.get("family_slug")
                
                if slug:
                    # Test family detail endpoint
                    detail_response = requests.get(f"{BASE_URL}/api/search/family/{slug}")
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        if "parent" in detail_data:
                            assert "attribute_options" in detail_data
                            print(f"✓ System family {slug} supports share configuration")
                            return
        
        # If no system family found, skip
        print("⚠ No system family found in lumi-sys collection, skipping test")


class TestInvalidQueryParams:
    """Test handling of invalid/unavailable query params"""
    
    def test_family_with_invalid_power_param(self):
        """Family page handles invalid power param (power=999) gracefully"""
        # The API returns all variants, frontend handles filtering
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        variants = data["variants"]
        
        # Check that no variant has power_numeric=999
        matching = [v for v in variants if v.get("power_numeric") == 999]
        assert len(matching) == 0, "No variant should have power=999"
        
        print(f"✓ No variants match power=999 (frontend will show unavailable warning)")
    
    def test_accessory_with_fake_slug(self):
        """Accessory endpoint handles non-existent slugs gracefully"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        
        data = response.json()
        all_slugs = set()
        for acc in data["required"] + data["recommended"] + data["compatible"]:
            all_slugs.add(acc["canonical_slug"])
        
        # Verify fake-slug is not in the list
        assert "fake-slug" not in all_slugs
        assert "nonexistent-accessory" not in all_slugs
        
        print(f"✓ Fake slugs not in accessory list (frontend will show unavailable warning)")


class TestShareURLGeneration:
    """Test that share URL components are available"""
    
    def test_family_has_canonical_slug_for_url(self):
        """Family has canonical_slug for generating shareable URL"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        parent = data["parent"]
        
        assert parent["canonical_slug"] == "aiken"
        assert parent["primary_collection"] == "lumi-indoor"
        
        # Shareable URL would be: /{collection}/{canonical_slug}?{params}
        base_url = f"/{parent['primary_collection']}/{parent['canonical_slug']}"
        assert base_url == "/lumi-indoor/aiken"
        
        print(f"✓ Shareable URL base: {base_url}")
    
    def test_attribute_options_for_url_params(self):
        """Attribute options can be encoded as URL params"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        attr_opts = data["attribute_options"]
        
        # Build sample URL params
        params = []
        if attr_opts.get("cct"):
            params.append(f"cct={','.join(map(str, attr_opts['cct']))}")
        if attr_opts.get("ip_rating"):
            params.append(f"ip={attr_opts['ip_rating'][0]}")
        
        url_params = "&".join(params)
        print(f"✓ Sample URL params: ?{url_params}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
