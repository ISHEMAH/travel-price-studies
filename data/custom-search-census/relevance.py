"""Are site-restricted results from non-news sites on topic? Prints titles, and times the tool with and without URL decoding."""
import os,sys,concurrent.futures as cf
from urllib.parse import urlparse
from apify_client import ApifyClient
c=ApifyClient(os.environ["APIFY_TOKEN"])
def run(q,**k):
    r=c.actor("kuezi/google-news-scraper").call(logger=None,run_input={"queries":[q],**k})
    return list(c.dataset(r.default_dataset_id).iterate_items()),(r.finished_at-r.started_at).total_seconds(),r.id
def sites():
    qs=["site:stackoverflow.com python asyncio","site:docs.python.org asyncio","site:en.wikipedia.org rwanda","site:developers.google.com custom search api","site:github.com amadeus api","site:gov.rw visa","site:simonwillison.net sqlite","site:reuters.com asyncio"]
    r=c.actor("kuezi/google-news-scraper").call(logger=None,run_input={"queries":qs,"maxArticlesPerQuery":10})
    out=[f"run {r.id}"]
    I=list(c.dataset(r.default_dataset_id).iterate_items())
    for q in qs:
        J=[a for a in I if a["query"]==q]; w=q.split()[1:]
        hit=sum(any(x.lower() in (a["title"]+a["articleUrl"]).lower() for x in w) if a.get("articleUrl") else 0 for a in J)
        out.append(f"\n{q}: {len(J)} rows, {hit} mention a query word in title or URL")
        out+= [f"   {a['publishedAt'][:10]} {a['articleUrl'] or 'UNRESOLVED'} | {a['title'][:80]}" for a in J[:6]]
    return "\n".join(out)
def timing(name,**k):
    I,s,i=run("bitcoin",timeRange="7d",maxArticlesPerQuery=100,**k)
    return f"\n{name}: {len(I)} rows, {sum(bool(a.get('articleUrl')) for a in I)} real urls, {s:.0f} s, run {i}"
with cf.ThreadPoolExecutor(3) as ex:
    for f in [ex.submit(sites),ex.submit(timing,"decode off",decodeUrls=False),ex.submit(timing,"decode on, 8 parallel (default)"),ex.submit(timing,"decode on, 20 parallel",maxConcurrency=20)]: print(f.result())
