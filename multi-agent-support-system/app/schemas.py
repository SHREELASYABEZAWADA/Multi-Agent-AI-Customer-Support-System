from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class SupportRequest(BaseModel):
    customer_id: str = Field(..., description="Unique customer/account identifier")
    message: str = Field(..., min_length=1, description="Customer's support message")


class SupportResponse(BaseModel):
    customer_id: str
    intent: str
    urgency: str
    entities: Dict
    ticket_id: Optional[str] = None
    ticket_priority: Optional[str] = None
    needs_ticket: bool
    response: str
    knowledge_sources: List[str]
    agent_trace: List[str]


class HealthResponse(BaseModel):
    status: str
    llm_model: str
    orchestration: str = "LangGraph"
