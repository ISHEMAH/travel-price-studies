import json,re,sys,collections as C
F=json.load(open(sys.argv[1]))
P="q check_in_date check_out_date gl hl currency adults children children_ages geo_search sort_by min_price max_price property_types amenities rating brands hotel_class free_cancellation special_offers eco_certified vacation_rentals bedrooms bathrooms next_page_token property_token no_cache async".split()
R="properties name rate_per_night total_rate extracted_lowest overall_rating reviews hotel_class gps_coordinates amenities images thumbnail link prices featured_prices property_token description location_rating nearby_places check_in_time deal typical_price_range ads address phone".split()
OUT={"rating","amenities","hotel_class","free_cancellation","eco_certified","special_offers","property_token","brands"}
ex={}
repos=C.defaultdict(lambda:{"p":set(),"r":set(),"f":set()})
for f in F:
    t=f["text"]; r=repos[f["repo"]]
    # only look near an engine mention, so unrelated keys elsewhere in the file don't count
    w="\n".join(t[max(0,m.start()-1500):m.end()+1500] for m in re.finditer("google_hotels",t))
    for k in P:
        ms=[m for m in re.finditer(rf"""(["']{k}["']\s*[:\]]|(?<![\w.]){k}\s*:(?!:)|\.set\(\s*["']{k}["']|append\(\s*["']{k}["'])""",w)]
        for m in ms:
            line=w[m.start():].split("\n")[0][:160]; rest=line[len(m.group(0)):]
            if re.search(rf"""(get\(\s*["']{k}["']|\w\[\s*["']{k}["']\s*\]|\w\??\.{k}\b)""",rest) and k in OUT: continue   # copies a result field
            if k in OUT and re.match(r"\s*(\[\]|\{|string|number|str\b|list|List|float|int\b|\?)",rest): continue      # type or schema
            if k=="children" and re.match(r"""\s*["']?0\b""",rest): continue                                              # default value
            r["p"].add(k); ex.setdefault(k,[]).append((f["repo"],line)); break
    for k in R:
        if re.search(rf"""(get\(\s*["']{k}["']|\[\s*["']{k}["']\s*\]|\??\.{k}\b)""",t): r["r"].add(k)
    if re.search("serpapi",t,re.I): r["f"].add("serpapi")
    if re.search(r"searchapi\.io",t,re.I): r["f"].add("searchapi.io")
S={k:r for k,r in repos.items() if "serpapi" in r["f"]}
n=len(S); print("files",len(F),"repos",len(repos),"mention SerpApi",n)
for key in "pr": print({"p":"PARAMS","r":"FIELDS"}[key]); [print(f"  {k:22}{v:4} {v*100/n:3.0f}%") for k,v in C.Counter(x for r in S.values() for x in r[key]).most_common()]
# Actor: same meaning / easy to do yourself on the result / not possible
CLIENT={"sort_by","min_price","hotel_class","next_page_token"}
NO={"children","children_ages","amenities","property_types","brands","free_cancellation","special_offers","eco_certified","vacation_rentals","bedrooms","bathrooms","property_token","geo_search"}
direct=[k for k,r in S.items() if not r["p"]&(CLIENT|NO)]
client=[k for k,r in S.items() if r["p"]&CLIENT and not r["p"]&NO]
no=[k for k,r in S.items() if r["p"]&NO]
for a,b in (("direct",direct),("needs client-side step",client),("names an unsupported parameter",no)): print(f"{a}: {len(b)} {len(b)*100/n:.0f}%")
print("unsupported:",C.Counter(x for k in no for x in S[k]["p"]&NO).most_common())
fit=direct+client
GAP={"amenities","property_token","check_in_time","location_rating","typical_price_range","ads"}   # response fields the Actor has no equivalent for
gap=[k for k in fit if S[k]["r"]&GAP]
print(f"request fits: {len(fit)} {len(fit)*100/n:.0f}%; of those also read a field the Actor lacks: {len(gap)}; fits both ways: {len(fit)-len(gap)} {(len(fit)-len(gap))*100/n:.0f}%")
print("missing fields:",C.Counter(x for k in gap for x in S[k]["r"]&GAP).most_common())
print("names children or children_ages:",sum(bool(r["p"]&{"children","children_ages"}) for r in S.values()))
print("reads per-site prices:",sum(bool(r["r"]&{"prices","featured_prices"}) for r in S.values()))

if len(sys.argv)>2:
    import random; random.seed(1)
    for k in sys.argv[2].split(","):
        print("==",k)
        for a,l in random.sample(ex.get(k,[]),min(14,len(ex.get(k,[])))): print("   ",l)
