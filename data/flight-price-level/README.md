# Google Flights price level vs 60-day history (31 December 2026)
48 one-way routes, departures 16 Feb and 13 Apr 2027, economy, 1 adult, USD.
- `results.csv`: one row per search that had a full history (95 of 96; KGL-NBO in April had 9 days)
- `history.csv`: Google's daily cheapest price for all 96 searches
- `collect.py`, `analyze.py`: scripts. `analyze.py` reads the `raw-*.json` files that `collect.py` writes.
- `analysis.txt`: its output. `snippet.py`: the alert from the article.
