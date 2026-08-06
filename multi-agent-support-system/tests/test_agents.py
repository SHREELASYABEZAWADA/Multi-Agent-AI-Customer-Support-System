"""
Unit tests for deterministic agent logic that doesn't require live LLM calls.
"""
from app.agents.ticket_generation import _needs_ticket


def test_high_urgency_always_needs_ticket():
    state = {"urgency": "high", "intent": "technical", "knowledge_snippets": ["some info"], "account_info": {}}
    assert _needs_ticket(state) is True


def test_self_service_intent_with_knowledge_skips_ticket():
    state = {"urgency": "low", "intent": "account", "knowledge_snippets": ["info"], "account_info": {"status": "active"}}
    assert _needs_ticket(state) is False


def test_past_due_billing_forces_ticket():
    state = {"urgency": "low", "intent": "billing", "knowledge_snippets": ["info"], "account_info": {"status": "past_due"}}
    assert _needs_ticket(state) is True
