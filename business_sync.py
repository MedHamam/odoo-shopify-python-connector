"""Local-only business sync: inventory Odoo→Shopify, orders Shopify→Odoo,
tracking Odoo→Shopify. No real API access or credentials.
"""
import argparse
import json
import tempfile
from copy import deepcopy
from pathlib import Path
from business_core import build_plan

BASE_DIR = Path(__file__).resolve().parent
FIELDS = ("odoo_inventory", "shopify_inventory", "odoo_orders",
          "shopify_orders", "odoo_fulfillments", "shopify_fulfillments")


def load_state(folder):
    state = {}
    for name in FIELDS:
        with (folder / f"{name}.json").open(encoding="utf-8") as handle:
            state[name] = json.load(handle)
    return state


def write_json_atomic(path, data):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
            dir=path.parent, prefix=".tmp_business_", suffix=".json",
            delete=False) as temp:
        json.dump(data, temp, indent=2)
        temp.write("\n")
        temp_path = Path(temp.name)
    temp_path.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=str(BASE_DIR / ".business_demo_data"))
    parser.add_argument("--apply-mock", action="store_true",
                        help="Apply to local JSON demo data only, with confirmation")
    args = parser.parse_args()
    directory = Path(args.data_dir).resolve()
    state = load_state(directory)
    plan = build_plan(state)
    print("=== BUSINESS SYNC (LOCAL MOCK ONLY) ===")
    print("Inventory: Odoo -> Shopify")
    print("Orders: Shopify -> Odoo")
    print("Tracking: Odoo -> Shopify")
    print(json.dumps(plan["summary"], indent=2))
    for warning in plan["warnings"]:
        print("WARNING:", warning)
    write_json_atomic(directory / "business_report.json", plan)
    print("Report:", directory / "business_report.json")

    if not args.apply_mock:
        print("DRY RUN: no updates written")
        return

    if input("Type APPLY MOCK to modify local demo JSON only: ") != "APPLY MOCK":
        print("Cancelled; no changes.")
        return

    updated = deepcopy(state)
    for item in plan["inventory_updates"]:
        updated["shopify_inventory"][item["sku"]] = item["new_quantity"]
    updated["odoo_orders"].extend(plan["orders_to_import"])
    updated["shopify_fulfillments"].extend(plan["fulfillments_to_update"])

    # Only local mock destinations may be written.
    for field in ("shopify_inventory", "odoo_orders", "shopify_fulfillments"):
        if updated[field] != state[field]:
            write_json_atomic(directory / f"{field}.json", updated[field])
    print("LOCAL MOCK updates saved. Run again to verify idempotency.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)
