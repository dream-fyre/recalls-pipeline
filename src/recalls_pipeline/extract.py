"""Extract device recall records from the openFDA
enforcement API, using cursor-based pagination (Link header)
and retries with exponential backoff for temporary failures."""

import logging
from collections.abc import Iterator
from datetime import date

import requests
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

from recalls_pipeline.config import Settings

logger = logging.getLogger(__name__)


RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def build_params(settings: Settings, since_date: str | None = None) -> dict:
    """Build the query parameters for the first request.

    since_date: 'YYYY-MM-DD'. When set, only fetch records with report_date after it.
    """

    today_iso = date.today().isoformat()

    params = {"limit": settings.page_size, "sort": "report_date:desc"}

    if settings.api_key:
        params["api_key"] = settings.api_key

    if since_date:
        params["search"] = f"report_date:[{since_date} TO {today_iso}]"

    return params


def _is_retryable(exc: BaseException) -> bool:
    """Retry temporary failures (timeouts, connection errors, 429, 5xx); fail fast on everything else."""
    
    if isinstance(exc, (requests.Timeout, requests.ConnectionError)):
        return True

    # HTTP errors: retry only if the status code is in RETRYABLE_STATUS_CODES
    if isinstance(exc, requests.HTTPError):
        return exc.response.status_code in RETRYABLE_STATUS_CODES

    # Anything else, don't retry
    return False


@retry(
    retry=retry_if_exception(_is_retryable),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, max=30),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def fetch_page(
    session: requests.Session, url: str, params: dict | None, settings: Settings
) -> requests.Response:
    """Make ONE HTTP request, with timeout. Return the response."""

    logger.info("Requesting %s", url)

    resp = session.get(url, params=params, timeout=settings.request_timeout)
    logger.info("Received response with status code %s", resp.status_code)

    if resp.status_code != 404:
        resp.raise_for_status()

    return resp


def fetch_all(settings: Settings, since_date: str | None = None) -> Iterator[dict]:
    """Yield every recall record across all pages. 
    Records are yielded one page at a time so memory use stays flat regardless of result size."""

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

            records = resp.json()["results"]
            logger.info("Page %s: %s records", page, len(records))
            record_count += len(records)

            yield from records

            # Get the next URL from resp.links. If there's no "next", url should become None.
            url = resp.links.get("next", {}).get("url")

            # The next URL already includes the query params; only resend the key
            params = {"api_key": settings.api_key} if settings.api_key else None

        logger.info("Fetched %s records across %s pages", record_count, page)
