"""
Shared state object passed between agents in the LangGraph workflow.
Each agent node reads from and writes to this state.
"""
from typing import List, Optional, TypedDict


class SupportState(TypedDict, total=False):
    # Input
    customer_id: str
    raw_message: str

    # Query understanding agent output
    intent: str
    urgency: str  # low | medium | high
    entities: dict

    # Knowledge retrieval agent output
    knowledge_snippets: List[str]
    knowledge_sources: List[str]

    # Customer account lookup
    account_info: dict

    # Ticket generation agent output
    ticket_id: Optional[str]
    ticket_priority: Optional[str]
    needs_ticket: bool

    # Response creation agent output
    final_response: str

    # Routing / control
    next_agent: str
    trace: List[str]  # log of which agents ran, for observability
