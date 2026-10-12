# Odoo ↔ Shopify Python Connector (Local Mock Demo)

Python proof of concept showing **inventory comparison** between Odoo-like and Shopify-like local HTTP mock APIs.

> **Prototype only:** No connection to actual Odoo or Shopify stores, and not production-ready.

## Included

- SKU inventory comparisons and missing-item detection
- HTTP-based local mock APIs (127.0.0.1:8765 and 127.0.0.1:8766)
- JSON reports and read-only dry-run mode
- Optional explicitly confirmed POST updates to **local mock data only**
- Named mock configuration profiles
- Sample inventory data and setup script
- Python standard library; no extra packages or Docker

## Quick start (Windows / PowerShell, Python 3.12+)

Run these commands **from the cloned/downloaded project folder**. Use three terminals:

Terminal 1:
```powershell
python setup_demo.py
python mock_odoo_api.py
```

Terminal 2:
```powershell
python mock_shopify_api.py
```

Terminal 3:
```powershell
python connector.py demo_store_1
```

Expected result on fresh demo inventory:
```text
UPDATE SKU-001: 10 -> 15
OK SKU-002: 8
UPDATE SKU-003: 25 -> 20
MISSING SKU-004
```

The connector produces `connector_report.json` with 4 checked, 2 updates needed, 1 synchronized and 1 missing.

### Optional local update test

With both mock API servers running:
```powershell
python inventory_demo.py
python apply_local_updates.py
```

Enter `APPLY` when prompted. This writes **only to the local mock** `shopify_inventory.json` and requires the `sync_report.json` produced by `inventory_demo.py`. It does **not** use `connector_report.json`. To reset, stop the servers, move or delete the local working inventory and profile files, then rerun `python setup_demo.py`; setup deliberately doesn't overwrite existing working files.

## Source layout

- `connector.py`: profile-based inventory comparison (dry-run only)
- `setup_demo.py`: copies sample data to local working files
- `mock_odoo_api.py`: local source inventory endpoint
- `mock_shopify_api.py`: local destination inventory endpoint and mock POST update
- `inventory_demo.py`: standalone read-only comparison
- `apply_local_updates.py`: confirmed local-only mock updates
- `examples/`: synthetic store profile and inventories
- `.gitignore`: excludes local inventory files, secrets and generated reports

## Limitations and safety

The mock JSON APIs are **not the real Odoo/Shopify API data models**. Shopify GraphQL inventory item and location IDs, real credentials, orders, fulfillment, retries, background scheduling, production multi-store tenancy, logging and monitoring are not implemented.

Both servers listen on `127.0.0.1` only. The optional mock POST handler is unauthenticated; never expose it publicly. Never commit real access tokens, company data or customer details. Use synthetic data only.

## License

No license is granted; all rights reserved unless the repository owner adds a license.
