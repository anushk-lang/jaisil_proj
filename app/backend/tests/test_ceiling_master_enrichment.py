"""
Test suite for ceiling recessed light master file enrichment (iteration 135)
Tests:
- L01000 (Regolare) has enriched structured_specs
- L01043 (Miseno) new product exists with full specs
- L01100 (Palermo) new product exists with full specs
- Search API returns new products
- Family counts are correct
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestEnrichedProductL01000:
    """Test L01000 (Regolare) has enriched structured_specs"""
    
    def test_l01000_exists_in_search(self):
        """Search for L01000 should return results (via family search)"""
        response = requests.get(f"{BASE_URL}/api/search/family/regolare")
        assert response.status_code == 200
        data = response.json()
        assert "parent" in data
        assert data["parent"]["family"] == "REGOLARE"
        
        # L01000 should be in variants
        variants = data.get("variants", [])
        l01000_found = any(v.get("base_code") == "L01000" for v in variants)
        assert l01000_found, "L01000 should be in Regolare family variants"
    
    def test_l01000_structured_specs_via_mongodb(self):
        """Verify L01000 has enriched structured_specs in database"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        prod = db.products.find_one({"base_code": "L01000"})
        assert prod is not None, "L01000 should exist in products collection"
        
        # Check structured_specs
        specs = prod.get("structured_specs", {})
        assert specs, "L01000 should have structured_specs"
        
        # Check LED section
        led = specs.get("LED", {})
        assert led.get("LED Chip") == "BRIDGELUX", "LED Chip should be BRIDGELUX"
        
        # Check Physical section
        physical = specs.get("Physical", {})
        assert physical.get("Housing Material") == "ALUMINUM", "Housing Material should be ALUMINUM"
        assert physical.get("Cover Material") == "PC", "Cover Material should be PC"
        assert "Cut-out Size" in physical, "Cut-out Size should be present"
        
        # Check Optical section
        optical = specs.get("Optical", {})
        assert optical.get("Optics") == "LENS", "Optics should be LENS"
        assert "Beam Angle" in optical, "Beam Angle should be present"
        assert "Lumen Output" in optical, "Lumen Output should be present"


class TestNewProductL01043:
    """Test L01043 (Miseno) new product exists with full specs"""
    
    def test_l01043_exists_in_search(self):
        """Search for L01043 should return the new Miseno product"""
        response = requests.get(f"{BASE_URL}/api/search/products?q=L01043")
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1, "L01043 should be found in search"
        
        # Find L01043 in results
        l01043 = None
        for r in data["results"]:
            if r.get("base_code") == "L01043":
                l01043 = r
                break
        
        assert l01043 is not None, "L01043 should be in search results"
        assert l01043["family"] == "MISENO", "L01043 should be in MISENO family"
    
    def test_l01043_has_full_specs(self):
        """Verify L01043 has full structured_specs"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        prod = db.products.find_one({"base_code": "L01043"})
        assert prod is not None, "L01043 should exist in products collection"
        
        specs = prod.get("structured_specs", {})
        assert specs, "L01043 should have structured_specs"
        
        # Check LED section
        led = specs.get("LED", {})
        assert led.get("LED Chip") == "BRIDGELUX", "LED Chip should be BRIDGELUX"
        
        # Check Physical section
        physical = specs.get("Physical", {})
        assert "Housing Material" in physical, "Housing Material should be present"
        assert "Cover Material" in physical, "Cover Material should be present"
        assert "Cut-out Size" in physical, "Cut-out Size should be present"
        
        # Check Optical section
        optical = specs.get("Optical", {})
        assert "Beam Angle" in optical, "Beam Angle should be present"
        assert "Lumen Output" in optical, "Lumen Output should be present"
    
    def test_l01044_exists(self):
        """Verify L01044 (Miseno) also exists"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        prod = db.products.find_one({"base_code": "L01044"})
        assert prod is not None, "L01044 should exist in products collection"
        assert prod["family"] == "MISENO", "L01044 should be in MISENO family"


class TestNewProductL01100:
    """Test L01100 (Palermo) new product exists with full specs"""
    
    def test_palermo_search_returns_l01100(self):
        """Search for PALERMO should return L01100"""
        response = requests.get(f"{BASE_URL}/api/search/products?q=PALERMO")
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1, "PALERMO search should return results"
        
        # Find L01100 in results
        l01100 = None
        for r in data["results"]:
            if r.get("base_code") == "L01100":
                l01100 = r
                break
        
        assert l01100 is not None, "L01100 should be in PALERMO search results"
        assert l01100["family"] == "PALERMO", "L01100 should be in PALERMO family"
    
    def test_l01100_has_full_specs(self):
        """Verify L01100 has full structured_specs"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        prod = db.products.find_one({"base_code": "L01100"})
        assert prod is not None, "L01100 should exist in products collection"
        
        specs = prod.get("structured_specs", {})
        assert specs, "L01100 should have structured_specs"
        
        # Check LED section
        led = specs.get("LED", {})
        assert "LED Chip" in led, "LED Chip should be present"
        
        # Check Physical section
        physical = specs.get("Physical", {})
        assert "Housing Material" in physical, "Housing Material should be present"
        assert "Cover Material" in physical, "Cover Material should be present"
    
    def test_l01102_and_l01105_exist(self):
        """Verify L01102 and L01105 (Palermo) also exist"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        l01102 = db.products.find_one({"base_code": "L01102"})
        assert l01102 is not None, "L01102 should exist"
        assert l01102["family"] == "PALERMO", "L01102 should be in PALERMO family"
        
        l01105 = db.products.find_one({"base_code": "L01105"})
        assert l01105 is not None, "L01105 should exist"
        assert l01105["family"] == "PALERMO", "L01105 should be in PALERMO family"


class TestFamilyCounts:
    """Test family counts are correct"""
    
    def test_regolare_family_count(self):
        """Regolare family should have 64 products"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        count = db.products.count_documents({"family": "REGOLARE"})
        assert count == 64, f"Regolare family should have 64 products, got {count}"
    
    def test_miseno_family_includes_new_products(self):
        """Miseno family should include L01043 and L01044"""
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017")
        db = client["lumibright_cms"]
        
        count = db.products.count_documents({"family": "MISENO"})
        assert count >= 40, f"Miseno family should have at least 40 products, got {count}"
        
        # Verify L01043 and L01044 are in the count
        l01043 = db.products.find_one({"base_code": "L01043", "family": "MISENO"})
        l01044 = db.products.find_one({"base_code": "L01044", "family": "MISENO"})
        assert l01043 is not None, "L01043 should be in MISENO family"
        assert l01044 is not None, "L01044 should be in MISENO family"


class TestSearchFamilyAPI:
    """Test search family API endpoints"""
    
    def test_regolare_family_api(self):
        """GET /api/search/family/regolare returns valid data"""
        response = requests.get(f"{BASE_URL}/api/search/family/regolare")
        assert response.status_code == 200
        data = response.json()
        
        assert "parent" in data
        assert "variants" in data
        assert data["parent"]["family"] == "REGOLARE"
    
    def test_miseno_family_api(self):
        """GET /api/search/family/miseno returns valid data"""
        response = requests.get(f"{BASE_URL}/api/search/family/miseno")
        assert response.status_code == 200
        data = response.json()
        
        assert "parent" in data
        assert "variants" in data
        assert data["parent"]["family"] == "MISENO"
    
    def test_palermo_family_api(self):
        """GET /api/search/family/palermo returns valid data"""
        response = requests.get(f"{BASE_URL}/api/search/family/palermo")
        assert response.status_code == 200
        data = response.json()
        
        assert "parent" in data
        assert "variants" in data
        assert data["parent"]["family"] == "PALERMO"


class TestSearchProductsAPI:
    """Test search products API"""
    
    def test_search_l01043(self):
        """GET /api/search/products?q=L01043 returns the new Miseno product"""
        response = requests.get(f"{BASE_URL}/api/search/products?q=L01043")
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1
        base_codes = [r.get("base_code") for r in data["results"]]
        assert "L01043" in base_codes
    
    def test_search_palermo(self):
        """GET /api/search/products?q=PALERMO returns results including L01100"""
        response = requests.get(f"{BASE_URL}/api/search/products?q=PALERMO")
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] >= 1
        base_codes = [r.get("base_code") for r in data["results"]]
        assert "L01100" in base_codes, "L01100 should be in PALERMO search results"
