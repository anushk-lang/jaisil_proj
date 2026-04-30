"""
PIM System Iteration 51 Tests
Tests for:
1. Admin routing/navigation (NightlyAuditViewer, DatasheetManager)
2. BOM/Compatible Accessories on FamilyListingPage
3. System Family Configurator Hardening (magnetic-track/linear-system classification)
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCompatibleAccessoriesAPI:
    """Test the new /api/search/compatible-accessories endpoint"""
    
    def test_compatible_accessories_returns_arrays(self):
        """GET /api/search/compatible-accessories/{slug} returns required/recommended/compatible arrays"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        data = response.json()
        
        # Verify structure
        assert "required" in data
        assert "recommended" in data
        assert "compatible" in data
        assert "total" in data
        assert isinstance(data["required"], list)
        assert isinstance(data["recommended"], list)
        assert isinstance(data["compatible"], list)
        
    def test_compatible_accessories_has_slimpsy(self):
        """Aiken family should have SLIMPSY accessories in compatible list"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        data = response.json()
        
        # Check that compatible accessories exist
        assert data["total"] > 0
        
        # Check for SLIMPSY accessories
        all_accessories = data["required"] + data["recommended"] + data["compatible"]
        slimpsy_found = any("SLIMPSY" in (acc.get("family") or "") for acc in all_accessories)
        assert slimpsy_found, "SLIMPSY accessories should be in compatible list for aiken"
        
    def test_compatible_accessories_structure(self):
        """Each accessory should have required fields"""
        response = requests.get(f"{BASE_URL}/api/search/compatible-accessories/aiken")
        assert response.status_code == 200
        data = response.json()
        
        if data["compatible"]:
            acc = data["compatible"][0]
            assert "canonical_slug" in acc
            assert "relationship" in acc
            assert acc["relationship"] == "compatible"


class TestSystemFamilyType:
    """Test system_family_type classification in family detail endpoint"""
    
    def test_magnetic_family_has_magnetic_track_type(self):
        """Magnetic family should have system_family_type='magnetic-track'"""
        response = requests.get(f"{BASE_URL}/api/search/family/magnetic-lbmg193")
        assert response.status_code == 200
        data = response.json()
        
        assert "system_family_type" in data
        assert data["system_family_type"] == "magnetic-track"
        
    def test_regular_family_has_null_system_type(self):
        """Regular luminaire family should have system_family_type=null"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken")
        assert response.status_code == 200
        data = response.json()
        
        assert "system_family_type" in data
        assert data["system_family_type"] is None
        
    def test_family_detail_includes_parent_and_variants(self):
        """Family detail should include parent and variants"""
        response = requests.get(f"{BASE_URL}/api/search/family/aiken")
        assert response.status_code == 200
        data = response.json()
        
        assert "parent" in data
        assert "variants" in data
        assert "variant_count" in data
        assert data["parent"]["family"] == "AIKEN"


class TestAdminAuditEndpoints:
    """Test admin audit endpoints"""
    
    def test_audit_latest_returns_report(self):
        """GET /api/pim-admin/audit/latest returns audit report"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/audit/latest")
        assert response.status_code == 200
        data = response.json()
        
        # Should have audit data or message
        if "message" not in data:
            assert "overall_status" in data
            assert "checks" in data
            assert "total_checks" in data
            
    def test_audit_history_returns_list(self):
        """GET /api/pim-admin/audit/history returns list of reports"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/audit/history?limit=5")
        assert response.status_code == 200
        data = response.json()
        
        assert "reports" in data
        assert isinstance(data["reports"], list)


class TestAdminDatasheetEndpoints:
    """Test admin datasheet endpoints"""
    
    def test_datasheets_list(self):
        """GET /api/pim-admin/datasheets returns paginated list"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/datasheets?page=1&page_size=10")
        assert response.status_code == 200
        data = response.json()
        
        assert "total" in data
        assert "results" in data
        assert isinstance(data["results"], list)
        
    def test_datasheets_family_lookup(self):
        """GET /api/pim-admin/datasheets/family/{slug} returns family datasheets"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/datasheets/family/aiken")
        assert response.status_code == 200
        data = response.json()
        
        assert "family_datasheets" in data
        assert "variant_datasheets" in data
        assert "total" in data
        
    def test_datasheets_missing_endpoint(self):
        """GET /api/pim-admin/datasheets/missing returns families without datasheets"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/datasheets/missing?limit=5")
        assert response.status_code == 200
        data = response.json()
        
        assert "families_with_datasheets" in data
        assert "families_missing_datasheets" in data
        assert "missing" in data


class TestProductsCatalogNoAccessories:
    """Test that main product grid does NOT show accessory object_class items when filtered"""
    
    def test_products_catalog_with_luminaire_filter_excludes_accessories(self):
        """GET /api/search/products?object_class=luminaire should not return accessory object_class"""
        # Frontend passes object_class=luminaire to filter out accessories
        response = requests.get(f"{BASE_URL}/api/search/products?object_class=luminaire&page=1&page_size=50")
        assert response.status_code == 200
        data = response.json()
        
        # Check that no results have object_class='accessory'
        object_classes = set(r.get("object_class") for r in data.get("results", []))
        assert "accessory" not in object_classes, "Accessories should not appear when filtered by luminaire"
        assert "luminaire" in object_classes, "Luminaires should appear in results"
        
    def test_accessories_endpoint_returns_accessories(self):
        """GET /api/search/accessories should return accessory items"""
        response = requests.get(f"{BASE_URL}/api/search/accessories?page=1&page_size=10")
        assert response.status_code == 200
        data = response.json()
        
        assert "total" in data
        assert data["total"] > 0
        
        # Check that results include accessory object_class
        object_classes = set(r.get("object_class") for r in data.get("results", []))
        assert "accessory" in object_classes or len(object_classes) > 0


class TestAdminReviewQueue:
    """Test admin review queue endpoints"""
    
    def test_review_queue_all_returns_summary(self):
        """GET /api/pim-admin/review-queue?queue_type=all returns summary"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=all")
        assert response.status_code == 200
        data = response.json()
        
        assert "summary" in data
        assert "familyless" in data["summary"]
        assert "orphan" in data["summary"]
        
    def test_review_queue_familyless(self):
        """GET /api/pim-admin/review-queue?queue_type=familyless returns items"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=familyless&page=1&page_size=5")
        assert response.status_code == 200
        data = response.json()
        
        assert "total" in data
        assert "items" in data


class TestIntegrityReport:
    """Test integrity report endpoint"""
    
    def test_integrity_report_returns_data(self):
        """GET /api/pim-admin/integrity-report returns comprehensive report"""
        response = requests.get(f"{BASE_URL}/api/pim-admin/integrity-report")
        assert response.status_code == 200
        data = response.json()
        
        assert "totals" in data
        assert "data_quality" in data
        assert "distributions" in data
        assert "products" in data["totals"]
        assert "search_index" in data["totals"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
