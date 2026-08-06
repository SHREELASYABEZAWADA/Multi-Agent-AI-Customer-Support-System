"""
Agent 4: Response Creation

Synthesizes a final customer-facing response using the retrieved knowledge,
account context, and ticket status, via an LLM call grounded in that context.
"""
import logging

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.config import settings
from app.state import SupportState

logger = logging.getLogger("agents.response_creation")

SYSTEM_PROMPT = """You are a friendly, professional customer support agent. \
Write a short, helpful response to the customer using the context below. \
Be warm but concise (3-5 sentences max).

Customer: {customer_name} ({plan} plan, account status: {account_status})
Detected intent: {intent} | Urgency: {urgency}

Relevant knowledge base info:
{knowledge}

Ticket status: {ticket_status}

Rules:
- If a ticket was created, reassure the customer it's being handled and give the ticket ID.
- If no ticket was needed, answer directly using the knowledge base info.
- Never make up policy details not present in the knowledge base info.
"""

prompt = ChatPromptTemplate.from_messages(
    [("system", SYSTEM_PROMPT), ("human", "{message}")]
)


def run(state: SupportState) -> SupportState:
    llm = ChatOpenAI(
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        api_key=settings.OPENAI_API_KEY,
    )
    chain = prompt | llm | StrOutputParser()

    account = state.get("account_info", {})
    ticket_status = (
        f"Ticket {state['ticket_id']} created (priority: {state['ticket_priority']})"
        if state.get("needs_ticket")
        else "No ticket needed — resolved via self-service."
    )

    response_text = chain.invoke(
        {
            "customer_name": account.get("name", "Customer"),
            "plan": account.get("plan", "Unknown"),
            "account_status": account.get("status", "unknown"),
            "intent": state.get("intent", "general"),
            "urgency": state.get("urgency", "medium"),
            "knowledge": "\n".join(state.get("knowledge_snippets", [])) or "No specific KB match found.",
            "ticket_status": ticket_status,
            "message": state["raw_message"],
        }
    )

    state["final_response"] = response_text
    state.setdefault("trace", []).append("response_creation")
    return state
