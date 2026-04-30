"""
Test suite for Catalogue PDF Data Enrichment
Tests enriched product data for 12 families: AIKEN, DEEP, FUSION, ENDOR, HYTHE, SPARK, VERONA, TILT, LOFT, CORSO, HALCON, DERIN
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://flipbook-gallery-1.preview.emergentagent.com')


class TestEnrichedProductsAPI:
    """Test enriched product data from catalogue PDF scraping"""
    
    def test_aiken_enriched_specs(self):
        """AIKEN product l01121 should have all enriched specs"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01121")
        assert response.status_code == 200, f"Failed to get AIKEN product: {response.text}"
        
        data = response.json()
        assert data.get('family') == 'AIKEN', f"Expected AIKEN family, got {data.get('family')}"
        
        # Verify enriched fields
        assert data.get('power') == '25W', f"Expected power 25W, got {data.get('power')}"
        assert data.get('lumen_output') == '2149LM', f"Expected lumen 2149LM, got {data.get('lumen_output')}"
        assert data.get('ip_rating') == 'IP20', f"Expected IP20, got {data.get('ip_rating')}"
        assert data.get('ugr_rating') == 'UGR<19', f"Expected UGR<19, got {data.get('ugr_rating')}"
        assert data.get('cutout_size') == '174x78mm', f"Expected cutout 174x78mm, got {data.get('cutout_size')}"
        assert data.get('body_dimensions') is not None, "Expected body_dimensions"
        assert data.get('catalogue_enriched') == True, "Expected catalogue_enriched=True"
        
        # Verify CCT options (should have multiple values)
        cct_options = data.get('cct_options', [])
        assert len(cct_options) >= 4, f"Expected at least 4 CCT options, got {len(cct_options)}"
        assert '2700K' in cct_options, "Expected 2700K in CCT options"
        assert '3000K' in cct_options, "Expected 3000K in CCT options"
        assert '4000K' in cct_options, "Expected 4000K in CCT options"
        assert '6000K' in cct_options, "Expected 6000K in CCT options"
        
        # Verify CRI values
        cri_values = data.get('cri_values', [])
        assert len(cri_values) >= 2, f"Expected at least 2 CRI values, got {len(cri_values)}"
        assert 'CRI 80' in cri_values or 'CRI80' in cri_values, "Expected CRI 80 in CRI values"
        assert 'CRI 90' in cri_values or 'CRI90' in cri_values, "Expected CRI 90 in CRI values"
        
        # Verify dimming options
        dimming_options = data.get('dimming_options', [])
        assert len(dimming_options) >= 3, f"Expected at least 3 dimming options, got {len(dimming_options)}"
        assert 'Non-Dimmable' in dimming_options, "Expected Non-Dimmable in dimming options"
        assert 'DALI' in dimming_options, "Expected DALI in dimming options"
        
        # Verify finishes/colors
        colors = data.get('colors', [])
        assert len(colors) >= 2, f"Expected at least 2 colors, got {len(colors)}"
        assert 'Black' in colors, "Expected Black in colors"
        assert 'White' in colors, "Expected White in colors"
    
    def test_fusion_enriched_specs(self):
        """FUSION product lbe2110 should have enriched specs"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lbe2110")
        assert response.status_code == 200, f"Failed to get FUSION product: {response.text}"
        
        data = response.json()
        assert data.get('family') == 'FUSION', f"Expected FUSION family, got {data.get('family')}"
        
        # Verify enriched fields
        assert data.get('power') == '6W', f"Expected power 6W, got {data.get('power')}"
        assert data.get('lumen_output') == '390LM', f"Expected lumen 390LM, got {data.get('lumen_output')}"
        assert data.get('ip_rating') == 'IP20', f"Expected IP20, got {data.get('ip_rating')}"
        assert data.get('ugr_rating') == 'UGR<19', f"Expected UGR<19, got {data.get('ugr_rating')}"
        
        # Verify CCT options
        cct_options = data.get('cct_options', [])
        assert len(cct_options) >= 3, f"Expected at least 3 CCT options, got {len(cct_options)}"
    
    def test_corso_enriched_specs(self):
        """CORSO product l13006 should have enriched specs"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l13006")
        assert response.status_code == 200, f"Failed to get CORSO product: {response.text}"
        
        data = response.json()
        assert data.get('family') == 'CORSO', f"Expected CORSO family, got {data.get('family')}"
        
        # Verify enriched fields
        assert data.get('power') == '36W', f"Expected power 36W, got {data.get('power')}"
        assert data.get('lumen_output') == '3700LM', f"Expected lumen 3700LM, got {data.get('lumen_output')}"
        assert data.get('ip_rating') == 'IP54', f"Expected IP54, got {data.get('ip_rating')}"
    
    def test_halcon_enriched_specs(self):
        """HALCON product lbe2125 should have enriched specs"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/lbe2125")
        assert response.status_code == 200, f"Failed to get HALCON product: {response.text}"
        
        data = response.json()
        assert data.get('family') == 'HALCON', f"Expected HALCON family, got {data.get('family')}"
        
        # Verify enriched fields
        assert data.get('power') == '7W', f"Expected power 7W, got {data.get('power')}"
        assert data.get('lumen_output') == '500LM', f"Expected lumen 500LM, got {data.get('lumen_output')}"
        assert data.get('cutout_size') == 'Ø60mm', f"Expected cutout Ø60mm, got {data.get('cutout_size')}"


class TestNonEnrichedProducts:
    """Test that non-enriched products still render correctly"""
    
    def test_naples_non_enriched_renders(self):
        """NAPLES/CALLEJON product l01165 should render without enriched data"""
        response = requests.get(f"{BASE_URL}/api/product-catalog/l01165")
        assert response.status_code == 200, f"Failed to get NAPLES product: {response.text}"
        
        data = response.json()
        # Should have basic data even without enrichment
        assert data.get('family') is not None, "Expected family to be set"
        assert data.get('ip_rating') == 'IP44', f"Expected IP44, got {data.get('ip_rating')}"
        
        # CCT options should still be present from configurator
        cct_options = data.get('cct_options', [])
        assert len(cct_options) >= 2, f"Expected at least 2 CCT options, got {len(cct_options)}"
        
        # Should NOT have catalogue_enriched flag
        assert data.get('catalogue_enriched') is None or data.get('catalogue_enriched') == False, \
            f"Non-enriched product should not have catalogue_enriched=True"


class TestDERINACleanup:
    """Test that DERIN-A family was NOT affected by enrichment (cleaned up after leak)"""
    
    def test_derin_a_no_leaked_data(self):
        """DERIN-A products should NOT have catalogue_enriched or ugr_rating"""
        response = requests.get(f"{BASE_URL}/api/product-catalog?q=DERIN-A")
        assert response.status_code == 200, f"Failed to search DERIN-A: {response.text}"
        
        data = response.json()
        products = data.get('products', [])
        
        # Filter to only DERIN-A family
        derin_a_products = [p for p in products if p.get('family', '').upper() == 'DERIN-A']
        
        assert len(derin_a_products) > 0, "Expected to find DERIN-A products"
        
        for product in derin_a_products:
            # Should NOT have catalogue_enriched flag
            assert product.get('catalogue_enriched') is None or product.get('catalogue_enriched') == False, \
                f"DERIN-A product {product.get('product_id')} should not have catalogue_enriched=True"
            
            # Should NOT have ugr_rating (leaked from DERIN)
            assert product.get('ugr_rating') is None, \
                f"DERIN-A product {product.get('product_id')} should not have ugr_rating"
    
    def test_derin_has_enriched_data(self):
        """DERIN (not DERIN-A) products SHOULD have enriched data"""
        response = requests.get(f"{BASE_URL}/api/product-catalog?q=DERIN")
        assert response.status_code == 200, f"Failed to search DERIN: {response.text}"
        
        data = response.json()
        products = data.get('products', [])
        
        # Filter to only DERIN family (not DERIN-A)
        derin_products = [p for p in products if p.get('family', '').upper() == 'DERIN']
        
        assert len(derin_products) > 0, "Expected to find DERIN products"
        
        # At least some DERIN products should have enriched data
        enriched_count = sum(1 for p in derin_products if p.get('catalogue_enriched') == True)
        assert enriched_count > 0, "Expected some DERIN products to have catalogue_enriched=True"


class TestOMNIASystemProducts:
    """Test that OMNIA system products still display correctly"""
    
    def test_omnia_system_api(self):
        """OMNIA system API should return correct component counts"""
        response = requests.get(f"{BASE_URL}/api/systems/families/OMNIA")
        assert response.status_code == 200, f"Failed to get OMNIA system: {response.text}"
        
        data = response.json()
        assert data.get('family_name') == 'OMNIA', f"Expected OMNIA family, got {data.get('family_name')}"
        
        components = data.get('components', [])
        assert len(components) >= 4, f"Expected at least 4 component types, got {len(components)}"
        
        # Check fixtures exist
        fixtures = next((c for c in components if c.get('component_type') == 'fixtures'), None)
        assert fixtures is not None, "Expected fixtures component"
        assert len(fixtures.get('options', [])) > 0, "Expected fixtures to have options"
        
        # Check tracks exist
        tracks = next((c for c in components if c.get('component_type') == 'tracks'), None)
        assert tracks is not None, "Expected tracks component"
        assert len(tracks.get('options', [])) > 0, "Expected tracks to have options"


class TestEnrichedFamiliesCount:
    """Test that all 12 enriched families have data"""
    
    ENRICHED_FAMILIES = ['AIKEN', 'DEEP', 'FUSION', 'ENDOR', 'HYTHE', 'SPARK', 'VERONA', 'TILT', 'LOFT', 'CORSO', 'HALCON', 'DERIN']
    
    def test_all_enriched_families_exist(self):
        """All 12 enriched families should have products with catalogue_enriched=True"""
        for family in self.ENRICHED_FAMILIES:
            response = requests.get(f"{BASE_URL}/api/product-catalog?q={family}")
            assert response.status_code == 200, f"Failed to search {family}: {response.text}"
            
            data = response.json()
            products = data.get('products', [])
            
            # Filter to exact family match
            family_products = [p for p in products if p.get('family', '').upper() == family]
            
            # At least one product should have enriched data
            enriched = [p for p in family_products if p.get('catalogue_enriched') == True]
            assert len(enriched) > 0, f"Expected {family} to have at least one enriched product"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
