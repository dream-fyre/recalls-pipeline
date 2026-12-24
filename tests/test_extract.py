"""Phase 3 — Tests. The `responses` library fakes HTTP calls, so tests never hit the real API.

One example is written to show the pattern. Deciding WHAT else to test is the skill.
Ideas to consider:
  - Pagination stops when there's no next page
  - A 429 or 503 is retried, then succeeds
  - A 400 is NOT retried
  - Records missing optional fields still validate; records missing required ones don't
  - Dates in 'YYYYMMDD' format parse correctly
"""

import json
from pathlib import Path

import pytest
import responses

FIXTURE = Path(__file__).parent / "fixtures" / "sample_response.json"
API_URL = "https://api.fda.gov/device/enforcement.json"


@pytest.fixture
def sample_payload() -> dict:
    return json.loads(FIXTURE.read_text())


@responses.activate
def test_example_mocked_api_call(sample_payload):
    """Shows the mocking pattern. Replace it with tests of your own functions."""
    import requests

    responses.add(responses.GET, API_URL, json=sample_payload, status=200)

    resp = requests.get(API_URL, params={"limit": 2}, timeout=10)

    assert resp.status_code == 200
    assert len(resp.json()["results"]) == len(sample_payload["results"])
