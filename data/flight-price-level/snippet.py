import os
from apify_client import ApifyClient

routes = ["YYZ-LHR", "LHR-JFK", "CDG-FCO", "BOS-DUB", "MIA-BOG", "SIN-BKK"]

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("kuezi/google-flights-scraper").call(logger=None, run_input={
    "routes": routes,
    "departureDate": "2027-04-13",
    "maxFlightsPerSearch": 1,      # the insights come with the search, not per flight
    "currency": "USD",
})
summary = client.key_value_store(run.default_key_value_store_id).get_record("SUMMARY")["value"]

for s in summary["searches"]:
    price, low, high = s["cheapestPrice"], s["typicalPriceLow"], s["typicalPriceHigh"]
    past = [day["price"] for day in s["priceHistory"][:-1]]   # the last entry is today
    if price is None or low is None or len(past) < 30:
        print(f'{s["route"]}: not enough data')
        continue
    floor = min(past)
    if price >= low:
        verdict = "wait or ignore"
    elif price <= floor * 1.02:
        verdict = "ALERT: low, and at its 60-day floor"
    else:
        verdict = f"low, but it was ${floor} within 60 days"
    print(f'{s["route"]}: ${price} (typical ${low}-{high}) {verdict}')

print(run.status)
