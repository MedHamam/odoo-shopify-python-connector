import json
import unittest
from copy import deepcopy
from pathlib import Path
from business_core import build_plan

BASE = Path(__file__).resolve().parents[1] / "examples" / "business"
FIELDS = ("odoo_inventory", "shopify_inventory", "odoo_orders",
          "shopify_orders", "odoo_fulfillments", "shopify_fulfillments")


def fixtures():
    return {name: json.loads((BASE / (name + ".json")).read_text(encoding="utf-8"))
            for name in FIELDS}


class BusinessSyncTests(unittest.TestCase):
    def test_three_directions(self):
        plan = build_plan(fixtures())
        self.assertEqual(plan["summary"], {
            "inventory_updates": 2, "inventory_missing": 1,
            "orders_to_import": 1, "tracking_updates": 1, "warnings": 0
        })
        self.assertEqual(plan["orders_to_import"][0]["order_id"], "SHP-1002")

    def test_idempotent_after_apply(self):
        state = fixtures()
        plan = build_plan(state)
        for item in plan["inventory_updates"]:
            state["shopify_inventory"][item["sku"]] = item["new_quantity"]
        state["odoo_orders"].extend(plan["orders_to_import"])
        state["shopify_fulfillments"].extend(plan["fulfillments_to_update"])
        self.assertEqual(build_plan(state)["summary"], {
            "inventory_updates": 0, "inventory_missing": 1,
            "orders_to_import": 0, "tracking_updates": 0, "warnings": 0
        })

    def test_refuse_conflicting_tracking(self):
        state = fixtures()
        state["shopify_fulfillments"].append(
            dict(state["odoo_fulfillments"][0], tracking_number="OTHER"))
        plan = build_plan(state)
        self.assertEqual(plan["summary"]["tracking_updates"], 0)
        self.assertEqual(plan["summary"]["warnings"], 1)

    def test_unpaid_order_is_not_imported(self):
        state = fixtures()
        state["shopify_orders"][1]["status"] = "pending"
        plan = build_plan(state)
        self.assertEqual(plan["summary"]["orders_to_import"], 0)

    def test_invalid_stock_rejected(self):
        state = fixtures()
        state["odoo_inventory"]["SKU-001"] = -5
        with self.assertRaises(ValueError):
            build_plan(state)

    def test_duplicate_order_id_rejected(self):
        state = fixtures()
        state["shopify_orders"].append(deepcopy(state["shopify_orders"][0]))
        with self.assertRaises(ValueError):
            build_plan(state)


if __name__ == "__main__":
    unittest.main()
