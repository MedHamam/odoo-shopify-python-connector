"""Pure, mock-only planning logic for the three Business Sync directions."""
from copy import deepcopy


def _index(items, key, label):
    if not isinstance(items, list):
        raise ValueError(f"{label} must be a list")
    by_id = {}
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get(key), str) or not item[key]:
            raise ValueError(f"Invalid entry in {label}: missing {key}")
        identifier = item[key]
        if identifier in by_id:
            raise ValueError(f"Duplicate {key} in {label}: {identifier}")
        by_id[identifier] = item
    return by_id


def build_plan(state):
    """Compare mock source and destination snapshots. No side effects."""
    for name in ("odoo_inventory", "shopify_inventory"):
        inv = state[name]
        if not isinstance(inv, dict):
            raise ValueError(f"{name} must be an object")
        for sku, qty in inv.items():
            if not isinstance(sku, str) or not sku or type(qty) is not int or qty < 0:
                raise ValueError(f"Bad inventory value in {name}: {sku}")

    odoo_inv, shop_inv = state["odoo_inventory"], state["shopify_inventory"]
    shop_orders = _index(state["shopify_orders"], "order_id", "shopify_orders")
    odoo_orders = _index(state["odoo_orders"], "order_id", "odoo_orders")
    odoo_tracking = _index(state["odoo_fulfillments"], "fulfillment_id", "odoo_fulfillments")
    shop_tracking = _index(state["shopify_fulfillments"], "fulfillment_id", "shopify_fulfillments")

    plan = {
        "inventory_updates": [], "inventory_missing": [],
        "orders_to_import": [], "fulfillments_to_update": [],
        "warnings": []
    }

    for sku, desired in odoo_inv.items():
        current = shop_inv.get(sku)
        if current is None:
            plan["inventory_missing"].append({"sku": sku, "odoo_quantity": desired})
        elif current != desired:
            plan["inventory_updates"].append({
                "sku": sku, "old_quantity": current, "new_quantity": desired
            })

    for order_id, order in shop_orders.items():
        if order.get("status") != "paid":
            plan["warnings"].append(f"{order_id}: not a paid order; skipped")
            continue
        if not isinstance(order.get("lines"), list) or not order["lines"]:
            raise ValueError(f"{order_id}: lines must be a nonempty list")
        for line in order["lines"]:
            if (not isinstance(line, dict) or not isinstance(line.get("sku"), str)
                    or not line["sku"] or type(line.get("quantity")) is not int
                    or line["quantity"] <= 0):
                raise ValueError(f"{order_id}: bad order line")
        if order_id in odoo_orders:
            if order != odoo_orders[order_id]:
                plan["warnings"].append(f"{order_id}: differing existing Odoo order; review")
            continue
        plan["orders_to_import"].append(deepcopy(order))

    for fulfillment_id, fulfillment in odoo_tracking.items():
        order_id = fulfillment.get("order_id")
        if (not isinstance(order_id, str) or order_id not in shop_orders
                or fulfillment.get("status") != "shipped"):
            plan["warnings"].append(f"{fulfillment_id}: invalid or unshipped fulfillment; skipped")
            continue
        if (not isinstance(fulfillment.get("carrier"), str) or not fulfillment["carrier"]
                or not isinstance(fulfillment.get("tracking_number"), str)
                or not fulfillment["tracking_number"]):
            raise ValueError(f"{fulfillment_id}: invalid tracking data")
        if fulfillment_id in shop_tracking:
            if fulfillment != shop_tracking[fulfillment_id]:
                plan["warnings"].append(f"{fulfillment_id}: conflicting tracking; review")
            continue
        plan["fulfillments_to_update"].append(deepcopy(fulfillment))

    plan["summary"] = {
        "inventory_updates": len(plan["inventory_updates"]),
        "inventory_missing": len(plan["inventory_missing"]),
        "orders_to_import": len(plan["orders_to_import"]),
        "tracking_updates": len(plan["fulfillments_to_update"]),
        "warnings": len(plan["warnings"]),
    }
    return plan
