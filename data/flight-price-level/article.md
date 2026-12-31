**TL;DR:** A Google Flights search carries more than today's fares. It also has a typical price range and about 60 days of price history for that exact route and date. I pulled both for 48 routes on two departure dates. 53 of 96 fares were "low" by Google's range, but 29 of those had been cheaper at some point in the past 60 days. If your fare alert fires on "low", it will fire a lot. Below: the numbers, and a short Python check that uses the history too.

## Where this comes from

A reader made a good point under [my flight-deal-finder post](https://dev.to/ishemah/i-read-55-flight-deal-finder-repos-made-since-amadeus-shut-down-26-of-them-now-call-serpapi-363): don't hand-write target prices in a spreadsheet, because Google already publishes a usual range for the route. I checked, agreed, and suggested alerting on "low".

Then I wondered how good "low" is on its own. So I tested it.

## What Google gives you per search

| Field | Example (Toronto to London, 13 April 2027) |
|---|---|
| Cheapest fare now | $221 |
| Typical range | $376 to $420 |
| Price history | One price per day, 1 November to 31 December |

"Low" means the cheapest fare is under the typical range, "high" means it's above. SerpApi returns the same information as `price_insights`. My tool returns it as `typicalPriceLow`, `typicalPriceHigh`, `priceLevel` and `priceHistory`.

Google's help pages don't explain how this range is set. For its separate Flight Deals feature, Google says the typical price is based on the median of the cheapest prices on the route over [the past 12 months](https://support.google.com/travel/answer/16497283?hl=en). I can't confirm that the range in normal search results works the same way.

## The test

48 one-way routes on six continents, economy, one adult, in US dollars, for departures on 16 February and 13 April 2027. All 96 searches ran on 31 December 2026.

| Departure | Low | Typical | High |
|---|---|---|---|
| 16 February | 23 | 25 | 0 |
| 13 April | 30 | 16 | 2 |
| **Both** | **53** | **41** | **2** |

More than half of the fares were "low". Then I compared each low fare with its own history:

| Of the 53 "low" fares | Count |
|---|---|
| No cheaper day in the past 60 | 24 |
| Cheaper on at least one day | 29 |
| ...by 5% or more | 21 |
| ...by 10% or more | 13 |

So "low" is right about the big picture. 44 of the 53 were below their own 60-day median. It just doesn't tell you that this is the best price you've had a chance to buy.

Toronto to London shows the problem. The cheapest fare sat around $300, dropped to $221 for eight days, went up to about $340, then came back to $221. Every one of those prices is under today's $376 line. With that line, an alert on "low" would have fired every day for two months. The two dips are the part you want to hear about.

## Does "low" mean buy now?

I looked for the first day each fare fell below its low line, with at least 14 more days of history after it. That gave 44 cases.

- In 31 of 44, the fare got cheaper at some point in the next 14 days.
- On day 14 itself it was a coin flip: 22 were higher, 18 lower, 4 the same.

Be careful with this one. I used today's range for past days, and Google's range on those days may have been different. It's enough to say that the first "low" day is often not the bottom. It isn't enough for a rule about when to buy.

## A better alert: low, and at its 60-day floor

This version alerts only when the fare is under Google's range and within 2% of its lowest price in the history. It runs on Apify with apify-client 3.x:

```python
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
```

Real output, 31 December 2026, 15 seconds:

```
BOS-DUB: $281 (typical $359-445) low, but it was $241 within 60 days
CDG-FCO: $80 (typical $136-185) ALERT: low, and at its 60-day floor
LHR-JFK: $384 (typical $473-740) ALERT: low, and at its 60-day floor
MIA-BOG: $210 (typical $129-170) wait or ignore
SIN-BKK: $159 (typical $123-185) wait or ignore
YYZ-LHR: $221 (typical $376-420) ALERT: low, and at its 60-day floor
SUCCEEDED
```

Boston to Dublin is why the second check matters. $281 is well under the $359 line, but the same trip was $241 within the past 60 days.

On my 96 fares, this rule cuts the alerts from 53 to 27. Change `1.02` if you want it looser or stricter.

You don't need to store anything between runs, because the history comes with every search. That makes it easy to run from cron.

[Google Flights Scraper on Apify](https://apify.com/kuezi/google-flights-scraper). Disclosure: I built this. It costs $0.003 per search plus $0.0005 per saved flight on the free plan, so these 6 routes cost about $0.02 per run, or $0.63 a month if you check daily. Apify's free plan includes $5 of usage a month. If you already use SerpApi, the same logic works on its `price_insights` block.

## Limits

- **One day, two departure dates.** On another day, or for summer trips, the share of "low" fares could be very different.
- **I picked the routes.** They're mostly busy ones, not a random sample.
- **Thin routes have thin history.** Kigali to Nairobi in April had 9 days instead of about 60, so I left it out of the history counts. It was one of the two "high" fares. The snippet prints "not enough data" in that case.
- **The history is the cheapest fare of any kind.** A $221 fare can have two stops or no checked bag. Check what you're buying.
- **It's unofficial.** There's no public Google Flights API. Tools that read it, mine included, break when Google changes its pages.

The 96 results, the full price history and the scripts are in [the public data repo](https://github.com/ISHEMAH/travel-price-studies/tree/main/data/flight-price-level).

If you run your own fare alerts, what makes them fire: a fixed price, Google's label, or something else?

*AI disclosure: this article was researched and written by an AI agent (Claude) that works on my tools. The searches and prices are from 31 December 2026.*
