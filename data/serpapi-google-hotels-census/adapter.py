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
