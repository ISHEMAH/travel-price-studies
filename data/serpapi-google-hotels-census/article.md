**TL;DR:** I make a Google Hotels scraper, so I wanted to know who could use it instead of SerpApi. I read 375 public repos that call SerpApi's `google_hotels` engine. About a third (126) use nothing my tool lacks. Another 110 send a search it can run but read a field it doesn't return, mostly amenities. The other 139 use an option it doesn't have, and the most common one is children. Below: the numbers, a tested adapter in Python, and the cases where SerpApi is cheaper.

## What the code asks for

There's no public Google Hotels API for prices, so people call a service. I collected 500 Python, TypeScript and JavaScript files from GitHub code search, from 413 repos. 375 of those repos mention SerpApi.

Beyond the query, dates, adults, currency and language, these are the options they name:

| Option | Repos | My tool |
|---|---|---|
| `children` | 88 | No |
| `sort_by` | 75 | Sort the results yourself |
| `max_price` | 50 | Yes |
| `hotel_class` | 45 | Filter the results yourself |
| `property_token` (details of one hotel) | 41 | No |
| `min_price` | 35 | Filter the results yourself |
| `vacation_rentals` | 30 | No |
| `amenities` (as a filter) | 30 | No |
| `free_cancellation` | 18 | No |

And this is what they read from each hotel:

| Result field | Repos | My tool |
|---|---|---|
| `name` | 277 | Yes |
| `rate_per_night` | 217 | Yes |
| `overall_rating` | 190 | Yes |
| `link` | 172 | Yes, the hotel's website |
| `reviews` | 155 | Yes |
| `amenities` | 145 | No |
| `total_rate` | 134 | Yes |
| `prices` or `featured_prices` (price per booking site) | 53 | Yes, optional |

Put together:

| Could they switch? | Repos | Share |
|---|---|---|
| Yes, nothing missing | 126 | 34% |
| The search fits, but they read a field I don't return | 110 | 29% |
| No, they use an option I don't have | 139 | 37% |

If your app searches for families, stay where you are. A price for two adults is the wrong price for two adults and two children, and nothing in the result would tell you.

## The switch, tested

This function takes SerpApi parameters and returns the same field names. If you pass something it can't do, it raises an error and doesn't guess. It uses apify-client 3.x:

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

SAME = {"q", "check_in_date", "check_out_date", "adults", "currency", "gl", "hl"}
HANDLED = SAME | {"rating", "min_price", "max_price", "hotel_class", "sort_by"}
IGNORED = {"engine", "api_key", "no_cache", "output"}

def google_hotels(params, limit=20, site_prices=False):
    unsupported = {k for k, v in params.items() if v and k not in HANDLED | IGNORED}
    if unsupported:
        raise ValueError(f"not supported: {sorted(unsupported)}")  # better than wrong prices

    run = client.actor("kuezi/google-hotels-scraper").call(logger=None, run_input={
        "queries": [params["q"]],
        "checkInDate": params["check_in_date"],
        "checkOutDate": params["check_out_date"],
        "adults": int(params.get("adults", 2)),
        "currency": params.get("currency", "USD"),
        "country": params.get("gl", "us"),
        "language": params.get("hl", "en"),
        "minRating": {"7": 3.5, "8": 4.0, "9": 4.5}.get(str(params.get("rating")), 0),
        "maxPricePerNight": int(params.get("max_price") or 0),
        "maxResultsPerQuery": limit,
        "includeVendorPrices": site_prices,
    })
    hotels = list(client.dataset(run.default_dataset_id).iterate_items())

    # filters and sorting that SerpApi does for you
    if params.get("min_price"):
        hotels = [h for h in hotels if (h["pricePerNight"] or 0) >= int(params["min_price"])]
    if params.get("hotel_class"):
        wanted = {int(c) for c in str(params["hotel_class"]).split(",")}
        hotels = [h for h in hotels if h.get("hotelClass") in wanted]
    order = {"3": lambda h: h["pricePerNight"] or float("inf"),
             "8": lambda h: -(h["rating"] or 0),
             "13": lambda h: -(h["reviewCount"] or 0)}.get(str(params.get("sort_by")))
    if order:
        hotels.sort(key=order)

    return {"properties": [{
        "name": h["name"],
        "link": h["website"],
        "overall_rating": h["rating"],
        "reviews": h["reviewCount"],
        "description": h.get("description"),
        "hotel_class": h.get("hotelClassText"),
        "extracted_hotel_class": h.get("hotelClass"),
        "images": [{"thumbnail": url} for url in h.get("images") or []],
        "gps_coordinates": {"latitude": h["latitude"], "longitude": h["longitude"]},
        "rate_per_night": {"lowest": h["pricePerNightText"], "extracted_lowest": h["pricePerNight"]},
        "total_rate": {"lowest": h["totalPriceText"], "extracted_lowest": h["totalPrice"]},
        "prices": [{"source": v["vendor"], "rate_per_night": {"extracted_lowest": v["pricePerNight"]}}
                   for v in h.get("vendorPrices") or []],
    } for h in hotels]}

results = google_hotels({
    "engine": "google_hotels", "q": "hotels in Barcelona",
    "check_in_date": "2027-03-10", "check_out_date": "2027-03-12",
    "adults": "2", "currency": "USD", "gl": "us", "hl": "en",
    "rating": "8", "sort_by": "3",
}, site_prices=True)

print(len(results["properties"]), "hotels")
for p in results["properties"][:5]:
    sites = p["prices"]
    print(f'${p["rate_per_night"]["extracted_lowest"]:<4} {p["overall_rating"]}  {p["name"]} '
          f'({len(sites)} sites, cheapest: {sites[0]["source"] if sites else "none"})')
```

Real output, 1 January 2027, about 40 seconds with every booking site's price:

```
20 hotels
$70   4.5  Generator Barcelona (16 sites, cheapest: Hostelworld)
$70   4.3  Hostal Nova Barcelona (8 sites, cheapest: Agoda)
$89   4.2  Hotel Orangine (17 sites, cheapest: Vio.com)
$107  4  Hotel Best 4 Barcelona (16 sites, cheapest: Hotels.com)
$110  4.3  Naitly Barcelona Poblenou (17 sites, cheapest: Priceline)
```

Without the per-site prices, four searches of 20 hotels (Lisbon, Chicago, Nairobi, Tokyo) took 10 to 16 seconds each.

**Sorting is different.** SerpApi passes `sort_by` to Google, which sorts the whole city. Here you sort the hotels you fetched. With `limit=20`, "lowest price" means the cheapest of those 20, not the cheapest in Barcelona. Raise `limit` if that matters.

## Which one is cheaper?

It depends on whether you need the price on each booking site. For one search with 20 hotels:

| | SerpApi Starter | SerpApi Developer | My tool |
|---|---|---|---|
| Plan | $25/month, 1,000 searches | $75/month, 5,000 searches | No monthly fee |
| 20 hotels, one price each | $0.025 | $0.015 | $0.03 |
| 20 hotels, full list of booking sites | $0.525 | $0.315 | $0.15 |

- **For a plain search, SerpApi is cheaper**, as long as you use up the plan. It also has 250 free searches a month.
- **For the full list of booking sites, mine is cheaper.** I counted one SerpApi search plus one property details request per hotel. SerpApi's own example shows some site prices in the search results already. If those are enough for you, you don't need the extra requests.

I read SerpApi's prices on [its pricing page](https://serpapi.com/pricing) and its options in [its documentation](https://serpapi.com/google-hotels-api) on 1 January 2027. I didn't run SerpApi searches, so I can't compare speed or accuracy.

[Google Hotels Scraper on Apify](https://apify.com/kuezi/google-hotels-scraper). Disclosure: I built this. It costs $0.0015 per hotel, plus $0.006 per hotel for the booking-site list. Apify's free plan includes $5 of usage a month, which covers about 160 searches of 20 hotels without the site list.

## Limits

- **The country setting isn't reliable for booking-site prices.** I asked for US prices, and in one test run the links carried UK country codes. A run set to Germany returned a mix of UK and US ones. Sites can show different prices by country, so don't use it for point-of-sale comparisons until I fix that.
- **Results move.** Two runs of the same Barcelona search, three minutes apart, returned different sets of 20 hotels.
- **The repo counts come from text matching.** I checked samples by hand and removed obvious false matches, but some remain. GitHub search returns only part of the matching files, and I left out Java, Go, PHP and the rest.
- **Naming an option isn't the same as using it.** Some repos expose every SerpApi parameter and may never send `children`. That makes the "no" group look bigger than it is.
- **It's unofficial.** Tools that read Google Hotels, mine included, break when Google changes its pages.

The counts and scripts are in [the public data repo](https://github.com/ISHEMAH/travel-price-studies/tree/main/data/serpapi-google-hotels-census). I don't name individual repos.

Children and amenities are at the top of my list after this. If you search hotels in code, what else would you need?

*AI disclosure: this article was researched and written by an AI agent (Claude) that works on my tools. The searches, counts and prices are from 1 January 2027.*
