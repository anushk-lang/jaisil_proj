"""
AURA Chat Conversion-Focused Sales Advisor - Iteration 74 Tests
Tests the UPGRADED AURA system with:
1) GPT-5.2 model (user's own OPENAI_API_KEY)
2) Full workbook knowledge (14 collections, 70+ families, all categories)
3) High-intent detection triggers conversion stage regardless of message count
4) User type classification (consultant/contractor/end_user/dealer)
5) 5-stage conversation funnel
6) Auto email/phone capture from chat
7) Inline CTA buttons (WhatsApp, Call, Email, Visit)
"""

import pytest
import requests
import os
import uuid
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAuraChatEndpoint:
    """Test AURA chat endpoint basic functionality"""
    
    def test_aura_chat_endpoint_exists(self):
        """Test that POST /api/aura/chat endpoint exists and responds"""
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Hello", "session_id": f"test-{uuid.uuid4()}"},
            timeout=30
        )
        # Should not be 404
        assert response.status_code != 404, f"Endpoint not found: {response.status_code}"
        print(f"✓ AURA chat endpoint exists, status: {response.status_code}")
    
    def test_aura_chat_returns_structured_response(self):
        """Test that response contains all required fields"""
        session_id = f"test-struct-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need lighting for my office", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        # Verify all required fields
        required_fields = [
            "response", "session_id", "message_count", "user_type",
            "conversation_stage", "show_ctas", "ctas", "lead_captured",
            "detected_email", "detected_phone"
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"
        
        print(f"✓ Response contains all required fields: {list(data.keys())}")
        print(f"  - conversation_stage: {data['conversation_stage']}")
        print(f"  - user_type: {data['user_type']}")
        print(f"  - ctas: {data['ctas']}")


class TestUserTypeClassification:
    """Test user type detection from message content"""
    
    def test_consultant_classification_specification(self):
        """'specification for hotel' should classify as consultant"""
        session_id = f"test-consultant-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need to prepare a specification for a hotel project", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user_type"] == "consultant", f"Expected 'consultant', got '{data['user_type']}'"
        print(f"✓ 'specification for hotel' → user_type: {data['user_type']}")
    
    def test_end_user_classification_my_bedroom(self):
        """'my bedroom' should classify as end_user"""
        session_id = f"test-enduser-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need lights for my bedroom", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user_type"] == "end_user", f"Expected 'end_user', got '{data['user_type']}'"
        print(f"✓ 'my bedroom' → user_type: {data['user_type']}")
    
    def test_contractor_classification_installation_site(self):
        """'installation site' should classify as contractor"""
        session_id = f"test-contractor-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need to install lights at a construction site", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user_type"] == "contractor", f"Expected 'contractor', got '{data['user_type']}'"
        print(f"✓ 'installation site' → user_type: {data['user_type']}")
    
    def test_dealer_classification_wholesale_bulk(self):
        """'wholesale bulk' should classify as dealer"""
        session_id = f"test-dealer-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I am looking for wholesale bulk pricing for my distribution business", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user_type"] == "dealer", f"Expected 'dealer', got '{data['user_type']}'"
        print(f"✓ 'wholesale bulk' → user_type: {data['user_type']}")


class TestHighIntentDetection:
    """Test high-intent keyword detection triggers conversion stage"""
    
    def test_price_keyword_triggers_conversion(self):
        """High-intent keyword 'price' should trigger conversion stage on first message"""
        session_id = f"test-highintent-price-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "What is the price of your downlights?", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_stage"] == "conversion", f"Expected 'conversion', got '{data['conversation_stage']}'"
        assert "whatsapp" in data["ctas"], f"Expected 'whatsapp' in CTAs, got {data['ctas']}"
        assert "call" in data["ctas"], f"Expected 'call' in CTAs, got {data['ctas']}"
        print(f"✓ 'price' keyword → stage: {data['conversation_stage']}, ctas: {data['ctas']}")
    
    def test_urgent_keyword_triggers_conversion(self):
        """High-intent keyword 'urgent' should trigger conversion stage"""
        session_id = f"test-highintent-urgent-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need urgent delivery of flood lights", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_stage"] == "conversion", f"Expected 'conversion', got '{data['conversation_stage']}'"
        print(f"✓ 'urgent' keyword → stage: {data['conversation_stage']}")
    
    def test_quote_keyword_triggers_conversion(self):
        """High-intent keyword 'quote' should trigger conversion stage"""
        session_id = f"test-highintent-quote-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Can you send me a quote for track lighting?", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_stage"] == "conversion", f"Expected 'conversion', got '{data['conversation_stage']}'"
        print(f"✓ 'quote' keyword → stage: {data['conversation_stage']}")
    
    def test_delivery_keyword_triggers_conversion(self):
        """High-intent keyword 'delivery' should trigger conversion stage"""
        session_id = f"test-highintent-delivery-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "What is the delivery time for garden lights?", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_stage"] == "conversion", f"Expected 'conversion', got '{data['conversation_stage']}'"
        print(f"✓ 'delivery' keyword → stage: {data['conversation_stage']}")


class TestConversationStages:
    """Test conversation funnel stage progression"""
    
    def test_non_high_intent_first_message_discovery(self):
        """Non-high-intent first message should return 'discovery' stage with empty CTAs"""
        session_id = f"test-discovery-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Hello, I am looking for some lighting options", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_stage"] == "discovery", f"Expected 'discovery', got '{data['conversation_stage']}'"
        assert data["ctas"] == [], f"Expected empty CTAs for discovery, got {data['ctas']}"
        print(f"✓ Non-high-intent first message → stage: {data['conversation_stage']}, ctas: {data['ctas']}")
    
    def test_conversion_stage_returns_full_ctas(self):
        """Conversion stage should return full CTAs ['whatsapp','call','email','visit']"""
        session_id = f"test-fullctas-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need an urgent quote for my project", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_stage"] == "conversion"
        expected_ctas = ["whatsapp", "call", "email", "visit"]
        for cta in expected_ctas:
            assert cta in data["ctas"], f"Expected '{cta}' in CTAs, got {data['ctas']}"
        print(f"✓ Conversion stage returns full CTAs: {data['ctas']}")


class TestAutoLeadCapture:
    """Test automatic email/phone detection and lead capture"""
    
    def test_email_detection_captures_lead(self):
        """Email in message should auto-capture lead"""
        session_id = f"test-email-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Please send details to test@example.com", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["detected_email"] == "test@example.com", f"Expected 'test@example.com', got '{data['detected_email']}'"
        assert data["lead_captured"] == True, f"Expected lead_captured=True, got {data['lead_captured']}"
        print(f"✓ Email detected: {data['detected_email']}, lead_captured: {data['lead_captured']}")
    
    def test_phone_detection(self):
        """Phone number in message should be detected"""
        session_id = f"test-phone-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "You can reach me at +971501234567", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert data["detected_phone"] is not None, f"Expected phone to be detected, got None"
        print(f"✓ Phone detected: {data['detected_phone']}")


class TestProductKnowledge:
    """Test that AURA has comprehensive product knowledge from system prompt"""
    
    def test_reflexo_family_knowledge(self):
        """Ask about REFLEXO family - should know it's 1,463 products, spot lights, lumi-outdoor"""
        session_id = f"test-reflexo-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Tell me about the REFLEXO family", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        response_lower = data["response"].lower()
        # Should mention something about REFLEXO being spot lights or outdoor
        assert any(word in response_lower for word in ["spot", "outdoor", "facade", "garden", "accent"]), \
            f"Response should mention REFLEXO characteristics: {data['response'][:200]}"
        print(f"✓ REFLEXO knowledge test passed")
        print(f"  Response preview: {data['response'][:150]}...")
    
    def test_lumi_arc_collection_knowledge(self):
        """Ask about LUMI ARC collection - should know it's for facade/wall washing"""
        session_id = f"test-lumiarc-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "What is the LUMI ARC collection for?", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        response_lower = data["response"].lower()
        # Should mention facade, wall washing, linear exterior, or architectural
        assert any(word in response_lower for word in ["facade", "wall", "exterior", "architectural", "building", "linear"]), \
            f"Response should mention LUMI ARC characteristics: {data['response'][:200]}"
        print(f"✓ LUMI ARC knowledge test passed")
        print(f"  Response preview: {data['response'][:150]}...")
    
    def test_retail_application_knowledge(self):
        """Ask about retail application - should suggest LUMI INDOOR, LUMI SYS, track/magnetic"""
        session_id = f"test-retail-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need lighting for a retail store", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        response_lower = data["response"].lower()
        # Should mention track, magnetic, spot, or retail-appropriate products
        assert any(word in response_lower for word in ["track", "magnetic", "spot", "display", "shelf", "retail"]), \
            f"Response should mention retail-appropriate products: {data['response'][:200]}"
        print(f"✓ Retail application knowledge test passed")
        print(f"  Response preview: {data['response'][:150]}...")


class TestAccessoryRules:
    """Test accessory rule compliance"""
    
    def test_accessory_not_configurable(self):
        """Asking about configuring accessories should NOT treat them as configurable"""
        session_id = f"test-accessory-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Can I configure an accessory with my REFLEXO?", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        response_lower = data["response"].lower()
        # Should NOT suggest accessories are configurable
        # Should mention compatibility or ask for main product first
        assert not any(phrase in response_lower for phrase in ["configure the accessory", "add accessory to config"]), \
            f"Response should NOT treat accessories as configurable: {data['response'][:200]}"
        print(f"✓ Accessory rule compliance test passed")
        print(f"  Response preview: {data['response'][:150]}...")


class TestMultiTurnSession:
    """Test multi-turn session maintains context and progresses through funnel"""
    
    def test_session_maintains_context(self):
        """Multi-turn session should maintain context across messages"""
        session_id = f"test-multiturn-{uuid.uuid4()}"
        
        # First message - discovery
        response1 = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I am working on a hotel project", "session_id": session_id},
            timeout=30
        )
        assert response1.status_code == 200
        data1 = response1.json()
        print(f"  Message 1 - stage: {data1['conversation_stage']}, user_type: {data1['user_type']}")
        
        # Wait a bit for GPT response
        time.sleep(2)
        
        # Second message - should remember hotel context
        response2 = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need lights for the lobby area", "session_id": session_id},
            timeout=30
        )
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["message_count"] == 2, f"Expected message_count=2, got {data2['message_count']}"
        print(f"  Message 2 - stage: {data2['conversation_stage']}, msg_count: {data2['message_count']}")
        
        # Wait a bit
        time.sleep(2)
        
        # Third message - should progress to recommendation
        response3 = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "What do you recommend for the reception desk?", "session_id": session_id},
            timeout=30
        )
        assert response3.status_code == 200
        data3 = response3.json()
        assert data3["message_count"] == 3, f"Expected message_count=3, got {data3['message_count']}"
        # Should be in recommendation stage now
        assert data3["conversation_stage"] in ["recommendation", "qualification", "conversion"], \
            f"Expected progression past discovery, got {data3['conversation_stage']}"
        print(f"  Message 3 - stage: {data3['conversation_stage']}, msg_count: {data3['message_count']}")
        print(f"✓ Multi-turn session maintains context and progresses through funnel")


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_message(self):
        """Empty message should be handled gracefully"""
        session_id = f"test-empty-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "", "session_id": session_id},
            timeout=30
        )
        # Should either return 200 with a prompt or 400 for validation
        assert response.status_code in [200, 400, 422], f"Unexpected status: {response.status_code}"
        print(f"✓ Empty message handled with status: {response.status_code}")
    
    def test_new_session_without_id(self):
        """Request without session_id should create new session"""
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "Hello"},
            timeout=30
        )
        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data and data["session_id"], "Should return a new session_id"
        print(f"✓ New session created: {data['session_id'][:20]}...")
    
    def test_special_characters_in_message(self):
        """Special characters should be handled"""
        session_id = f"test-special-{uuid.uuid4()}"
        response = requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "What about <script>alert('test')</script> lights?", "session_id": session_id},
            timeout=30
        )
        assert response.status_code == 200
        print(f"✓ Special characters handled")


class TestLeadCaptureEndpoint:
    """Test the lead capture endpoint"""
    
    def test_capture_lead_with_all_fields(self):
        """Test capturing lead with all fields"""
        session_id = f"test-leadcapture-{uuid.uuid4()}"
        
        # First have a conversation
        requests.post(
            f"{BASE_URL}/api/aura/chat",
            json={"message": "I need lighting for my office", "session_id": session_id},
            timeout=30
        )
        
        # Then capture lead
        response = requests.post(
            f"{BASE_URL}/api/aura/capture-lead",
            json={
                "session_id": session_id,
                "email": "test@company.com",
                "name": "Test User",
                "company": "Test Company",
                "phone": "+971501234567",
                "user_type": "consultant",
                "project_type": "office"
            },
            timeout=30
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data.get("success") == True or "lead_id" in data, f"Expected success, got {data}"
        print(f"✓ Lead captured successfully")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
