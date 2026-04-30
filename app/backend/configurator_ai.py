import os
import json
import logging
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage

logger = logging.getLogger(__name__)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")


async def generate_config_datasheet(family: dict, selections: dict, config_code: str, bom: list) -> str:
    """Generate a datasheet for a product configuration"""
    selections_str = "\n".join([f"- {k}: {v}" for k, v in selections.items()])
    bom_str = "\n".join([f"- {b['item']} (SKU: {b['sku']}) x{b['qty']}" for b in bom])
    
    chat = LlmChat(
        api_key=OPENAI_API_KEY,
        session_id=f"config-ds-{datetime.now().timestamp()}",
        system_message="""You are a technical documentation specialist for Lumibright, a professional LED lighting manufacturer.
Generate precise configuration datasheets for custom product configurations.
Use proper lighting industry terminology."""
    ).with_model("openai", "gpt-4o")
    
    prompt = f"""Generate a professional configuration datasheet in Markdown format for the following Lumibright product configuration.

Product Family: {family.get('name', 'Unknown')}
Brand: {family.get('brand', 'Lumibright')}
Configuration Code: {config_code}
Description: {family.get('description', '')}

Selected Configuration:
{selections_str}

Bill of Materials:
{bom_str}

The datasheet should include:
1. **Configuration Summary** - Overview of the configured product
2. **Selected Options** - Table of all configuration choices
3. **Bill of Materials** - Complete BOM table with SKUs and quantities
4. **Technical Specifications** - Estimated specs based on selections
5. **Installation Notes** - Relevant installation guidance
6. **Ordering Information** - Configuration code and ordering instructions

Use professional formatting with tables. Mark estimated values with [*]."""
    
    msg = UserMessage(text=prompt)
    response = await chat.send_message(msg)
    return response
