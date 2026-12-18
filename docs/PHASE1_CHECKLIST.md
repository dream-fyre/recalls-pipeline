# Phase 1 checklist

Work through these in order. Commit after each one.

1. [ ] Get a free openFDA API key and put it in `.env`
2. [ ] Explore the API in Postman (you already know this tool): try `limit`, `search`, `sort`
       on `report_date`, and look at the response headers
3. [ ] Save one real response as `tests/fixtures/sample_response.json`
4. [ ] `fetch_page`: one request with a timeout and logging. No retries yet
5. [ ] `fetch_all`: loop through pages. Test with a narrow date range first
6. [ ] Add retries with backoff, only for failures worth retrying
7. [ ] `Recall` model: pick your fields, parse dates, handle missing fields
8. [ ] `main.py`: wire it together. Log the totals fetched, valid, and rejected
9. [ ] Write the "Retries" and "Pagination" bullets in the README's Design decisions section

Stuck for more than ~30 minutes on one item? Ask for an explanation or a review of what
you've written. Don't ask for the answer.
