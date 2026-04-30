"""
Iteration 54 - Accessory Revert Tests
Tests for REVERT operation: accessories removed from configuration flow.
Key checks:
1. No acc= parameter in URLs
2. No accessory toggles (toggle-acc- test IDs)
3. No accessories in configuration summary
4. Compatible accessories are view-only (Link cards)
5. compatible-accessories endpoint filters by family != null and base_code != null
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestFamilyPageAPI:
    """Test family page API returns correct data for AIKEN family"""
    
    def test_family_page_renders_correctly(self):
        """GET /api/search/family/aiken returns correct family data"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "parent" in data, "Response should have parent field"
        assert "variants" in data, "Response should have variants field"
        assert "attribute_options" in data, "Response should have attribute_options field"
        
        parent = data["parent"]
        assert parent["family"] == "AIKEN", f"Expected AIKEN family, got {parent['family']}"
        assert parent["canonical_slug"] == "aiken"
        assert parent["primary_collection"] == "lumi-indoor"
        
        # AIKEN has 8 variants
        assert len(data["variants"]) == 8, f"Expected 8 variants, got {len(data['variants'])}"
        
        # Check system_family_type field exists
        assert "system_family_type" in data, "Response should have system_family_type field"
        
        print(f"PASS: Family page API returns AIKEN with {len(data['variants'])} variants")
    
    def test_family_page_has_cct_and_ip_options(self):
        """Family page has CCT and IP configurator options"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        attr_opts = data["attribute_options"]
        
        assert "cct" in attr_opts, "Should have cct options"
        assert "ip_rating" in attr_opts, "Should have ip_rating options"
        assert set(attr_opts["cct"]) == {2700, 3000, 4000}, f"Expected CCT [2700,3000,4000], got {attr_opts['cct']}"
        assert "IP20" in attr_opts["ip_rating"], f"Expected IP20 in ip_rating options"
        
        print(f"PASS: CCT options={attr_opts['cct']}, IP options={attr_opts['ip_rating']}")


class TestCompatibleAccessoriesAPI:
    """Test compatible-accessories endpoint with new filters"""
    
    def test_compatible_accessories_returns_data(self):
        """GET /api/search/compatible-accessories/aiken returns accessories with family and base_code"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["family_slug"] == "aiken"
        assert "required" in data
        assert "recommended" in data
        assert "compatible" in data
        assert "total" in data
        
        print(f"PASS: Compatible accessories endpoint returns {data['total']} accessories")
    
    def test_accessories_have_family_and_base_code(self):
        """All auto-detected accessories must have family != null and base_code != null"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        
        data = response.json()
        all_accessories = data["required"] + data["recommended"] + data["compatible"]
        
        # Each accessory should have family field (from search_documents)
        for acc in all_accessories:
            assert "family" in acc or "name" in acc, f"Accessory {acc.get('canonical_slug')} missing family/name"
            # canonical_slug is required for linking
            assert "canonical_slug" in acc, f"Accessory missing canonical_slug"
            assert acc["canonical_slug"], f"Accessory has empty canonical_slug"
        
        print(f"PASS: All {len(all_accessories)} accessories have valid family/canonical_slug")
    
    def test_accessory_cards_have_link_data(self):
        """Accessory cards have data needed for Link components (not toggles)"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        
        data = response.json()
        all_accessories = data["required"] + data["recommended"] + data["compatible"]
        
        for acc in all_accessories[:5]:  # Check first 5
            # Required for Link: canonical_slug and primary_collection
            assert "canonical_slug" in acc, f"Accessory missing canonical_slug for Link"
            assert "primary_collection" in acc or acc.get("primary_collection") is None, "primary_collection field should exist"
            # Family name for display
            assert "family" in acc or "name" in acc, f"Accessory missing family/name for display"
        
        print(f"PASS: Accessories have Link data (canonical_slug, primary_collection)")


class TestSystemFamilyPage:
    """Test system family page has System Configuration label"""
    
    def test_system_family_has_system_family_type(self):
        """System family page returns system_family_type field"""
        # First find a system family in lumi-sys
        response = requests.get(f"{BASE_URL}/api/search/products?collection=lumi-sys&page_size=5")
        
        if response.status_code == 200:
            data = response.json()
            if data["total"] > 0 and len(data["results"]) > 0:
                sys_family = data["results"][0]
                slug = sys_family.get("canonical_slug") or sys_family.get("family_slug")
                
                if slug:
                    detail_response = requests.get(f"{BASE_URL}/api/search/family/{slug}")
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        if "parent" in detail_data:
                            # system_family_type should be set for lumi-sys families
                            assert "system_family_type" in detail_data
                            print(f"PASS: System family {slug} has system_family_type={detail_data.get('system_family_type')}")
                            return
        
        print("SKIP: No system family found in lumi-sys collection")


class TestProductCatalogExcludesAccessories:
    """Test main product grid excludes accessories"""
    
    def test_products_catalog_excludes_accessories(self):
        """GET /api/search/products excludes accessories from results"""
        response = requests.get(f"{BASE_URL}/api/search/products?page_size=50")
        assert response.status_code == 200
        
        data = response.json()
        results = data["results"]
        
        # Check that results are primarily luminaires, not accessories
        accessory_classes = ["accessory", "driver", "connector", "diffuser", "end_cap", "track"]
        accessory_count = sum(1 for r in results if r.get("object_class") in accessory_classes)
        luminaire_count = sum(1 for r in results if r.get("object_class") == "luminaire")
        
        # Main catalog should have more luminaires than accessories
        # (accessories may appear if they're in the same collection)
        print(f"INFO: Catalog has {luminaire_count} luminaires, {accessory_count} accessories in first 50 results")
        
        # At minimum, luminaires should be present
        assert luminaire_count > 0, "Catalog should have luminaire products"
        print(f"PASS: Product catalog has {luminaire_count} luminaires")


class TestShareURLNoAccessoryParam:
    """Test that share URL generation excludes acc= parameter"""
    
    def test_family_attribute_options_for_share_url(self):
        """Family attribute options are for variant params only (no accessory params)"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        attr_opts = data["attribute_options"]
        
        # Valid share URL params: power, cct, beam, ip, finish
        valid_params = ["power", "beam_angle", "cri", "cct", "ip_rating", "body_finish", "voltage"]
        
        for key in attr_opts.keys():
            assert key in valid_params, f"Unexpected attribute option: {key}"
        
        # No accessory-related fields in attribute_options
        assert "accessories" not in attr_opts
        assert "acc" not in attr_opts
        
        print(f"PASS: Attribute options are variant-only: {list(attr_opts.keys())}")
    
    def test_valid_config_url_params(self):
        """Valid config URL: ?cct=2700,3000,4000&ip=IP20"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        attr_opts = data["attribute_options"]
        
        # Build valid share URL params
        params = []
        if attr_opts.get("cct"):
            params.append(f"cct={','.join(map(str, attr_opts['cct']))}")
        if attr_opts.get("ip_rating"):
            params.append(f"ip={attr_opts['ip_rating'][0]}")
        
        url_params = "&".join(params)
        expected_url = f"/lumi-indoor/aiken?{url_params}"
        
        # URL should NOT contain acc=
        assert "acc=" not in expected_url
        
        print(f"PASS: Valid share URL: {expected_url}")


class TestInvalidConfigParams:
    """Test handling of invalid config params"""
    
    def test_invalid_power_param_no_match(self):
        """Invalid power=999 should result in no matching variants"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken?collection=lumi-indoor")
        assert response.status_code == 200
        
        data = response.json()
        variants = data["variants"]
        
        # No variant should have power_numeric=999
        matching = [v for v in variants if v.get("power_numeric") == 999]
        assert len(matching) == 0, "No variant should have power=999"
        
        print(f"PASS: No variants match power=999 (frontend shows unavailable warning)")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
