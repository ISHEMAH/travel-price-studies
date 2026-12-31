import os, json, sys
from concurrent.futures import ThreadPoolExecutor
from apify_client import ApifyClient
R="JFK-LAX JFK-LHR SFO-JFK ORD-MIA ATL-LAS SEA-SFO BOS-DUB LAX-NRT SFO-HNL MIA-BOG DFW-CUN YYZ-LHR YVR-HKG LHR-CDG LHR-IST LHR-DXB LHR-JFK LGW-BCN MAN-AMS DUB-LHR CDG-JFK CDG-FCO FRA-BKK FRA-LIS AMS-ATH MAD-MEX MAD-EZE BCN-BER FCO-JFK ZRH-SIN DXB-BOM DEL-SIN BOM-LHR SIN-BKK SIN-SYD HKG-NRT ICN-NRT SYD-MEL SYD-LAX GRU-LIS JNB-CPT NBO-DXB KGL-NBO CAI-JED LOS-LHR DEL-BOM BKK-HND MEX-CUN".split()
jobs={"feb":"2027-02-16","apr":"2027-04-13"}
c=ApifyClient(os.environ["APIFY_TOKEN"])
jobs={f"{k}-{h}":(d,R[h::2]) for k,d in jobs.items() for h in (0,1)}
def go(k):
    d,routes=jobs[k]
    run=c.actor("kuezi/google-flights-scraper").call(logger=None,run_input={"routes":routes,"departureDate":d,"maxFlightsPerSearch":1,"currency":"USD","country":"us","maxConcurrency":10})
    s=c.key_value_store(run.default_key_value_store_id).get_record("SUMMARY")["value"]
    json.dump({"runId":run.id,"departureDate":d,"startedAt":str(run.started_at),"finishedAt":str(run.finished_at),"usageTotalUsd":run.usage_total_usd,"summary":s},open(f"raw-{k}.json","w"),indent=1)
    return k,run.id,run.status,run.status_message,run.usage_total_usd,run.finished_at-run.started_at
with ThreadPoolExecutor(4) as p:
    for r in p.map(go,jobs): print(r)
