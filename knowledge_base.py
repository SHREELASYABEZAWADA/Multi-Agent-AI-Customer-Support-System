"""
A minimal in-memory knowledge base used by the retrieval agent.
Swap this for a real vector store (FAISS/Chroma/Pinecone) in production —
see the companion 'Enterprise AI Knowledge Assistant' RAG project for a
full ingestion + embedding pipeline that plugs in here directly.
"""
from typing import List, Tuple

_KB = [
    ("billing_faq", "Refunds are processed within 5-7 business days to the original payment method."),
    ("billing_faq", "Past-due accounts are given a 14-day grace period before service is paused."),
    ("technical_faq", "API rate limits reset every 60 seconds; 429 errors include a Retry-After header."),
    ("technical_faq", "SSO login issues are usually resolved by re-syncing the SAML certificate in account settings."),
    ("account_faq", "Plan upgrades take effect immediately; downgrades apply at the next billing cycle."),
    ("account_faq", "Enterprise accounts include a dedicated support Slack channel and 1-hour SLA."),
]


def search_knowledge_base(query: str, top_k: int = 3) -> Tuple[List[str], List[str]]:
    """
    Naive keyword-overlap search, standing in for real semantic retrieval.
    Returns (snippets, sources).
    """
    query_terms = set(query.lower().split())
    scored = []
    for source, text in _KB:
        overlap = len(query_terms & set(text.lower().split()))
        if overlap > 0:
            scored.append((overlap, source, text))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:top_k] if scored else [(0, s, t) for s, t in _KB[:top_k]]

    snippets = [t for _, _, t in top]
    sources = [s for _, s, _ in top]
    return snippets, sources
