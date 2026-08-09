"""
Example: trigger the business automation pipeline via the REST API.

Usage:
    export INTERNAL_API_KEY=your_key
    python examples/trigger_pipeline.py
"""
import os

import httpx

API_BASE = os.environ.get("API_BASE", "http://localhost:8000")
API_KEY = os.environ["INTERNAL_API_KEY"]

lead = {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane@example.com",
    "company": "Acme Corp",
    "notes": "Requested a demo via the pricing page.",
}

response = httpx.post(
    f"{API_BASE}/pipelines/business-automation",
    json=lead,
    headers={"X-API-Key": API_KEY},
    timeout=30,
)
response.raise_for_status()
print(response.json())
