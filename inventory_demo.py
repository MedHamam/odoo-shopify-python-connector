import json
from pathlib import Path
from urllib.request import urlopen

BASE_DIR = Path(__file__).resolve().parent

with urlopen("http://127.0.0.1:8765/inventory", timeout=5) as response:
    odoo_inventory = json.load(response)
with urlopen("http://127.0.0.1:8766/inventory", timeout=5) as response:
    shopify_inventory = json.load(response)

print("=== ODOO -> SHOPIFY INVENTORY SYNC ===")
print("MODE: DRY RUN (No real updates)\n")

updates, unchanged, missing = 0, 0, 0
for sku, odoo_qty in odoo_inventory.items():
    current = shopify_inventory.get(sku)
    if current is None:
        print(f"SKIP {sku}: Not found in Shopify")
        missing += 1
    elif odoo_qty != current:
        print(f"UPDATE NEEDED {sku}: Shopify {current} -> {odoo_qty}")
        updates += 1
    else:
        print(f"OK {sku}: Already synchronized")
        unchanged += 1
print("\n=== SYNC SUMMARY ===")
print(f"Products checked: {len(odoo_inventory)}")
print(f"Updates needed: {updates}")
print(f"Already synchronized: {unchanged}")
print(f"Missing in Shopify: {missing}")
print("=== DEMO COMPLETED ===")

report = {
    "mode": "dry_run", "source": "Odoo", "destination": "Shopify",
    "summary": {"products_checked": len(odoo_inventory),
                "updates_needed": updates, "already_synchronized": unchanged,
                "missing_in_shopify": missing},
    "updates": [], "missing_products": [],
}
for sku, qty in odoo_inventory.items():
    current = shopify_inventory.get(sku)
    if current is None:
        report["missing_products"].append({"sku": sku, "odoo_quantity": qty})
    elif current != qty:
        report["updates"].append({"sku": sku, "old_quantity": current, "new_quantity": qty})
with open(BASE_DIR / "sync_report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=4)
print("Report saved: sync_report.json")
