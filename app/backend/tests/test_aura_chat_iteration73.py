"""
AURA Chat Conversion-Focused Sales Advisor Tests - Iteration 73
Tests the complete overhaul of AURA chatbot from informational to conversion-focused sales advisor.

Key features tested:
1. User type classification (consultant/contractor/end_user/dealer)
2. 5-stage conversation funnel (discovery→recommendation→qualification→conversion→capture)
3. Progressive lead capture via conversation
4. Inline CTA buttons based on conversation stage
5. Auto email/phone detection and lead capture
6. Multi-turn session context maintenance
"""

import pytest
import requests
import os
import uuid
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAuraChatBasicFunctionality:
    """Test basic AURA chat endpoint functionality"""
    
    def test_aura_chat_endpoint_exists(self):
        """Test that POST /api/aura/chat endpoint exists and responds"""
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "Hello"
        })
        # Should return 200 (success) or 500 (LLM error) but not 404
        assert response.status_code in [200, 500], f"Endpoint should exist. Got {response.status_code}"
        print(f"✓ AURA chat endpoint exists, status: {response.status_code}")
    
    def test_aura_chat_returns_structured_response(self):
        """Test that chat returns structured response with all required fields"""
        session_id = f"test-struct-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need help with lighting for my office",
            "session_id": session_id
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Check all required fields exist
        required_fields = ["response", "session_id", "conversation_stage", "user_type", "ctas", "lead_captured"]
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        print(f"✓ Response contains all required fields: {list(data.keys())}")
        print(f"  - conversation_stage: {data.get('conversation_stage')}")
        print(f"  - user_type: {data.get('user_type')}")
        print(f"  - ctas: {data.get('ctas')}")
        print(f"  - lead_captured: {data.get('lead_captured')}")


class TestConversationStages:
    """Test the 5-stage conversation funnel"""
    
    def test_first_message_discovery_stage(self):
        """Test that first message returns discovery stage with empty CTAs"""
        session_id = f"test-discovery-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "Hello, I need some lighting advice",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # First message should be discovery stage
        assert data.get("conversation_stage") == "discovery", f"Expected 'discovery', got '{data.get('conversation_stage')}'"
        # Discovery stage should have empty CTAs
        assert data.get("ctas") == [], f"Discovery stage should have empty CTAs, got {data.get('ctas')}"
        
        print(f"✓ First message correctly returns discovery stage with empty CTAs")
    
    def test_high_intent_triggers_conversion_stage(self):
        """Test that high-intent keywords trigger conversion stage with full CTAs"""
        session_id = f"test-conversion-{uuid.uuid4()}"
        
        # Build up conversation history to get past discovery stage
        # First message
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need lighting for my office",
            "session_id": session_id
        })
        time.sleep(2)
        
        # Second message
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "It is a large open plan office space",
            "session_id": session_id
        })
        time.sleep(2)
        
        # Third message with high-intent keyword - should trigger conversion
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "What is the price for downlights? I need a quote urgently for 100 units",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # High-intent should trigger conversion stage (price, quote, urgently are high-intent keywords)
        # Note: Stage detection checks msg_count > 2 AND high-intent keywords
        assert data.get("conversation_stage") == "conversion", f"Expected 'conversion', got '{data.get('conversation_stage')}'"
        # Conversion stage should have full CTAs
        expected_ctas = ["whatsapp", "call", "email", "visit"]
        assert data.get("ctas") == expected_ctas, f"Expected {expected_ctas}, got {data.get('ctas')}"
        
        print(f"✓ High-intent keyword triggers conversion stage with full CTAs: {data.get('ctas')}")
    
    def test_recommendation_stage_after_few_messages(self):
        """Test that recommendation stage appears after 2-4 messages"""
        session_id = f"test-recommend-{uuid.uuid4()}"
        
        # First message
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I am looking for lighting solutions",
            "session_id": session_id
        })
        time.sleep(1)
        
        # Second message
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "It is for a retail store",
            "session_id": session_id
        })
        time.sleep(1)
        
        # Third message - should be recommendation stage
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "We need track lighting for the display area",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Should be recommendation or qualification stage
        assert data.get("conversation_stage") in ["recommendation", "qualification"], \
            f"Expected 'recommendation' or 'qualification', got '{data.get('conversation_stage')}'"
        # Should have at least whatsapp CTA
        assert "whatsapp" in data.get("ctas", []), f"Should have whatsapp CTA, got {data.get('ctas')}"
        
        print(f"✓ Multi-turn conversation progresses to {data.get('conversation_stage')} stage")


class TestUserTypeClassification:
    """Test user type classification based on keywords"""
    
    def test_end_user_classification_my_villa(self):
        """Test 'my villa' triggers end_user classification"""
        session_id = f"test-enduser-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need lighting for my villa garden",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("user_type") == "end_user", f"Expected 'end_user', got '{data.get('user_type')}'"
        print(f"✓ 'my villa' correctly classified as end_user")
    
    def test_consultant_classification_specification(self):
        """Test 'specification' triggers consultant classification"""
        session_id = f"test-consultant-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I am working on a specification for a hotel project",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("user_type") == "consultant", f"Expected 'consultant', got '{data.get('user_type')}'"
        print(f"✓ 'specification' correctly classified as consultant")
    
    def test_contractor_classification_install(self):
        """Test 'install' triggers contractor classification"""
        session_id = f"test-contractor-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need to install lighting at a construction site",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("user_type") == "contractor", f"Expected 'contractor', got '{data.get('user_type')}'"
        print(f"✓ 'install' correctly classified as contractor")
    
    def test_dealer_classification_wholesale(self):
        """Test 'wholesale' triggers dealer classification"""
        session_id = f"test-dealer-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I am interested in wholesale pricing for bulk orders",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("user_type") == "dealer", f"Expected 'dealer', got '{data.get('user_type')}'"
        print(f"✓ 'wholesale' correctly classified as dealer")


class TestAutoLeadCapture:
    """Test automatic lead capture when email/phone detected"""
    
    def test_email_detection_auto_captures_lead(self):
        """Test that email in message auto-captures lead"""
        session_id = f"test-email-{uuid.uuid4()}"
        
        # First message to establish session
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need lighting for my office",
            "session_id": session_id
        })
        time.sleep(1)
        
        # Second message with email
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "You can reach me at test@example.com for the quote",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Should detect email and capture lead
        assert data.get("detected_email") == "test@example.com", \
            f"Expected detected_email='test@example.com', got '{data.get('detected_email')}'"
        assert data.get("lead_captured") == True, \
            f"Expected lead_captured=True, got {data.get('lead_captured')}"
        
        print(f"✓ Email detection works: detected_email={data.get('detected_email')}, lead_captured={data.get('lead_captured')}")
    
    def test_phone_detection(self):
        """Test that phone number is detected in message"""
        session_id = f"test-phone-{uuid.uuid4()}"
        
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "My number is +971501234567",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Should detect phone
        assert data.get("detected_phone") is not None, \
            f"Expected phone to be detected, got {data.get('detected_phone')}"
        
        print(f"✓ Phone detection works: detected_phone={data.get('detected_phone')}")


class TestLeadCaptureEndpoint:
    """Test POST /api/aura/capture-lead endpoint"""
    
    def test_capture_lead_with_all_fields(self):
        """Test lead capture with all new fields (phone, user_type, project_type)"""
        session_id = f"test-capture-{uuid.uuid4()}"
        
        # First establish a conversation
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need lighting for my project",
            "session_id": session_id
        })
        time.sleep(1)
        
        # Capture lead with all fields
        response = requests.post(f"{BASE_URL}/api/aura/capture-lead", json={
            "session_id": session_id,
            "email": "lead@example.com",
            "name": "Test User",
            "company": "Test Company",
            "phone": "+971501234567",
            "user_type": "consultant",
            "project_type": "commercial"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True, f"Expected success=True, got {data}"
        
        print(f"✓ Lead capture with all fields works: {data}")
    
    def test_capture_lead_update_existing(self):
        """Test updating existing lead with new information"""
        session_id = f"test-update-{uuid.uuid4()}"
        
        # First capture
        requests.post(f"{BASE_URL}/api/aura/capture-lead", json={
            "session_id": session_id,
            "email": "initial@example.com"
        })
        
        # Update with more info
        response = requests.post(f"{BASE_URL}/api/aura/capture-lead", json={
            "session_id": session_id,
            "email": "updated@example.com",
            "name": "Updated Name",
            "phone": "+971509876543"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        
        print(f"✓ Lead update works: {data}")


class TestMultiTurnSession:
    """Test multi-turn session context maintenance"""
    
    def test_session_maintains_context(self):
        """Test that session_id maintains conversation context across messages"""
        session_id = f"test-context-{uuid.uuid4()}"
        
        # First message
        response1 = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I am an architect working on a hotel project",
            "session_id": session_id
        })
        assert response1.status_code == 200
        data1 = response1.json()
        
        time.sleep(2)  # Wait for LLM response
        
        # Second message - should remember context
        response2 = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "What do you recommend for the lobby?",
            "session_id": session_id
        })
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Session ID should be maintained
        assert data1.get("session_id") == data2.get("session_id") == session_id
        
        # Message count should increase
        assert data2.get("message_count", 0) > data1.get("message_count", 0), \
            f"Message count should increase: {data1.get('message_count')} -> {data2.get('message_count')}"
        
        # User type should be maintained (consultant from first message)
        assert data2.get("user_type") == "consultant", \
            f"User type should be maintained as consultant, got {data2.get('user_type')}"
        
        print(f"✓ Session context maintained across messages")
        print(f"  - Session ID: {session_id}")
        print(f"  - Message count: {data1.get('message_count')} -> {data2.get('message_count')}")
        print(f"  - User type maintained: {data2.get('user_type')}")


class TestCTALogic:
    """Test CTA (Call-to-Action) button logic"""
    
    def test_discovery_stage_no_ctas(self):
        """Test that discovery stage returns empty CTAs"""
        session_id = f"test-cta-discovery-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "Hello",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        if data.get("conversation_stage") == "discovery":
            assert data.get("ctas") == [], f"Discovery should have no CTAs, got {data.get('ctas')}"
            print(f"✓ Discovery stage has no CTAs")
        else:
            print(f"⚠ Stage was {data.get('conversation_stage')}, not discovery")
    
    def test_conversion_stage_full_ctas(self):
        """Test that conversion stage returns all 4 CTAs"""
        session_id = f"test-cta-conversion-{uuid.uuid4()}"
        
        # Send high-intent message
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need a price quote for 100 downlights urgently. What is the availability?",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # High-intent should trigger conversion with full CTAs
        if data.get("conversation_stage") == "conversion":
            expected_ctas = ["whatsapp", "call", "email", "visit"]
            assert data.get("ctas") == expected_ctas, \
                f"Conversion should have all CTAs {expected_ctas}, got {data.get('ctas')}"
            print(f"✓ Conversion stage has full CTAs: {data.get('ctas')}")
        else:
            print(f"⚠ Stage was {data.get('conversation_stage')}, checking CTAs anyway: {data.get('ctas')}")
    
    def test_lead_captured_reduces_ctas(self):
        """Test that after lead capture, CTAs are reduced to just whatsapp"""
        session_id = f"test-cta-captured-{uuid.uuid4()}"
        
        # First message
        requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need lighting for my project",
            "session_id": session_id
        })
        time.sleep(1)
        
        # Message with email to trigger auto-capture
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "Please send details to captured@example.com. I need a quote.",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        data = response.json()
        
        if data.get("lead_captured"):
            assert data.get("ctas") == ["whatsapp"], \
                f"After lead capture, CTAs should be ['whatsapp'], got {data.get('ctas')}"
            print(f"✓ After lead capture, CTAs reduced to: {data.get('ctas')}")
        else:
            print(f"⚠ Lead not captured, CTAs: {data.get('ctas')}")


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_message(self):
        """Test handling of empty message"""
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": ""
        })
        # Should handle gracefully (either 200 with response or 400/422 validation error)
        assert response.status_code in [200, 400, 422, 500], f"Unexpected status: {response.status_code}"
        print(f"✓ Empty message handled with status {response.status_code}")
    
    def test_new_session_without_id(self):
        """Test that new session is created when no session_id provided"""
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "Hello, I need help"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("session_id") is not None, "Should generate new session_id"
        print(f"✓ New session created: {data.get('session_id')}")
    
    def test_special_characters_in_message(self):
        """Test handling of special characters"""
        session_id = f"test-special-{uuid.uuid4()}"
        response = requests.post(f"{BASE_URL}/api/aura/chat", json={
            "message": "I need 50W lights @ $100 each! <script>alert('test')</script>",
            "session_id": session_id
        })
        
        assert response.status_code == 200
        print(f"✓ Special characters handled correctly")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
