import json,re,collections as C
F=json.load(open("census/files.json"))
P="departure_id arrival_id outbound_date return_date type travel_class stops adults children infants_in_seat infants_on_lap currency hl gl sort_by max_price max_duration include_airlines exclude_airlines outbound_times bags return_times emissions layover_duration exclude_conns exclude_basic show_hidden deep_search departure_token booking_token multi_city_json selected_flights_json no_cache".split()
R="best_flights other_flights price_insights booking_options airports typical_price_range price_level lowest_price price_history carbon_emissions layovers total_duration airline_logo flight_number legroom extensions overnight often_delayed_by_over_30_min google_flights_url departure_token booking_token travel_class airplane".split()
repos=C.defaultdict(lambda:{"p":set(),"r":set(),"flag":set()})
for f in F:
    t=f["text"]; r=repos[f["repo"]]
    # window: 1500 chars either side of each engine mention, so unrelated keys elsewhere don't count
    w="\n".join(t[max(0,m.start()-1500):m.end()+1500] for m in re.finditer("google_flights",t))
    for k in P:
        if re.search(rf"""(["']{k}["']\s*[:\]]|(?<![\w.]){k}\s*:(?!:)|\.set\(\s*["']{k}["']|append\(\s*["']{k}["'])""",w): r["p"].add(k)
    for k in R:
        if re.search(rf"""(get\(\s*["']{k}["']|\[\s*["']{k}["']\s*\]|\.{k}\b)""",t): r["r"].add(k)
    if re.search(r"""["']?(adults|children)["']?\s*[:=\]]+\s*(=\s*)?(["']\d|str\(|String\()""",w): r["flag"].add("adults as text")
    if re.search(r"""["']?type["']?\s*:\s*["']?3\b""",w): r["flag"].add("type 3")
    if re.search(r"serpapi",t,re.I): r["flag"].add("mentions serpapi")
    if re.search(r"/m/0|kgmid",w): r["flag"].add("kgmid")
    if re.search(r"""(departure_id|arrival_id)["']?\s*[:=]\s*["'][A-Z]{3},""",w) or re.search(r"""["'],["']\.join\([^)]*(origin|dep|arr|dest|airport)""",w): r["flag"].add("several airports")
    if re.search(r"searchapi\.io",t,re.I): r["flag"].add("searchapi.io")
    if re.search(r"return_flights|departure_token",t): r["flag"].add("return-leg call")
n=len(repos); print("repos",n)
c=C.Counter(k for r in repos.values() for k in r["p"]); print("PARAMS",[(k,f"{v*100/n:.0f}%") for k,v in c.most_common()])
c=C.Counter(k for r in repos.values() for k in r["r"]); print("FIELDS",[(k,f"{v*100/n:.0f}%") for k,v in c.most_common()])
c=C.Counter(k for r in repos.values() for k in r["flag"]); print("FLAGS",[(k,v,f"{v*100/n:.0f}%") for k,v in c.most_common()])
HARD={"booking_token","multi_city_json","selected_flights_json"}
SOFT={"bags","return_times","emissions","layover_duration","exclude_conns","exclude_basic","show_hidden","deep_search"}
S=[r for r in repos.values() if "mentions serpapi" in r["flag"]]
full=[r for r in S if not r["p"]&(HARD|SOFT) and not r["flag"]&{"type 3","kgmid","several airports"} and not r["r"]&{"booking_options"}]
soft=[r for r in S if r not in full and not r["p"]&HARD and not r["flag"]&{"type 3","kgmid","several airports"} and not r["r"]&{"booking_options"}]
import collections
why=collections.Counter(x for r in S if r not in full and r not in soft for x in ((r["p"]&HARD)|(r["flag"]&{"type 3","kgmid","several airports"})|(r["r"]&{"booking_options"})))
print("why",why.most_common())
print("SerpApi repos",len(S),"fully covered",len(full),f"{len(full)*100/len(S):.0f}%","only ignored filters",len(soft),"need something refused",len(S)-len(full)-len(soft))
json.dump({k:{a:sorted(b) for a,b in v.items()} for k,v in repos.items()},open("census/repos.json","w"))
