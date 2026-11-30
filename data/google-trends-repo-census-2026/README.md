# Google Trends repo census (30 Nov 2026)

Every non-empty public GitHub repo returned by `google-trends in:name created:>2026-09-01` (146 results, 143 non-empty, all 143 cloned on 30 Nov 2026), shallow-cloned and classified.

- `repos.csv`: repo, created date, language, category. Category = what the repo uses to get Google Trends data, from imports in code files (`classify.py`), then checked by hand. "Sells or advertises a hosted service" = the README's main call to action is a paid hosted scraper or API (an Apify Actor, SerpApi, ScrapingBee, Crawlbase, ScraperAPI, RapidAPI, or the author's own SaaS).
- `advertised-actors.csv`: the 41 Apify Actors those repos link to, with status and total users from the Apify API on 30 Nov 2026.

Limits: one search query; GitHub name search also matches `google_trends` and `GoogleTrends`. Categories are one per repo (the main data source).
