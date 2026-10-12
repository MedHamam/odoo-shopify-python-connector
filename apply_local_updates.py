import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE_DIR = Path(__file__).resolve().parent
API_URL = "http://127.0.0.1:8766"

with open(BASE_DIR / "sync_report.json", encoding="utf-8") as f:
    report = json.load(f)
updates = report["updates"]
print("=== SHOPIFY LOCAL MOCK SYNC ===")
if not updates:
    print("All products are synchronized.")
    raise SystemExit(0)
print(f"Updates pending: {len(updates)}")
for item in updates:
    print(f"{item['sku']}: {item['old_quantity']} -> {item['new_quantity']}")
confirmation = input("\nType APPLY to update LOCAL mock inventory: ")
if confirmation != "APPLY":
    print("Cancelled. No updates sent.")
    raise SystemExit(0)

try:
    with urlopen(API_URL + "/inventory", timeout=5) as response:
        current_inventory = json.load(response)
except (URLError, HTTPError, TimeoutError) as error:
    print(f"Cannot read Shopify Mock API: {error}")
    raise SystemExit(1)

for item in updates:
    sku = item["sku"]
    if current_inventory.get(sku) != item["old_quantity"]:
        print(f"SKIPPED {sku}: Inventory has changed.")
        continue
    payload = json.dumps({"sku": sku, "quantity": item["new_quantity"]}).encode("utf-8")
    request = Request(API_URL + "/inventory/update", data=payload,
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=5) as response:
            result = json.load(response)
        print(f"UPDATED {sku}: {result['old_quantity']} -> {result['new_quantity']}")
    except (URLError, HTTPError, TimeoutError) as error:
        print(f"FAILED {sku}: {error}")
print("=== LOCAL SYNC FINISHED ===")
