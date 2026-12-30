import os
from urllib.parse import urlparse
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
RANGES = {"d1": "1d", "d7": "7d", "w1": "7d", "m1": "30d", "y1": "1y"}

def news_search(q, dateRestrict=None, siteSearch=None, num=10, gl="us", hl="en"):
    if dateRestrict and dateRestrict not in RANGES:
        raise ValueError(f"dateRestrict must be one of {list(RANGES)}")
    # With site:, a plain query matches far too much. intitle: keeps it on topic.
    query = f'site:{siteSearch} intitle:"{q}"' if siteSearch else q
    run = client.actor("kuezi/google-news-scraper").call(logger=None, run_input={
        "queries": [query],
        "timeRange": RANGES.get(dateRestrict, "any"),
        "maxArticlesPerQuery": num,
        "country": gl.upper(), "language": hl,
    })
    items = []
    for a in client.dataset(run.default_dataset_id).iterate_items():
        link = a["articleUrl"] or a["googleNewsUrl"]
        items.append({
            "title": a["title"],
            "link": link,
            "displayLink": urlparse(link).netloc,
            "snippet": "",  # Google News has none
            "publishedAt": a["publishedAt"],
        })
    return {"items": items}

for item in news_search("central bank", dateRestrict="d7", siteSearch="reuters.com", num=5)["items"]:
    print(item["publishedAt"][:10], item["displayLink"], "|", item["title"])
