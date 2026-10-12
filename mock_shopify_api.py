import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INVENTORY_FILE = BASE_DIR / "shopify_inventory.json"


class ShopifyMockAPI(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        response = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_GET(self):
        if self.path != "/inventory":
            self.send_error(404)
            return
        try:
            with open(INVENTORY_FILE, encoding="utf-8") as f:
                self.send_json(200, json.load(f))
        except (OSError, json.JSONDecodeError):
            self.send_json(500, {"error": "Inventory read failed"})

    def do_POST(self):
        if self.path != "/inventory/update":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 4096:
                self.send_json(400, {"error": "Invalid body size"})
                return
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                self.send_json(400, {"error": "Invalid JSON object"})
                return
            sku, quantity = data.get("sku"), data.get("quantity")
            if not isinstance(sku, str) or not sku:
                self.send_json(400, {"error": "Invalid SKU"})
                return
            if type(quantity) is not int or quantity < 0:
                self.send_json(400, {"error": "Invalid quantity"})
                return
            with open(INVENTORY_FILE, encoding="utf-8") as f:
                inventory = json.load(f)
            if sku not in inventory:
                self.send_json(404, {"error": "SKU not found"})
                return
            old_quantity = inventory[sku]
            inventory[sku] = quantity
            tmp = INVENTORY_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(inventory, indent=4), encoding="utf-8")
            tmp.replace(INVENTORY_FILE)
            self.send_json(200, {"status": "updated", "sku": sku,
                                 "old_quantity": old_quantity, "new_quantity": quantity})
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Invalid request"})
        except OSError:
            self.send_json(500, {"error": "Inventory update failed"})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8766), ShopifyMockAPI)
    print("Shopify Mock API running")
    print("GET  http://127.0.0.1:8766/inventory")
    print("POST http://127.0.0.1:8766/inventory/update")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
