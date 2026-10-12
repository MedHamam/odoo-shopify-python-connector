# Business Sync — Local Mock Prototype

Three **field-authoritative** directions, not fully bidirectional conflict resolution:

1. **Inventory: Odoo → Shopify**. Odoo quantity takes precedence for matching SKUs. Missing SKUs are reported, never automatically created.
2. **Paid orders: Shopify → Odoo**. Imports orders once by `order_id`. Existing orders are not overwritten; conflicting data produces a warning.
3. **Shipped fulfillment tracking: Odoo → Shopify**. Imports `fulfillment_id`, carrier and tracking number for known Shopify orders. Existing tracking is never overwritten silently.

## Run a fresh demo (Python 3.12+, no dependencies)

From the repository root:

```powershell
python setup_business_demo.py
python -m unittest discover -s tests -v
python business_sync.py
```

Expected first preview: **2 inventory updates**, **1 missing SKU**, **1 order to import**, **1 tracking update**.

Nothing is written to destination inventory/orders/tracking in preview mode. The generated report is `.business_demo_data/business_report.json`.

To apply **only to local synthetic JSON fixtures**:

```powershell
python business_sync.py --apply-mock
```

When prompted, enter `APPLY MOCK`. Run `python business_sync.py` again: expected zero updates and one missing SKU.

To reset the example, delete **only** `.business_demo_data/` and rerun `python setup_business_demo.py`. Existing demo files are never overwritten by setup.

## Scope and important limitations

This module runs on file-backed synthetic data. It does **not** call the mock HTTP APIs from the earlier inventory demo, nor the real Odoo and Shopify APIs; it does not implement production-grade atomic transactions across multiple files, background scheduling, stock reservations, webhook verification, order refunds, cancellations or retry queues.

Real deployment requires explicit Odoo version and API availability, Shopify GraphQL item/location mapping, fulfillment order IDs, API authentication, transactional persistence/idempotency, permissions, conflict strategy, logging and integration tests. Never use this prototype with live credentials.

All changes are developed on `feature/business-sync-mock` for review before merging to `main`.
