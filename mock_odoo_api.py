import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class OdooMockAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/inventory":
            self.send_error(404, "Not Found")
            return
        try:
            with open(BASE_DIR / "odoo_inventory.json", encoding="utf-8") as f:
                inventory = json.load(f)
            response = json.dumps(inventory).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)
        except (OSError, json.JSONDecodeError):
            self.send_error(500, "Inventory data error")


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8765), OdooMockAPI)
    print("Mock Odoo API is running")
    print("http://127.0.0.1:8765/inventory")
    print("Press CTRL+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
