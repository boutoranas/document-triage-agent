from typing import TypedDict, Optional

class TriageState(TypedDict):
    message: str
    
    message_type: Optional[str]
    product: Optional[str]
    quantity: Optional[str]
    destination: Optional[str]
    timeline: Optional[str]
    
    confidence: str
    needs_review: bool