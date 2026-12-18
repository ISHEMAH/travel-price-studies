import json,statistics as st,sys
from datetime import datetime,timezone
from collections import defaultdict
items=json.load(open("posts.json"))
now=datetime.fromisoformat(max(m["scrapedAt"] for m in items).replace("Z","+00:00"))
CH=["cointelegraph","whale_alert_io","binance_announcements","AJENews_Official","bbcrussian","meduzalive","rian_ru"]
by=defaultdict(list)
for m in items:
    if m["channel"] in CH and m.get("views") is not None and m.get("date"):
        by[m["channel"]].append(((now-datetime.fromisoformat(m["date"])).total_seconds()/3600,m["views"]))
B=[(0,1,"<1 h"),(1,3,"1-3 h"),(3,6,"3-6 h"),(6,12,"6-12 h"),(12,24,"12-24 h"),(24,48,"1-2 d"),(48,96,"2-4 d"),(96,168,"4-7 d")]
ref={ch:st.median([x for g,x in v if 96<=g<168]) for ch,v in by.items()}
out=[]
for a,b,l in B:
    r=[]; n=0
    for ch,v in by.items():
        xs=[x for g,x in v if a<=g<b]; n+=len(xs)
        if xs: r.append(st.median(xs)/ref[ch])
    out.append((l,n,len(r),round(100*st.median(r)),round(100*min(r)),round(100*max(r))))
    print(l,"posts",n,"channels",len(r),"median %",out[-1][3],"range",out[-1][4],out[-1][5])
json.dump(out,open("curve.json","w"))
print("now",now, {ch:len(v) for ch,v in by.items()}, ref)
