import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from urllib.error import URLError

BASE_DIR = Path(__file__).resolve().parent


def load_config(profile_name):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", profile_name):
        raise ValueError("Invalid profile name.")

    profile_file = BASE_DIR / "profiles" / f"{profile_name}.json"
    with open(profile_file, encoding="utf-8") as f:
        config = json.load(f)

    if config.get("profile") != profile_name:
        raise ValueError("Profile name mismatch.")
    if config.get("mode") != "mock" or config.get("dry_run") is not True:
        raise ValueError("Only mock mode with dry_run=true is supported.")

    expected = {
        "odoo": ("127.0.0.1", 8765, "/inventory"),
        "shopify": ("127.0.0.1", 8766, "/inventory"),
    }
    for system, (host, port, path) in expected.items():
        url = config[system]["inventory_url"]
        parsed = urlsplit(url)
        if (parsed.scheme != "http" or parsed.netloc != f"{host}:{port}"
                or parsed.path != path or parsed.query or parsed.fragment):
            raise ValueError(f"Invalid mock URL: {system}")
    return config


def fetch_inventory(url):
    with urlopen(url, timeout=5) as response:
        data = json.load(response)
    if not isinstance(data, dict):
        raise ValueError("Inventory must be a JSON object.")
    for sku, qty in data.items():
        if not isinstance(sku, str) or not sku or type(qty) is not int or qty < 0:
            raise ValueError(f"Invalid inventory data: {sku}")
    return data


def main():
    if len(sys.argv) != 2:
        raise ValueError("Usage: python connector.py PROFILE_NAME")
    config = load_config(sys.argv[1])
    print("=== ODOO SHOPIFY CONNECTOR ===")
    print(f"Profile: {config['profile']}")
    print("Mode: MOCK / DRY RUN\n")

    odoo = fetch_inventory(config["odoo"]["inventory_url"])
    shopify = fetch_inventory(config["shopify"]["inventory_url"])
    updates, missing, synchronized = [], [], 0

    for sku, quantity in odoo.items():
        current = shopify.get(sku)
        if current is None:
            missing.append({"sku": sku, "quantity": quantity})
            print(f"MISSING {sku}")
        elif current != quantity:
            updates.append({"sku": sku, "old_quantity": current, "new_quantity": quantity})
            print(f"UPDATE {sku}: {current} -> {quantity}")
        else:
            synchronized += 1
            print(f"OK {sku}: {quantity}")

    report = {
        "profile": config["profile"],
        "mode": "dry_run",
        "summary": {
            "checked": len(odoo),
            "updates_needed": len(updates),
            "synchronized": synchronized,
            "missing": len(missing),
        },
        "updates": updates,
        "missing_products": missing,
    }
    with open(BASE_DIR / "connector_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
    print("\n=== SUMMARY ===")
    print(json.dumps(report["summary"], indent=4))
    print("Report saved: connector_report.json")


if __name__ == "__main__":
    try:
        main()
    except (OSError, URLError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)
