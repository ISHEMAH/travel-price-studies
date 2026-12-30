# What public code asks Google's Custom Search JSON API for

Collected 30 December 2026. 600 files from 589 GitHub repos that contain `customsearch/v1` (first 200 results each for Python, TypeScript and JavaScript).

- `census.py`, `census-2026-12-30.txt`: the sample and the counts. Text matching near each call, nothing executed. Repo names are not published.
- `operators.py`, `operators-2026-12-30.txt`: plain, quoted and `intitle:` Google News queries, with and without `site:`.
- `coverage.py`, `relevance.py` and their outputs: site and date limits, sample results, run times.
- `snippet.py`: the function from the article, with its output.

The Google News runs use the author's own Apify Actor, `kuezi/google-news-scraper`. Set `APIFY_TOKEN` to rerun them.
