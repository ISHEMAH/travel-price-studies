import json,subprocess,concurrent.futures as cf,urllib.parse,base64,os,time
def gh(p):
    r=subprocess.run(["gh","api",p],capture_output=True,text=True); 
    return json.loads(r.stdout) if r.returncode==0 else {"err":r.stderr[:160]}
seen={}
for q in ['"google_hotels" "check_in_date" language:python','"google_hotels" "check_in_date" language:typescript','"google_hotels" "check_in_date" language:javascript']:
    for pg in (1,2):
        d=gh(f"search/code?per_page=100&page={pg}&q="+urllib.parse.quote(q))
        if "err" in d: print(q,pg,d["err"]); time.sleep(8); continue
        if pg==1: print(q,"total",d["total_count"])
        for i in d["items"]: seen.setdefault((i["repository"]["full_name"],i["path"]),i["url"])
print(len(seen),"files",len({k[0] for k in seen}),"repos")
os.makedirs("census",exist_ok=True)
def get(kv):
    (r,p),u=kv; d=gh(u.replace("https://api.github.com/",""))
    try: t=base64.b64decode(d["content"]).decode("utf8","ignore")
    except Exception: return None
    return {"repo":r,"path":p,"text":t}
with cf.ThreadPoolExecutor(12) as ex: F=[x for x in ex.map(get,seen.items()) if x]
json.dump(F,open("census/files.json","w")); print(len(F),"files fetched")
