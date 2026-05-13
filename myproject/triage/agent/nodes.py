import json
from langchain_ollama import ChatOllama
from triage.agent.state import TriageState

llm = ChatOllama(model="llama3", format="json", temperature=0)

def classifer(state: TriageState):
    prompt = f"""Classify this trade message into exactly one of the following categories:

- "purchase_inquiry": a buyer asking for a price, quote, or to procure a specific product (includes messages like "looking for a supplier to buy from")
- "supplier_inquiry": asking whether a factory can manufacture something, OEM/ODM production capability, factory capacity, or MOQ — NOT simply looking to buy a product
- "logistics": asking about shipping, delivery, freight, or customs
- "general": anything that does not clearly fit the above

Message: "{state['message']}"

Return JSON: {{"message_type": "<category>"}}"""

    response = llm.invoke(prompt)
    try:
        data = json.loads(response.content)
        return {"message_type": data.get("message_type")}
    except (json.JSONDecodeError, AttributeError):
        return {"message_type": None}

def _to_str(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value or None
    if isinstance(value, dict):
        return " ".join(str(v) for v in value.values() if v is not None) or None
    return str(value)

def extractor(state: TriageState):
    prompt = f"""
    Extract trade details from this message: "{state['message']}"

    Return ONLY a flat JSON object with exactly these string keys:
    - "product": a plain string describing the item, e.g. "PP woven bags"
    - "quantity": a plain string with amount and units, e.g. "500 units"
    - "destination": a plain string for city/country/region, e.g. "Dubai"
    - "timeline": a plain string for delivery date or deadline, e.g. "end of August"
    - "confidence": one of exactly "high", "medium", or "low"

    All values must be plain strings, never nested objects or arrays.
    If a field cannot be extracted with reasonable confidence, set it to null.
    Also return null for any field where the message explicitly states it is unknown or pending,
    including phrases like "TBD", "to be determined", "not confirmed", "not confirmed yet",
    "unknown", "N/A", "same as before", or "same as last time".
    """

    response = llm.invoke(prompt)
    try:
        data = json.loads(response.content)
        return {
            "product": _to_str(data.get("product")),
            "quantity": _to_str(data.get("quantity")),
            "destination": _to_str(data.get("destination")),
            "timeline": _to_str(data.get("timeline")),
            "confidence": _to_str(data.get("confidence")) or "low",
        }
    except (json.JSONDecodeError, AttributeError):
        return {
            "product": None,
            "quantity": None,
            "destination": None,
            "timeline": None,
            "confidence": "low",
        }

def reviewer(state: TriageState):

    core_fields = [
        state.get('product'), 
        state.get('quantity'), 
        state.get('destination'), 
        state.get('timeline')
    ]
    
    missing_count = core_fields.count(None)
    
    if missing_count >= 2 or state.get('confidence') == 'low':
        return {"needs_review": True}
    
    return {"needs_review": False}
    
    