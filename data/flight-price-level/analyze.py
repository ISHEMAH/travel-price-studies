import json,glob,csv
from statistics import median
S=[]
for f in sorted(glob.glob("raw-*.json")):
    d=json.load(open(f))
    for s in d["summary"]["searches"]: S.append(s)
print("searches",len(S))
from collections import Counter
for dep in sorted({s["departureDate"] for s in S}): print(dep,Counter(s["priceLevel"] for s in S if s["departureDate"]==dep))
print("all",Counter(s["priceLevel"] for s in S))
print("history lengths",Counter(len(s["priceHistory"]) for s in S))
full=[s for s in S if len(s["priceHistory"])>=60]
print("first/last dates",Counter((s["priceHistory"][0]["date"],s["priceHistory"][-1]["date"]) for s in full).most_common(5))
print("last history == today's cheapest", sum(s["priceHistory"][-1]["price"]==s["cheapestPrice"] for s in full),len(full))
rows=[]
for s in full:
    h=[p["price"] for p in s["priceHistory"]]; c=s["cheapestPrice"]; past=h[:-1]
    rows.append(dict(route=s["route"],dep=s["departureDate"],price=c,level=s["priceLevel"],lo=s["typicalPriceLow"],hi=s["typicalPriceHigh"],hmin=min(past),hmed=median(past),hmax=max(past),
      cheaper_days=sum(p<c for p in past),n=len(past),changes=sum(a!=b for a,b in zip(h,h[1:])),steps=len(h)-1,range_width=round(s["typicalPriceHigh"]/s["typicalPriceLow"],2)))
csv.DictWriter(o:=open("results.csv","w"),rows[0]).writeheader(); csv.DictWriter(o,rows[0]).writerows(rows)
for l in("low","typical","high"):
    r=[x for x in rows if x["level"]==l]
    if not r: continue
    print(l,len(r),"cheaper at least one day in past:",sum(x["cheaper_days"]>0 for x in r),"| >=5% cheaper:",sum(x["hmin"]<=.95*x["price"] for x in r),"| >=10%:",sum(x["hmin"]<=.9*x["price"] for x in r),"| at/below own 60d median:",sum(x["price"]<=x["hmed"] for x in r),"| strictly below:",sum(x["price"]<x["hmed"] for x in r),"| median % cheaper min:",round(median(100*(1-x["hmin"]/x["price"]) for x in r),1), "| median share of days cheaper",round(median(x["cheaper_days"]/x["n"] for x in r),2))
r=[x for x in rows if x["level"]=="low"]
print("low, distance under low bound median %",round(median(100*(1-x["price"]/x["lo"]) for x in r),1),"within 5%:",sum(x["price"]>.95*x["lo"] for x in r))
print("typical/high but at 60d min or lower:",[(x["route"],x["dep"],x["price"]) for x in rows if x["level"]!="low" and x["cheaper_days"]==0])
print("low but above 60d median:",[(x["route"],x["dep"],x["price"],x["hmed"]) for x in r if x["price"]>x["hmed"]])
print("change share",round(sum(x["changes"] for x in rows)/sum(x["steps"] for x in rows),3),"median changes",median(x["changes"] for x in rows))
print("max/min ratio median",round(median(x["hmax"]/x["hmin"] for x in rows),2),"range width median",median(x["range_width"] for x in rows))
# days in history below today's low bound; and what followed
runs=0;tot=0;wait=[]
for s in full:
    h=[p["price"] for p in s["priceHistory"]]; lo=s["typicalPriceLow"]
    tot+=len(h);runs+=sum(p<lo for p in h)
    i=next((i for i,p in enumerate(h[:-14]) if p<lo and i>0 and h[i-1]>=lo),None)
    if i is not None: wait.append((min(h[i+1:i+15])/h[i]-1, h[i+14]/h[i]-1))
print("history days under low bound",round(runs/tot,2))
print("first drop into low: n",len(wait),"cheaper within 14d",sum(a<0 for a,b in wait),"14d later higher",sum(b>0 for a,b in wait),"same",sum(b==0 for a,b in wait),"lower",sum(b<0 for a,b in wait),"median later",round(median(b for a,b in wait),3))
