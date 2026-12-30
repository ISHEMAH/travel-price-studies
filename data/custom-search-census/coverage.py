"""What Google News returns for site: and date-limited queries (one Actor run per row).
usage: coverage.py <first row> <last row> <max articles>"""
import os,sys,concurrent.futures as cf
from urllib.parse import urlparse
from datetime import datetime,timezone,timedelta
from apify_client import ApifyClient
c=ApifyClient(os.environ["APIFY_TOKEN"])
Q=[("reuters.com","central bank","7d"),("bbc.com","rwanda","30d"),("techcrunch.com","openai","30d"),("","heat pump subsidies","7d"),("","electric vehicles","1d"),
   ("dev.to","python","30d"),("stackoverflow.com","python asyncio","any"),("docs.python.org","asyncio","any"),("en.wikipedia.org","rwanda","any")]
DAYS={"1d":1,"7d":7,"30d":30}
def one(x):
    s,q,tr=x
    r=c.actor("kuezi/google-news-scraper").call(logger=None,run_input={"queries":[f"site:{s} {q}" if s else q],"timeRange":tr,"maxArticlesPerQuery":int(sys.argv[3])})
    I=list(c.dataset(r.default_dataset_id).iterate_items())
    now=datetime.now(timezone.utc)
    dec=[a for a in I if a.get("articleUrl")]
    host=lambda a:urlparse(a["articleUrl"]).netloc
    on=sum(host(a)==s or host(a).endswith("."+s) for a in dec) if s else None
    old=sum((now-datetime.fromisoformat(a["publishedAt"].replace("Z","+00:00")))>timedelta(days=DAYS[tr]+1) for a in I if a.get("publishedAt")) if tr in DAYS else None
    return f"site={s or '-':20} q={q:22} {tr:4} rows={len(I):3} real_url={len(dec):3} on_site={on} older_than_range={old} publishers={len({a.get('publisher') for a in I})} secs={(r.finished_at-r.started_at).total_seconds():.0f} {r.status} {r.id}"
with cf.ThreadPoolExecutor(3) as ex:
    for l in ex.map(one,Q[int(sys.argv[1]):int(sys.argv[2])]): print(l,flush=True)
