"""
Integration with an external customer account API.

In production this would call a real CRM / billing system. Here it's a mock
client with the same interface, so swapping in a real HTTP call later only
touches this file.
"""
import random
from typing import Dict

from app.config import settings

_MOCK_ACCOUNTS = {
    "CUST-1001": {
        "customer_id": "CUST-1001",
        "name": "Jordan Blake",
        "plan": "Enterprise",
        "status": "active",
        "open_tickets": 0,
        "renewal_date": "2026-11-01",
    },
    "CUST-1002": {
        "customer_id": "CUST-1002",
        "name": "Priya Nair",
        "plan": "Pro",
        "status": "past_due",
        "open_tickets": 1,
        "renewal_date": "2026-08-15",
    },
}


def get_account_details(customer_id: str) -> Dict:
    """
    Fetch customer account details.

    Replace this body with a real HTTP call, e.g.:

        response = httpx.get(
            f"{settings.ACCOUNTS_API_BASE_URL}/customers/{customer_id}",
            headers={"Authorization": f"Bearer {settings.ACCOUNTS_API_KEY}"},
        )
        response.raise_for_status()
        return response.json()
    """
    if customer_id in _MOCK_ACCOUNTS:
        return _MOCK_ACCOUNTS[customer_id]

    # Simulate a generic account for unknown IDs instead of failing hard
    return {
        "customer_id": customer_id,
        "name": "Unknown Customer",
        "plan": random.choice(["Free", "Pro", "Enterprise"]),
        "status": "active",
        "open_tickets": 0,
        "renewal_date": None,
    }
