"""Phase 1 — Pull recall records from the openFDA API.

This is YOUR code to write. The stubs below are a suggested shape, not a requirement.

Things to figure out (read https://open.fda.gov/apis/ first):
  - Query parameters: `search`, `limit`, `sort`, and how the API key is passed.
  - Pagination: `skip` has a ceiling. Read the "Paging" page and look at the `Link`
    response header (`rel="next"`). Which approach scales to the full dataset?
  - Status codes: what should happen on 429? On 500/503? On 404 (hint: openFDA
    returns 404 when a search matches nothing; is that an error for you?)
  - Retries: which failures are worth retrying, and which should fail fast?
    The `tenacity` library is in requirements.txt.
"""

import logging
from collections.abc import Iterator
from datetime import date

import requests

from recalls_pipeline.config import Settings

logger = logging.getLogger(__name__)



def build_params(settings: Settings, since_date: str | None = None) -> dict:
    """Build the query parameters for the first request.

    since_date: 'YYYY-MM-DD'. When set, only fetch records with report_date after it.
                (Not needed until Phase 2, but plan for it now.)
    """

    today_iso = date.today().isoformat()

    params = {"limit": settings.page_size, "sort": "report_date:desc"}

    if settings.api_key:
        params["api_key"] = settings.api_key

    if since_date:
        params["search"] = f"report_date:[{since_date} TO {today_iso}]"

    return params
    


def fetch_page(session: requests.Session, url: str, params: dict | None, settings: Settings) -> requests.Response:
    """Make ONE HTTP request, with timeout. Return the response."""
    # TODO: timeout, log each attempt

    logger.info("Requesting %s", url)
    
    resp = session.get(url, params=params, timeout=settings.request_timeout)
                       
    logger.info("Received response with status code %s", resp.status_code)
    return resp
    


def fetch_all(settings: Settings, since_date: str | None = None) -> Iterator[dict]:
    """ Yields records one page at a time so memory use stays flat regardless of result size."""

    with requests.Session() as session:
        url = settings.base_url
        params = build_params(settings, since_date)
        page = 0
        record_count = 0

        while url:
            page += 1

            resp = fetch_page(session, url, params, settings)

            # Handle 404; No matches means no records, and stop.

            if resp.status_code == 404:
                logger.info("No matching records (404), stopping")
                return

            # Anything else that isn't 200 should raise an error. 
            resp.raise_for_status()


            records = resp.json()["results"]
            logger.info("Page %s: %s records", page, len(records))
            record_count += len(records)

            for record in records:
                yield record

            # Get the next URL from resp.links. If there's no "next", url should become None.
            url = resp.links.get("next", {}).get("url")
            
            # The next URL already includes the query params; only resend the key
            params = {"api_key": settings.api_key} if settings.api_key else None

        logger.info("Fetched %s records across %s pages", record_count, page)


