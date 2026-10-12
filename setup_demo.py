import argparse
import json
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FILES = {
    "demo_store_1.json": "profiles/demo_store_1.json",
    "odoo_inventory.json": "odoo_inventory.json",
    "shopify_inventory.json": "shopify_inventory.json",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default=".", help="Destination folder")
    target = Path(parser.parse_args().target).resolve()
    print("=== ODOO SHOPIFY DEMO SETUP ===")

    for filename in FILES:
        with open(BASE_DIR / "examples" / filename, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError(f"Invalid example: {filename}")
        if filename == "demo_store_1.json":
            if data.get("mode") != "mock" or data.get("dry_run") is not True:
                raise ValueError("Only mock dry-run demo allowed")

    for filename, destination in FILES.items():
        source = BASE_DIR / "examples" / filename
        output = target / destination
        if output.exists():
            print(f"SKIPPED: {destination} already exists")
            continue
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, output)
        print(f"CREATED: {destination}")
    print("=== SETUP COMPLETED ===")


if __name__ == "__main__":
    main()
