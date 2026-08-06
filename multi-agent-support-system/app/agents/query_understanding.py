"""
Agent 1: Query Understanding

Classifies the customer's message into an intent and urgency level, and
extracts key entities (e.g. order IDs, product names) using an LLM call
with structured JSON output.
"""
import json
import logging

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from app.config import settings
from app.state import SupportState

logger = logging.getLogger("agents.query_understanding")

SYSTEM_PROMPT = """You are a customer support triage assistant. Classify the \
customer's message and respond ONLY with valid JSON in this exact shape, no \
markdown fences, no extra text:

{{
  "intent": "billing" | "technical" | "account" | "general",
  "urgency": "low" | "medium" | "high",
  "entities": {{"key": "value"}}
}}

Rules for urgency:
- "high": service outage, security concern, angry/escalated tone, billing failure blocking access
- "medium": functional issue with a workaround, time-sensitive question
- "low": general question, feature request, informational
"""

prompt = ChatPromptTemplate.from_messages(
    [("system", SYSTEM_PROMPT), ("human", "{message}")]
)


def run(state: SupportState) -> SupportState:
    llm = ChatOpenAI(
        model=settings.LLM_MODEL,
        temperature=0,  # deterministic classification
        api_key=settings.OPENAI_API_KEY,
    )
    chain = prompt | llm

    result = chain.invoke({"message": state["raw_message"]})

    try:
        parsed = json.loads(result.content)
    except json.JSONDecodeError:
        logger.warning("Query understanding returned non-JSON output; falling back to defaults")
        parsed = {"intent": "general", "urgency": "medium", "entities": {}}

    state["intent"] = parsed.get("intent", "general")
    state["urgency"] = parsed.get("urgency", "medium")
    state["entities"] = parsed.get("entities", {})
    state.setdefault("trace", []).append("query_understanding")
    return state
