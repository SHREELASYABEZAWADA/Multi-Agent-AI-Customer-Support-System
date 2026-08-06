"""
Agent 2: Knowledge Retrieval

Pulls relevant knowledge base snippets and the customer's account details
so downstream agents have grounded context to work with.
"""
import logging

from app.state import SupportState
from app.integrations.knowledge_base import search_knowledge_base
from app.integrations.accounts_client import get_account_details

logger = logging.getLogger("agents.knowledge_retrieval")


def run(state: SupportState) -> SupportState:
    snippets, sources = search_knowledge_base(state["raw_message"])
    state["knowledge_snippets"] = snippets
    state["knowledge_sources"] = sources

    account_info = get_account_details(state["customer_id"])
    state["account_info"] = account_info

    logger.info(
        "Retrieved %d KB snippets and account info for %s",
        len(snippets),
        state["customer_id"],
    )
    state.setdefault("trace", []).append("knowledge_retrieval")
    return state
