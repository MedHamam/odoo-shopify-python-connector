"""Prepare synthetic Business Sync fixtures without overwriting local files."""
import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE / "examples" / "business"
FILES = (
    "odoo_inventory.json",
    "shopify_inventory.json",
    "odoo_orders.json",
    "shopify_orders.json",
    "odoo_fulfillments.json",
    "shopify_fulfillments.json",
)


def setup(target):
    target = Path(target).resolve()
    for name in FILES:
        source = EXAMPLES / name
        with source.open(encoding="utf-8") as file:
            json.load(file)  # fail before copying anything malformed
    for name in FILES:
        path = target / name
        if path.exists():
            print(f"SKIPPED: {path.name} exists")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(EXAMPLES / name, path)
        print(f"CREATED: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default=str(HERE / ".business_demo_data"))
    setup(parser.parse_args().target)
