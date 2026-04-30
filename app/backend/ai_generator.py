import os
import json
import logging
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage

logger = logging.getLogger(__name__)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")


def get_product_info_string(product: dict) -> str:
    specs_str = "\n".join([f"- {k}: {v}" for k, v in product.get("specs", {}).items()])
    return f"""
Product Name: {product.get('name', 'Unknown')}
Brand: Lumibright
Category: {product.get('category', 'N/A')}
Sub-category: {product.get('subcategory', 'N/A')}
SKU: {product.get('sku', 'N/A')}
Description: {product.get('description', 'LED lighting product by Lumibright')}
Technical Specifications:
{specs_str if specs_str else 'No specifications available'}
"""


async def generate_description(product: dict, custom_prompt: str = None) -> str:
    product_info = get_product_info_string(product)
    chat = LlmChat(
        api_key=OPENAI_API_KEY,
        session_id=f"desc-{datetime.now().timestamp()}",
        system_message="""You are a professional copywriter for Lumibright, a premium LED lighting manufacturer.
Write compelling, technical yet accessible product descriptions.
Always maintain a professional, premium brand tone.
Focus on benefits, applications, and key differentiators."""
    ).with_model("openai", "gpt-4o")
    
    prompt = custom_prompt or f"""Generate a professional product description for the following Lumibright product.
Include:
1. A compelling headline (max 10 words)
2. A short description (2-3 sentences)
3. A detailed description (1 paragraph)
4. Key features as bullet points (5-8 points)
5. Recommended applications (3-5 suggestions)

Product Information:
{product_info}

Format the output as clear sections with headers using markdown."""
    
    msg = UserMessage(text=prompt)
    response = await chat.send_message(msg)
    return response


async def generate_datasheet(product: dict, custom_prompt: str = None) -> str:
    product_info = get_product_info_string(product)
    chat = LlmChat(
        api_key=OPENAI_API_KEY,
        session_id=f"datasheet-{datetime.now().timestamp()}",
        system_message="""You are a technical documentation specialist for Lumibright, a professional LED lighting manufacturer.
Generate precise, industry-standard technical datasheets.
Use proper lighting industry terminology and standards (IEC, EN, ANSI).
Include appropriate warnings and compliance information.
Do NOT hallucinate certifications - only mention standards commonly expected for this type of product."""
    ).with_model("openai", "gpt-4o")
    
    prompt = custom_prompt or f"""Generate a complete technical datasheet in Markdown format for the following product.

The datasheet should include these sections:
1. **Product Overview** - Name, family, brand
2. **Technical Specifications** - Table format with all specs
3. **Electrical Data** - Voltage, wattage, power factor
4. **Photometric Data** - Lumens, CRI, CCT, beam angles
5. **Physical Specifications** - Dimensions, weight, material, IP rating
6. **Installation Notes** - Mounting type, recommended practices
7. **Ordering Information** - SKU format, available configurations
8. **Compliance & Standards** - Expected certifications (note: verify before publishing)
9. **Warranty Information** - Standard warranty terms

Product Information:
{product_info}

Use a clean, professional layout with tables where appropriate.
Mark any assumed/estimated values with [*] to indicate they need verification."""
    
    msg = UserMessage(text=prompt)
    response = await chat.send_message(msg)
    return response


async def generate_structured_specs(product: dict) -> dict:
    product_info = get_product_info_string(product)
    chat = LlmChat(
        api_key=OPENAI_API_KEY,
        session_id=f"specs-{datetime.now().timestamp()}",
        system_message="""You are a data extraction specialist. Extract and normalize product specifications
into a structured JSON format suitable for database storage and filtering.
Always output valid JSON only, no other text."""
    ).with_model("openai", "gpt-4o")
    
    msg = UserMessage(
        text=f"""Extract and normalize the specifications from this product into a structured JSON object.

The JSON should follow this schema:
{{
  "wattage": number or null,
  "voltage_min": number or null,
  "voltage_max": number or null,
  "cct_options": [list of numbers in Kelvin],
  "cri": number or null,
  "beam_angles": [list of numbers in degrees],
  "ip_rating": string or null,
  "ik_rating": string or null,
  "material": string or null,
  "finish_options": [list of strings],
  "dimmable": boolean,
  "dimming_methods": [list of strings],
  "lifetime_hours": number or null,
  "lumen_output": number or null,
  "efficacy_lm_w": number or null,
  "mounting_type": string or null,
  "location": "indoor" or "outdoor" or "both",
  "weight_kg": number or null
}}

Product Information:
{product_info}

Output ONLY the JSON object, no explanations."""
    )
    
    response = await chat.send_message(msg)
    try:
        clean = response.strip()
        if clean.startswith("```"):
            clean = clean.split("\n", 1)[1]
            clean = clean.rsplit("```", 1)[0]
        return json.loads(clean)
    except json.JSONDecodeError:
        logger.error(f"Failed to parse structured specs JSON: {response[:200]}")
        return {"raw_response": response}
