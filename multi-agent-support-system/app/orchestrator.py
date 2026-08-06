"""
Agent orchestration using LangGraph.

Wires the four specialized agents into a directed graph:

    query_understanding -> knowledge_retrieval -> ticket_generation -> response_creation -> END

LangGraph gives us explicit state passing, easy branching (e.g. skip retrieval
for pure account-status questions), and a visual/inspectable execution trace —
which is why it's used here for the top-level flow, while CrewAI (see
app/crew.py) demonstrates a role-based alternative for the same agents.
"""
from langgraph.graph import StateGraph, END

from app.state import SupportState
from app.agents import query_understanding, knowledge_retrieval, ticket_generation, response_creation


def build_graph():
    graph = StateGraph(SupportState)

    graph.add_node("query_understanding", query_understanding.run)
    graph.add_node("knowledge_retrieval", knowledge_retrieval.run)
    graph.add_node("ticket_generation", ticket_generation.run)
    graph.add_node("response_creation", response_creation.run)

    graph.set_entry_point("query_understanding")
    graph.add_edge("query_understanding", "knowledge_retrieval")
    graph.add_edge("knowledge_retrieval", "ticket_generation")
    graph.add_edge("ticket_generation", "response_creation")
    graph.add_edge("response_creation", END)

    return graph.compile()


# Compiled once and reused across requests
support_graph = build_graph()


def run_support_workflow(customer_id: str, message: str) -> SupportState:
    initial_state: SupportState = {
        "customer_id": customer_id,
        "raw_message": message,
        "trace": [],
    }
    result = support_graph.invoke(initial_state)
    return result
