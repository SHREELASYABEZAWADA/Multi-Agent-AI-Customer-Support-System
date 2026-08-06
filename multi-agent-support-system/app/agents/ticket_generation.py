"""
Agent 3: Ticket Generation

Decides whether the query needs a formal support ticket (vs. a fully
self-service answer) and, if so, creates one with a priority derived from
urgency and account status.
"""
import logging
import uuid

from app.config import settings
from app.state import SupportState

logger = logging.getLogger("agents.ticket_generation")

# Intents that can usually be resolved without a human agent
SELF_SERVICE_INTENTS = {"account", "general"}


def _needs_ticket(state: SupportState) -> bool:
    if state["urgency"] == "high":
        return True
    if state["intent"] not in SELF_SERVICE_INTENTS and not state.get("knowledge_snippets"):
        return True
    if state.get("account_info", {}).get("status") == "past_due" and state["intent"] == "billing":
        return True
    return False


def run(state: SupportState) -> SupportState:
    needs_ticket = _needs_ticket(state)
    state["needs_ticket"] = needs_ticket

    if needs_ticket:
        ticket_id = f"TCK-{uuid.uuid4().hex[:8].upper()}"
        priority = state["urgency"]
        state["ticket_id"] = ticket_id
        state["ticket_priority"] = priority

        logger.info(
            "Created ticket %s (priority=%s) for customer %s",
            ticket_id,
            priority,
            state["customer_id"],
        )

        if priority == settings.AUTO_ESCALATE_PRIORITY:
            logger.warning("Ticket %s auto-escalated to human agent queue", ticket_id)
    else:
        state["ticket_id"] = None
        state["ticket_priority"] = None

    state.setdefault("trace", []).append("ticket_generation")
    return state
