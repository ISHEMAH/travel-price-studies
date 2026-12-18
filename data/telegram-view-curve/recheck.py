import json, subprocess
from datetime import datetime
from apify_client import ApifyClient
tok = subprocess.run("apify auth token 2>/dev/null | tail -1", shell=True, capture_output=True, text=True).stdout.strip()
c = ApifyClient(tok)
CH = ["rian_ru","meduzalive","bbcrussian","cointelegraph","whale_alert_io","AJENews_Official","binance_announcements"]
run = c.actor("kuezi/telegram-channel-scraper").call(run_input={"channels": CH, "maxMessagesPerChannel": 120}, logger=None)
items = list(c.dataset(run.default_dataset_id).iterate_items())
json.dump(items, open("posts-recheck.json", "w"))
print(run.id, run.status, len(items))
