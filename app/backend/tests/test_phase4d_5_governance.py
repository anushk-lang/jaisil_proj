"""
Test Phase 4D (Datasheets/Downloads), 4E (Manual Review), Phase 5 (Governance)
Tests for:
- POST /api/pim-admin/datasheets - Create datasheet record
- GET /api/pim-admin/datasheets/family/{canonical_slug} - Get family+variant datasheets
- GET /api/pim-admin/review-queue?queue_type=all - Summary counts
- GET /api/pim-admin/review-queue?queue_type=familyless - Paginated items with actions
- POST /api/pim-admin/review-queue/action - Execute exclude/skip actions
- GET /api/pim-admin/publish-check/{canonical_slug} - Pass/fail checklist
- GET /api/pim-admin/integrity-report - Comprehensive data quality report
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

@pytest.fixture(scope="module")
def api_client():
    """Shared requests session"""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


class TestDatasheets:
    """Tests for datasheet CRUD operations"""
    
    def test_create_datasheet(self, api_client):
        """POST /api/pim-admin/datasheets creates a datasheet record"""
        test_id = str(uuid.uuid4())[:8]
        payload = {
            "canonical_slug": "aiken",
            "file_type": "datasheet",
            "file_url": f"https://example.com/test-datasheet-{test_id}.pdf",
            "file_name": f"Test Datasheet {test_id}",
            "description": "Test datasheet for AIKEN family"
        }
        
        response = api_client.post(f"{BASE_URL}/api/pim-admin/datasheets", json=payload)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "datasheet_id" in data, "Response should contain datasheet_id"
        assert data["canonical_slug"] == "aiken"
        assert data["file_type"] == "datasheet"
        assert data["file_name"] == f"Test Datasheet {test_id}"
        assert "created_at" in data
        print(f"✓ Created datasheet: {data['datasheet_id']}")
    
    def test_get_family_datasheets_aiken(self, api_client):
        """GET /api/pim-admin/datasheets/family/aiken returns family+variant datasheets"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/datasheets/family/aiken")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "family_datasheets" in data, "Response should contain family_datasheets"
        assert "variant_datasheets" in data, "Response should contain variant_datasheets"
        assert "total" in data, "Response should contain total count"
        
        # Should have at least 1 datasheet (created in previous test or pre-existing)
        assert data["total"] >= 1, f"Expected at least 1 datasheet, got {data['total']}"
        assert len(data["family_datasheets"]) >= 1, "Should have at least 1 family-level datasheet"
        
        # Verify datasheet structure
        if data["family_datasheets"]:
            ds = data["family_datasheets"][0]
            assert "datasheet_id" in ds
            assert "file_url" in ds
            assert "file_name" in ds
        
        print(f"✓ Family datasheets for aiken: {data['total']} total ({len(data['family_datasheets'])} family, {len(data['variant_datasheets'])} variant)")
    
    def test_get_family_datasheets_nonexistent(self, api_client):
        """GET /api/pim-admin/datasheets/family/nonexistent returns empty results"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/datasheets/family/nonexistent-family-xyz")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["total"] == 0, "Should return 0 datasheets for nonexistent family"
        print("✓ Nonexistent family returns empty datasheets")
    
    def test_list_datasheets_with_filter(self, api_client):
        """GET /api/pim-admin/datasheets?canonical_slug=aiken returns filtered results"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/datasheets?canonical_slug=aiken")
        assert response.status_code == 200
        
        data = response.json()
        assert "total" in data
        assert "results" in data
        assert data["total"] >= 1, "Should have at least 1 datasheet for aiken"
        print(f"✓ Listed {data['total']} datasheets for aiken")


class TestManualReviewQueue:
    """Tests for manual review queue endpoints"""
    
    def test_review_queue_all_summary(self, api_client):
        """GET /api/pim-admin/review-queue?queue_type=all returns summary counts"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=all")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["queue_type"] == "all"
        assert "summary" in data, "Response should contain summary"
        
        summary = data["summary"]
        required_keys = ["familyless", "orphan", "auto_promoted", "no_basecode", "zero_sku", "total"]
        for key in required_keys:
            assert key in summary, f"Summary should contain '{key}'"
            assert isinstance(summary[key], int), f"'{key}' should be an integer"
        
        print(f"✓ Review queue summary: familyless={summary['familyless']}, orphan={summary['orphan']}, auto_promoted={summary['auto_promoted']}, no_basecode={summary['no_basecode']}, zero_sku={summary['zero_sku']}, total={summary['total']}")
    
    def test_review_queue_familyless(self, api_client):
        """GET /api/pim-admin/review-queue?queue_type=familyless returns paginated items"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=familyless&page=1&page_size=10")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["queue_type"] == "familyless"
        assert "total" in data
        assert "page" in data
        assert "items" in data
        assert isinstance(data["items"], list)
        
        # If there are items, verify structure
        if data["items"]:
            item = data["items"][0]
            assert "product_id" in item, "Item should have product_id"
            assert "name" in item, "Item should have name"
        
        print(f"✓ Familyless queue: {data['total']} total items, page {data['page']}, showing {len(data['items'])} items")
    
    def test_review_queue_orphan(self, api_client):
        """GET /api/pim-admin/review-queue?queue_type=orphan returns orphan variants"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=orphan&page=1&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["queue_type"] == "orphan"
        assert "total" in data
        assert "items" in data
        print(f"✓ Orphan queue: {data['total']} total items")
    
    def test_review_queue_auto_promoted(self, api_client):
        """GET /api/pim-admin/review-queue?queue_type=auto_promoted returns auto-promoted parents"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=auto_promoted&page=1&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["queue_type"] == "auto_promoted"
        assert "total" in data
        assert "items" in data
        print(f"✓ Auto-promoted queue: {data['total']} total items")
    
    def test_review_queue_no_basecode(self, api_client):
        """GET /api/pim-admin/review-queue?queue_type=no_basecode returns items without base code"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=no_basecode&page=1&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["queue_type"] == "no_basecode"
        assert "total" in data
        assert "items" in data
        print(f"✓ No-basecode queue: {data['total']} total items")
    
    def test_review_queue_zero_sku(self, api_client):
        """GET /api/pim-admin/review-queue?queue_type=zero_sku returns zero-variant parents"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=zero_sku&page=1&page_size=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["queue_type"] == "zero_sku"
        assert "total" in data
        assert "items" in data
        print(f"✓ Zero-SKU queue: {data['total']} total items")


class TestReviewActions:
    """Tests for review queue action execution"""
    
    def test_review_action_skip(self, api_client):
        """POST /api/pim-admin/review-queue/action executes skip action"""
        # First get a product from familyless queue
        queue_response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=familyless&page=1&page_size=1")
        if queue_response.status_code != 200:
            pytest.skip("Could not fetch familyless queue")
        
        queue_data = queue_response.json()
        if not queue_data.get("items"):
            pytest.skip("No familyless items to test action on")
        
        product_id = queue_data["items"][0]["product_id"]
        
        # Execute skip action
        action_payload = {
            "action": "skip",
            "product_id": product_id,
            "notes": "Test skip action"
        }
        
        response = api_client.post(f"{BASE_URL}/api/pim-admin/review-queue/action", json=action_payload)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["success"] == True
        assert data["action"] == "skip"
        assert data["product_id"] == product_id
        assert "log" in data
        print(f"✓ Skip action executed on product {product_id}")
    
    def test_review_action_invalid_product(self, api_client):
        """POST /api/pim-admin/review-queue/action returns 404 for invalid product"""
        action_payload = {
            "action": "skip",
            "product_id": "nonexistent-product-id-xyz",
            "notes": "Test invalid product"
        }
        
        response = api_client.post(f"{BASE_URL}/api/pim-admin/review-queue/action", json=action_payload)
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print("✓ Invalid product returns 404")
    
    def test_review_action_invalid_action(self, api_client):
        """POST /api/pim-admin/review-queue/action returns 400 for invalid action type"""
        # Get a valid product first
        queue_response = api_client.get(f"{BASE_URL}/api/pim-admin/review-queue?queue_type=familyless&page=1&page_size=1")
        if queue_response.status_code != 200 or not queue_response.json().get("items"):
            pytest.skip("No familyless items to test")
        
        product_id = queue_response.json()["items"][0]["product_id"]
        
        action_payload = {
            "action": "invalid_action_type",
            "product_id": product_id
        }
        
        response = api_client.post(f"{BASE_URL}/api/pim-admin/review-queue/action", json=action_payload)
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        print("✓ Invalid action type returns 400")


class TestPublishGate:
    """Tests for publish readiness check"""
    
    def test_publish_check_aiken(self, api_client):
        """GET /api/pim-admin/publish-check/aiken returns pass/fail checklist"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/publish-check/aiken")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["canonical_slug"] == "aiken"
        assert "family" in data
        assert "score" in data
        assert "ready" in data
        assert "checks" in data
        
        # Verify checks structure
        checks = data["checks"]
        required_checks = [
            "has_family_name", "has_base_code", "has_primary_image",
            "has_collection", "has_category", "has_object_class",
            "has_variants", "has_power_data", "has_datasheets", "canonical_slug_unique"
        ]
        for check in required_checks:
            assert check in checks, f"Checks should contain '{check}'"
            assert "pass" in checks[check], f"Check '{check}' should have 'pass' field"
            assert "value" in checks[check], f"Check '{check}' should have 'value' field"
        
        print(f"✓ Publish check for aiken: score={data['score']}, ready={data['ready']}")
        print(f"  Checks: {', '.join([k for k, v in checks.items() if v['pass']])}")
    
    def test_publish_check_nonexistent(self, api_client):
        """GET /api/pim-admin/publish-check/nonexistent returns 404"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/publish-check/nonexistent-family-xyz")
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print("✓ Nonexistent family returns 404 for publish check")


class TestIntegrityReport:
    """Tests for data integrity report"""
    
    def test_integrity_report(self, api_client):
        """GET /api/pim-admin/integrity-report returns comprehensive data quality report"""
        response = api_client.get(f"{BASE_URL}/api/pim-admin/integrity-report")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        
        # Verify top-level structure
        assert "generated_at" in data
        assert "totals" in data
        assert "data_quality" in data
        assert "distributions" in data
        
        # Verify totals
        totals = data["totals"]
        required_totals = ["products", "search_index", "custom_excluded", "datasheets", "review_actions"]
        for key in required_totals:
            assert key in totals, f"Totals should contain '{key}'"
            assert isinstance(totals[key], int), f"'{key}' should be an integer"
        
        # Verify data quality metrics
        quality = data["data_quality"]
        required_quality = ["no_family", "no_parent_link", "no_basecode", "no_image", "no_category", "zero_variants", "duplicate_canonical_slugs"]
        for key in required_quality:
            assert key in quality, f"Data quality should contain '{key}'"
            assert isinstance(quality[key], int), f"'{key}' should be an integer"
        
        # Verify distributions
        distributions = data["distributions"]
        assert "object_classes" in distributions
        assert "collections" in distributions
        
        print(f"✓ Integrity report generated at {data['generated_at']}")
        print(f"  Totals: products={totals['products']}, search_index={totals['search_index']}, datasheets={totals['datasheets']}")
        print(f"  Quality issues: no_family={quality['no_family']}, no_parent={quality['no_parent_link']}, no_basecode={quality['no_basecode']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
