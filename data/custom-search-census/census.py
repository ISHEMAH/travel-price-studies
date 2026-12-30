"""Sample public code that calls Google's Custom Search JSON API and count what it asks for. Prints counts only.
usage: census.py <cache.json outside the repo>"""
import json,subprocess,concurrent.futures as cf,urllib.parse,base64,time,re,sys,os
C=sys.argv[1]
def gh(p):
    r=subprocess.run(["gh","api",p],capture_output=True,text=True)
    return json.loads(r.stdout) if r.returncode==0 else {"err":r.stderr[:160]}
if not os.path.exists(C):
    seen={}
    for lang in ("python","typescript","javascript"):
        for pg in (1,2):
            q=f'"customsearch/v1" language:{lang}'
            for _ in range(4):
                d=gh(f"search/code?per_page=100&page={pg}&q="+urllib.parse.quote(q))
                if "err" not in d: break
                time.sleep(15)
            if "err" in d: print(q,pg,d["err"]); continue
            if pg==1: print(q,"total",d["total_count"])
            for i in d["items"]: seen.setdefault((i["repository"]["full_name"],i["path"]),i["url"])
    def get(kv):
        (r,p),u=kv; d=gh(u.replace("https://api.github.com/",""))
        try: return {"repo":r,"path":p,"text":base64.b64decode(d["content"]).decode("utf8","ignore")}
        except Exception: return None
    with cf.ThreadPoolExecutor(8) as ex: F=[x for x in ex.map(get,seen.items()) if x]
    json.dump(F,open(C,"w"))
F=json.load(open(C))
# keep only the text around each call, so unrelated code in the same file doesn't count
R={}
for f in F:
    t=f["text"]
    for m in re.finditer(r"customsearch/v1",t):
        R.setdefault(f["repo"],[]).append(t[max(0,m.start()-1500):m.start()+2500])
R={k:"\n".join(v) for k,v in R.items()}
n=len(R); print(len(F),"files",n,"repos")
P={"num":r"[\"'&?]num[\"'=]|\bnum\s*[:=]","start":r"[\"'&?]start[\"'=]|\bstart\s*:","dateRestrict":r"dateRestrict","sort by date":r"sort[\"'\s:=]+date","siteSearch":r"siteSearch","site: in query":r"\bsite:\s*[\w${]","searchType image":r"searchType[\"'\s:=,]+image","gl":r"[\"'&?]gl[\"'=]","lr":r"[\"'&?]lr[\"'=]","word news":r"(?i)\bnews\b"}
for k,p in P.items():
    c=sum(bool(re.search(p,t)) for t in R.values()); print(f"{k:18} {c:4} {100*c/n:.0f}%")
g=lambda k,t:bool(re.search(P[k],t))
date=[r for r,t in R.items() if g("dateRestrict",t) or g("sort by date",t)]
news=[r for r,t in R.items() if g("word news",t)]
img=[r for r,t in R.items() if g("searchType image",t)]
print("date filter or date sort",len(date),"| says news",len(news),"| either",len(set(date)|set(news)),"| both",len(set(date)&set(news)),"| image",len(img))
for k,p in {"link":r"[\"'.]link\b","title":r"[\"'.]title\b","snippet":r"[\"'.]snippet\b","displayLink":r"displayLink","pagemap":r"pagemap"}.items():
    c=sum(bool(re.search(p,t)) for t in R.values()); print(f"reads {k:12} {c:4} {100*c/n:.0f}%")
