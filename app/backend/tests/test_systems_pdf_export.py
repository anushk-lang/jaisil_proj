"""
Test suite for Systems Configurator PDF Export feature
Tests POST /api/systems/export-pdf endpoint
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSystemsPDFExport:
    """Tests for POST /api/systems/export-pdf endpoint"""
    
    def test_pdf_export_basic_linear_layout(self):
        """Test PDF export with basic linear layout configuration"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "linear",
            "dimensions": {"length": 3},
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [
                {"base_code": "LBTMG07", "name": "12W Spotlight", "quantity": 2, "specs": {"power": "12W", "lumen_output": "780lm"}}
            ],
            "tracks": [
                {"base_code": "TRACK-3M", "name": "3M Recessed Track", "quantity": 1}
            ],
            "drivers": [
                {"base_code": "DRV-100W", "name": "100W DALI Driver", "quantity": 1, "specs": {"power": "100W"}}
            ],
            "connectors": [
                {"base_code": "END-CAP", "name": "End Cap", "quantity": 2}
            ],
            "accessories": [
                {"base_code": "FEEDER", "name": "Feeder Cable", "quantity": 1}
            ],
            "metadata": {"total_wattage": 24, "total_length": 3}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        # Status code assertion
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Content-Type assertion
        assert "application/pdf" in response.headers.get("Content-Type", ""), \
            f"Expected application/pdf, got {response.headers.get('Content-Type')}"
        
        # PDF header assertion
        content = response.content
        assert content[:4] == b'%PDF', f"PDF should start with %PDF, got {content[:10]}"
        
        # Content-Disposition header should have filename
        content_disp = response.headers.get("Content-Disposition", "")
        assert "attachment" in content_disp, "Should have attachment disposition"
        assert "LUMIBRIGHT" in content_disp, "Filename should contain LUMIBRIGHT"
        assert "ILUME-DIM" in content_disp, "Filename should contain family name"
        
        print(f"✓ PDF export basic linear: {len(content)} bytes, filename in header")
    
    def test_pdf_export_l_shape_layout(self):
        """Test PDF export with L-shape layout"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "surface",
            "layout": "l-shape",
            "dimensions": {"arm1": 4, "arm2": 3},
            "bodyFinish": "white",
            "dimmingProtocol": "on-off",
            "fixtures": [
                {"base_code": "LBTMG12", "name": "12W Linear", "quantity": 3, "specs": {"power": "12W"}}
            ],
            "tracks": [
                {"base_code": "TRACK-4M", "name": "4M Track", "quantity": 1},
                {"base_code": "TRACK-3M", "name": "3M Track", "quantity": 1}
            ],
            "drivers": [
                {"base_code": "DRV-150W", "name": "150W Driver", "quantity": 1}
            ],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 36, "total_length": 7}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        print(f"✓ PDF export L-shape: {len(response.content)} bytes")
    
    def test_pdf_export_rectangle_layout(self):
        """Test PDF export with rectangle layout"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "suspended",
            "layout": "rectangle",
            "dimensions": {"length": 5, "width": 3},
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [
                {"base_code": "LBTMG30", "name": "24W Linear Module", "quantity": 4, "specs": {"power": "24W", "lumen_output": "2400lm"}}
            ],
            "tracks": [],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 96, "total_length": 16}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        print(f"✓ PDF export rectangle: {len(response.content)} bytes")
    
    def test_pdf_export_u_shape_layout(self):
        """Test PDF export with U-shape layout"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "u-shape",
            "dimensions": {"arm1": 3, "arm2": 4, "arm3": 3},
            "bodyFinish": "white",
            "dimmingProtocol": "dali",
            "fixtures": [
                {"base_code": "LBTMG07", "name": "12W Spot", "quantity": 5, "specs": {"power": "12W"}}
            ],
            "tracks": [
                {"base_code": "TRACK-3M", "name": "3M Track", "quantity": 2},
                {"base_code": "TRACK-4M", "name": "4M Track", "quantity": 1}
            ],
            "drivers": [
                {"base_code": "DRV-100W", "name": "100W Driver", "quantity": 1}
            ],
            "connectors": [
                {"base_code": "L-CONN", "name": "L-Connector", "quantity": 2}
            ],
            "accessories": [],
            "metadata": {"total_wattage": 60, "total_length": 10}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        print(f"✓ PDF export U-shape: {len(response.content)} bytes")
    
    def test_pdf_export_empty_fixtures(self):
        """Test PDF export with empty fixtures array"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "recessed",
            "layout": "linear",
            "dimensions": {"length": 3},
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [],
            "tracks": [{"base_code": "TRACK-3M", "name": "3M Track", "quantity": 1}],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 0, "total_length": 3}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        print(f"✓ PDF export empty fixtures: {len(response.content)} bytes")
    
    def test_pdf_export_empty_accessories(self):
        """Test PDF export with empty accessories and connectors"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "surface",
            "layout": "linear",
            "dimensions": {"length": 2},
            "bodyFinish": "white",
            "dimmingProtocol": "on-off",
            "fixtures": [
                {"base_code": "LBTMG07", "name": "12W Spot", "quantity": 1, "specs": {"power": "12W"}}
            ],
            "tracks": [],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 12, "total_length": 2}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        print(f"✓ PDF export empty accessories: {len(response.content)} bytes")
    
    def test_pdf_export_all_component_types(self):
        """Test PDF export with all component types populated"""
        payload = {
            "family": "ILUME-DIM",
            "mountingType": "suspended",
            "layout": "rectangle",
            "dimensions": {"length": 6, "width": 4},
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [
                {"base_code": "LBTMG07", "name": "12W Spotlight Ø45", "quantity": 4, "specs": {"power": "12W", "lumen_output": "780lm", "cct_options": ["3000K", "4000K"]}},
                {"base_code": "LBTMG30", "name": "24W Linear L600", "quantity": 2, "specs": {"power": "24W", "lumen_output": "2400lm"}}
            ],
            "tracks": [
                {"base_code": "TRACK-6M", "name": "6M Suspended Track", "quantity": 2},
                {"base_code": "TRACK-4M", "name": "4M Suspended Track", "quantity": 2}
            ],
            "drivers": [
                {"base_code": "LBTMGA25", "name": "200W DALI Power Supply", "quantity": 1, "specs": {"power": "200W"}}
            ],
            "connectors": [
                {"base_code": "END-CAP-BLK", "name": "End Cap Black", "quantity": 4},
                {"base_code": "L-CONN-BLK", "name": "L-Connector Black", "quantity": 4}
            ],
            "accessories": [
                {"base_code": "FEEDER-1M", "name": "1M Feeder Cable", "quantity": 2},
                {"base_code": "SUSP-KIT", "name": "Suspension Kit", "quantity": 4}
            ],
            "metadata": {"total_wattage": 96, "total_length": 20}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        # PDF should be larger with more content (at least 3KB)
        assert len(response.content) > 3000, "PDF with all components should be substantial"
        
        print(f"✓ PDF export all components: {len(response.content)} bytes")
    
    def test_pdf_export_special_characters_in_family(self):
        """Test PDF export handles special characters in family name"""
        payload = {
            "family": "ILUME-DIM/TEST",
            "mountingType": "recessed",
            "layout": "linear",
            "dimensions": {"length": 3},
            "bodyFinish": "black",
            "dimmingProtocol": "dali",
            "fixtures": [],
            "tracks": [],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {"total_wattage": 0, "total_length": 3}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        
        # Filename should have special chars replaced
        content_disp = response.headers.get("Content-Disposition", "")
        assert "/" not in content_disp.split("filename=")[1] if "filename=" in content_disp else True
        
        print(f"✓ PDF export special chars: handled correctly")
    
    def test_pdf_export_minimal_payload(self):
        """Test PDF export with minimal required fields"""
        payload = {
            "family": "TEST",
            "fixtures": [],
            "tracks": [],
            "drivers": [],
            "connectors": [],
            "accessories": [],
            "metadata": {}
        }
        
        response = requests.post(f"{BASE_URL}/api/systems/export-pdf", json=payload)
        
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("Content-Type", "")
        assert response.content[:4] == b'%PDF'
        
        print(f"✓ PDF export minimal payload: {len(response.content)} bytes")


class TestSystemsFamiliesAPI:
    """Verify families API still works (regression test)"""
    
    def test_get_families(self):
        """Test GET /api/systems/families returns data"""
        response = requests.get(f"{BASE_URL}/api/systems/families")
        
        assert response.status_code == 200
        data = response.json()
        assert "families" in data
        assert isinstance(data["families"], list)
        
        print(f"✓ Families API: {len(data['families'])} families returned")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
