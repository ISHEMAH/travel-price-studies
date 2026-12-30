"""Does quoting or intitle: make Google News results on topic? Title match per query form. URL resolving off (fast)."""
import os,concurrent.futures as cf
from apify_client import ApifyClient
c=ApifyClient(os.environ["APIFY_TOKEN"])
T=[("bbc.com","rwanda"),("reuters.com","central bank"),("techcrunch.com","openai"),("theguardian.com","heat pump"),(None,"rwanda"),(None,"central bank"),(None,"openai"),(None,"heat pump")]
forms={"plain":lambda t:t,"quoted":lambda t:f'"{t}"',"intitle":lambda t:f'intitle:"{t}"'}
def run(tr):
    qs={(s,t,n):(f"site:{s} " if s else "")+f(t) for s,t in T for n,f in forms.items()}
    r=c.actor("kuezi/google-news-scraper").call(logger=None,run_input={"queries":list(qs.values()),"timeRange":tr,"maxArticlesPerQuery":100,"decodeUrls":False})
    I=list(c.dataset(r.default_dataset_id).iterate_items()); out=[f"\ntimeRange={tr} run {r.id} {(r.finished_at-r.started_at).total_seconds():.0f}s {len(I)} rows"]
    for (s,t,n),q in qs.items():
        J=[a for a in I if a["query"]==q]; hit=sum(t in a["title"].lower() for a in J)
        J10=J[:10]; out.append(f"{(s or 'all sites'):16} {t:13} {n:8} rows={len(J):3} title has it={hit:3}  newest10={sum(t in a['title'].lower() for a in J10)}/{len(J10)}")
    return "\n".join(out)
with cf.ThreadPoolExecutor(2) as ex:
    for o in ex.map(run,["30d","any"]): print(o)
