import json, statistics as st
from datetime import datetime
a = {m["url"]: m for m in json.load(open("posts.json"))}
b = json.load(open("posts-recheck.json"))
t1 = datetime.fromisoformat(next(iter(a.values()))["scrapedAt"].replace("Z","+00:00"))
t2 = datetime.fromisoformat(b[0]["scrapedAt"].replace("Z","+00:00"))
print("gap h", round((t2-t1).total_seconds()/3600, 2))
rows = []
for m in b:
    o = a.get(m["url"])
    if not o or not o["views"] or m["views"] is None: continue
    age = (t1 - datetime.fromisoformat(o["date"])).total_seconds()/3600
    rows.append((age, o["views"], m["views"]))
for lo, hi in [(0,1),(1,3),(3,6),(6,12),(12,24),(24,48)]:
    g = [n/o - 1 for age,o,n in rows if lo <= age < hi]
    if g: print(f"{lo}-{hi} h old at pull 1: {len(g)} posts, median growth {st.median(g):.0%}, range {min(g):.0%} to {max(g):.0%}")
