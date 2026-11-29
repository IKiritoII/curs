import json
import mimetypes
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import db

STATIC_DIR = Path(__file__).with_name("static")


class TicketRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        # Тихий лог у консоль без зайвого шуму
        return

    def _send_json(self, payload: dict | list, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def _serve_static(self, rel_path: str) -> None:
        clean_path = "index.html" if rel_path in ("", "/") else rel_path.lstrip("/")
        target = (STATIC_DIR / clean_path).resolve()
        if not target.is_file() or STATIC_DIR.resolve() not in target.parents:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return

        mime, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        try:
            if parsed.path == "/api/filters":
                self._send_json(db.get_filter_options())
            elif parsed.path == "/api/poster":
                items = db.get_poster(
                    date_from=params.get("date_from", [""])[0],
                    date_to=params.get("date_to", [""])[0],
                    city=params.get("city", [""])[0],
                    genre=params.get("genre", [""])[0],
                )
                self._send_json(items)
            elif parsed.path == "/api/venue-map":
                event_id = int(params.get("event_id", ["1"])[0])
                self._send_json(db.get_venue_map(event_id))
            elif parsed.path == "/api/customers":
                self._send_json(db.get_customers())
            elif parsed.path == "/api/orders":
                self._send_json(db.get_orders())
            elif parsed.path == "/api/barcodes":
                self._send_json(db.get_sample_barcodes())
            else:
                self._serve_static(parsed.path)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Внутрішня помилка сервера: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)

        try:
            body = self._read_json_body()
            if parsed.path == "/api/orders":
                result = db.create_order(
                    ticket_ids=[int(x) for x in body.get("ticket_ids", [])],
                    payment_status=body.get("payment_status", "оплачено"),
                    customer_id=int(body["customer_id"]) if body.get("customer_id") else None,
                    new_customer=body.get("new_customer"),
                )
                self._send_json(result, HTTPStatus.CREATED)
            elif parsed.path == "/api/orders/status":
                result = db.update_order_status(
                    order_id=int(body["order_id"]),
                    new_payment_status=body.get("payment_status", ""),
                )
                self._send_json(result)
            elif parsed.path == "/api/checkin":
                result = db.check_and_redeem_ticket(
                    raw_code=body.get("barcode", ""),
                    redeem=bool(body.get("redeem", True)),
                )
                self._send_json(result)
            else:
                self._send_json({"error": "Невідомий API-маршрут"}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Помилка обробки запиту: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)


def main() -> None:
    db.init_db()
    host = "127.0.0.1"
    port = 8000
    server = ThreadingHTTPServer((host, port), TicketRequestHandler)
    url = f"http://{host}:{port}"
    print(f"Сервер запущено: {url}")
    print("Для зупинки натисніть Ctrl+C")

    if "--no-browser" not in sys.argv:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер зупинено.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
