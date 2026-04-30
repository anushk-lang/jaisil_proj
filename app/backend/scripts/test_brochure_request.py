#!/usr/bin/env python3
"""
Verification script for brochure request API endpoint
Tests the POST /api/brochure-requests endpoint
"""

import requests
import json
import sys
import os
from datetime import datetime

# Get backend URL
BACKEND_URL = os.getenv("REACT_APP_BACKEND_URL", "https://flipbook-gallery-1.preview.emergentagent.com")
API_URL = f"{BACKEND_URL}/api/brochure-requests"

def test_create_brochure_request():
    """Test creating a new brochure request"""
    print("Testing POST /api/brochure-requests...")
    
    # Test data
    test_request = {
        "brochure_id": 1,
        "brochure_title": "Lumibright Pro Indoor Catalogue 2025 | Smart LED Lighting Solutions",
        "brochure_type": "catalogues",
        "name": "Test User",
        "email": "test@example.com",
        "company": "Test Company Ltd",
        "phone": "+971-50-1234567",
        "message": "Please send me more details about this catalogue.",
        "source_url": f"{BACKEND_URL}/catalogues"
    }
    
    try:
        response = requests.post(API_URL, json=test_request, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify all fields
            assert data["brochure_id"] == test_request["brochure_id"], "brochure_id mismatch"
            assert data["name"] == test_request["name"], "name mismatch"
            assert data["email"] == test_request["email"], "email mismatch"
            assert data["company"] == test_request["company"], "company mismatch"
            assert data["status"] == "new", "status should be 'new'"
            assert "id" in data, "id field missing"
            assert "created_at" in data, "created_at field missing"
            
            print("\n✅ TEST PASSED: Brochure request created successfully")
            print(f"   Request ID: {data['id']}")
            print(f"   Created at: {data['created_at']}")
            return True
        else:
            print(f"\n❌ TEST FAILED: Expected status 200, got {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ TEST FAILED: Request error - {str(e)}")
        return False
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: Assertion error - {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST FAILED: Unexpected error - {str(e)}")
        return False


def test_validation():
    """Test validation by sending invalid data"""
    print("\n\nTesting validation with missing required fields...")
    
    invalid_request = {
        "brochure_id": 1,
        # Missing required fields: brochure_title, brochure_type, name, email
    }
    
    try:
        response = requests.post(API_URL, json=invalid_request, timeout=10)
        
        if response.status_code == 422:  # Validation error
            print(f"✅ Validation works correctly (422 status)")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Expected 422 validation error, got {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing validation: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("BROCHURE REQUEST API VERIFICATION")
    print("=" * 60)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"API Endpoint: {API_URL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 60)
    print()
    
    # Run tests
    test1_passed = test_create_brochure_request()
    test2_passed = test_validation()
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Test 1 (Create Request): {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"Test 2 (Validation): {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    print("=" * 60)
    
    # Exit with appropriate code
    sys.exit(0 if (test1_passed and test2_passed) else 1)
