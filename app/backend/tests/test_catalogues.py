"""
Test suite for Catalogues/Brochures feature
Tests the PDF proxy endpoint and brochure request submission
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCataloguesPDFProxy:
    """Test PDF proxy endpoint that streams PDFs from lumibright.co.uk"""
    
    def test_pdf_proxy_modular_returns_200(self):
        """Test that MODULAR.pdf proxy returns 200 with PDF content"""
        response = requests.get(f"{BASE_URL}/api/catalogues/pdf/MODULAR.pdf", timeout=60)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert response.headers.get('content-type') == 'application/pdf', f"Expected application/pdf, got {response.headers.get('content-type')}"
        print(f"✓ MODULAR.pdf proxy returned {response.status_code} with content-type: {response.headers.get('content-type')}")
    
    def test_pdf_proxy_acoustics_returns_200(self):
        """Test that LB_acoustics_1_low_.pdf proxy returns 200"""
        response = requests.get(f"{BASE_URL}/api/catalogues/pdf/LB_acoustics_1_low_.pdf", timeout=60)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert response.headers.get('content-type') == 'application/pdf'
        print(f"✓ LB_acoustics_1_low_.pdf proxy returned {response.status_code}")
    
    def test_pdf_proxy_invalid_file_returns_404(self):
        """Test that non-existent PDF returns 404"""
        response = requests.get(f"{BASE_URL}/api/catalogues/pdf/non_existent.pdf", timeout=30)
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        print(f"✓ Non-existent PDF returned 404 as expected")
    
    def test_pdf_proxy_content_disposition_inline(self):
        """Test that PDF is served inline (not as download)"""
        response = requests.get(f"{BASE_URL}/api/catalogues/pdf/MODULAR.pdf", timeout=60)
        content_disposition = response.headers.get('content-disposition', '')
        assert 'inline' in content_disposition, f"Expected inline disposition, got: {content_disposition}"
        print(f"✓ PDF content-disposition is inline: {content_disposition}")


class TestBrochureRequests:
    """Test brochure request submission endpoint"""
    
    def test_brochure_request_submission_success(self):
        """Test that brochure request can be submitted successfully"""
        payload = {
            "brochure_id": 1,
            "brochure_title": "Test Brochure",
            "brochure_type": "catalogues",
            "name": "Test User",
            "email": "test@example.com",
            "company": "Test Company",
            "phone": "+971-50-1234567",
            "message": "Test message",
            "source_url": "https://flipbook-gallery-1.preview.emergentagent.com/catalogues"
        }
        response = requests.post(
            f"{BASE_URL}/api/brochure-requests",
            json=payload,
            timeout=30
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert "id" in data, "Response should contain 'id'"
        print(f"✓ Brochure request submitted successfully, ID: {data.get('id')}")
    
    def test_brochure_request_missing_required_fields(self):
        """Test that missing required fields returns error"""
        payload = {
            "brochure_id": 1,
            # Missing name and email
        }
        response = requests.post(
            f"{BASE_URL}/api/brochure-requests",
            json=payload,
            timeout=30
        )
        # Should return 422 for validation error
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"
        print(f"✓ Missing fields correctly returns 422 validation error")


class TestThumbnailsStatic:
    """Test that thumbnail images are accessible"""
    
    def test_thumbnail_lbp_accessible(self):
        """Test that lbp.jpg thumbnail is accessible"""
        response = requests.get(f"{BASE_URL}/catalogues/thumbnails/lbp.jpg", timeout=30)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert 'image' in response.headers.get('content-type', ''), f"Expected image content-type"
        print(f"✓ lbp.jpg thumbnail accessible")
    
    def test_thumbnail_acoustic_accessible(self):
        """Test that acoustic-p.jpg thumbnail is accessible"""
        response = requests.get(f"{BASE_URL}/catalogues/thumbnails/acoustic-p.jpg", timeout=30)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"✓ acoustic-p.jpg thumbnail accessible")
    
    def test_thumbnail_modular_accessible(self):
        """Test that modular-web.jpg thumbnail is accessible"""
        response = requests.get(f"{BASE_URL}/catalogues/thumbnails/modular-web.jpg", timeout=30)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print(f"✓ modular-web.jpg thumbnail accessible")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
