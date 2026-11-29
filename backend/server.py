import json
import os
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', '8000'))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_ROOT = os.path.abspath(os.path.join(BASE_DIR, '..', 'frontend'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

FEEDBACK_FILE = os.path.join(DATA_DIR, 'feedback.jsonl')
ORDERS_FILE = os.path.join(DATA_DIR, 'orders.jsonl')

MENU_ITEMS = [
    {"id": 1, "name": "Backbencher Latte", "price": 220, "category": "coffee", "desc": "Espresso, milk and absolutely no plans for the 8 AM lecture."},
    {"id": 2, "name": "Proxy Espresso", "price": 140, "category": "coffee", "desc": "One shot. Full attendance."},
    {"id": 3, "name": "Bunk Cold Brew", "price": 210, "category": "cold", "desc": "For lectures you weren't planning on attending anyway."},
    {"id": 4, "name": "Assignment Extension", "price": 240, "category": "coffee", "desc": "Mocha, chocolate and emotional support."},
    {"id": 5, "name": "Last Bench Croissant", "price": 180, "category": "bakery", "desc": "Flaky, buttery and best enjoyed during someone else's presentation."},
    {"id": 6, "name": "Detention Brownie", "price": 160, "category": "dessert", "desc": "Rich enough to make you forget your GPA."},
    {"id": 7, "name": "Roll Call Rolls", "price": 150, "category": "breakfast", "desc": "Cinnamon rolls, present and accounted for."},
    {"id": 8, "name": "Iced Bunk-uccino", "price": 230, "category": "cold", "desc": "Cold, creamy and completely irresponsible."},
    {"id": 9, "name": "Campus Toast", "price": 130, "category": "breakfast", "desc": "Avocado toast for the student budget."},
]

SEED_ITEM_STATS = {
    "Backbencher Latte": {"units": 142, "is_coffee": True},
    "Proxy Espresso": {"units": 98, "is_coffee": True},
    "Bunk Cold Brew": {"units": 116, "is_coffee": True},
    "Assignment Extension": {"units": 89, "is_coffee": True},
    "Last Bench Croissant": {"units": 74, "is_coffee": False},
    "Detention Brownie": {"units": 53, "is_coffee": False},
    "Roll Call Rolls": {"units": 41, "is_coffee": False},
    "Iced Bunk-uccino": {"units": 67, "is_coffee": True},
    "Campus Toast": {"units": 38, "is_coffee": False},
}

SEED_DAILY_SALES = [
    {"day": "Mon", "orders": 48, "items_sold": 76, "revenue": 14820},
    {"day": "Tue", "orders": 64, "items_sold": 102, "revenue": 19940},
    {"day": "Wed", "orders": 59, "items_sold": 94, "revenue": 18310},
    {"day": "Thu", "orders": 72, "items_sold": 118, "revenue": 23150},
    {"day": "Fri", "orders": 95, "items_sold": 156, "revenue": 30840},
    {"day": "Sat", "orders": 84, "items_sold": 134, "revenue": 26420},
    {"day": "Sun", "orders": 24, "items_sold": 38, "revenue": 7380},
]


def _build_admin_analytics():
    price_map = {m["name"]: m["price"] for m in MENU_ITEMS}
    coffee_names = {m["name"] for m in MENU_ITEMS if m["category"] in ("coffee", "cold")}

    item_totals = {}
    for name, info in SEED_ITEM_STATS.items():
        units = info["units"]
        price = price_map.get(name, 180)
        item_totals[name] = {
            "name": name,
            "units_sold": units,
            "revenue": units * price,
            "is_coffee": name in coffee_names,
        }

    daily = [dict(d) for d in SEED_DAILY_SALES]
    day_index = {d["day"]: d for d in daily}

    live_orders = _read_jsonl(ORDERS_FILE)
    for order in live_orders:
        order_items_count = 0
        order_rev = int(order.get("subtotal", 0))
        for it in order.get("items", []):
            name = it.get("name", "Backbencher Latte")
            qty = int(it.get("qty", 1))
            price = int(it.get("price", price_map.get(name, 200)))
            order_items_count += qty
            if name not in item_totals:
                item_totals[name] = {"name": name, "units_sold": 0, "revenue": 0, "is_coffee": name in coffee_names}
            item_totals[name]["units_sold"] += qty
            item_totals[name]["revenue"] += qty * price

        day_name = datetime.now(timezone.utc).strftime("%a")
        if day_name in day_index:
            day_index[day_name]["orders"] += 1
            day_index[day_name]["items_sold"] += order_items_count
            day_index[day_name]["revenue"] += order_rev

    top_items = sorted(item_totals.values(), key=lambda x: x["units_sold"], reverse=True)
    total_items_sold = sum(i["units_sold"] for i in top_items)
    coffees_sold = sum(i["units_sold"] for i in top_items if i["is_coffee"])
    total_revenue = sum(i["revenue"] for i in top_items)
    total_orders = sum(d["orders"] for d in daily)
    avg_order_value = round(total_revenue / total_orders) if total_orders else 0

    best_item = top_items[0]
    best_day = max(daily, key=lambda d: d["revenue"])
    coffee_pct = round((coffees_sold / total_items_sold) * 100) if total_items_sold else 0

    weekday_days = [d for d in daily if d["day"] in ("Mon", "Tue", "Wed", "Thu", "Fri")]
    weekend_days = [d for d in daily if d["day"] in ("Sat", "Sun")]
    weekday_rev = sum(d["revenue"] for d in weekday_days)
    weekend_rev = sum(d["revenue"] for d in weekend_days)
    weekday_orders = sum(d["orders"] for d in weekday_days)
    weekend_orders = sum(d["orders"] for d in weekend_days)

    weekday_vs_weekend = [
        {
            "label": "Weekdays (Mon–Fri)",
            "orders": weekday_orders,
            "revenue": weekday_rev,
            "avg_daily_revenue": round(weekday_rev / 5),
        },
        {
            "label": "Weekends (Sat–Sun)",
            "orders": weekend_orders,
            "revenue": weekend_rev,
            "avg_daily_revenue": round(weekend_rev / 2),
        },
    ]

    busiest_periods = [
        {"period": "8–11 AM (Pre-Lecture)", "orders": 168, "share_pct": 38},
        {"period": "11 AM–3 PM (Midday Bunk)", "orders": 112, "share_pct": 25},
        {"period": "3–7 PM (Post-Class)", "orders": 104, "share_pct": 23},
        {"period": "7–11 PM (Late Study)", "orders": 62, "share_pct": 14},
    ]

    insights = [
        f"{best_item['name']} is the #1 bestseller with {best_item['units_sold']} cups sold (₹{best_item['revenue']:,} in revenue).",
        f"{best_day['day']} is our peak day (₹{best_day['revenue']:,} across {best_day['orders']} orders), while Weekdays drive {round((weekday_rev / total_revenue) * 100) if total_revenue else 0}% of total revenue (₹{weekday_rev:,}).",
        f"Morning Pre-Lecture (8–11 AM) is our busiest window (38% of orders), and beverages drive {coffee_pct}% of total volume ({coffees_sold} of {total_items_sold} items).",
    ]
    recommendation = (
        "Launch a '8 AM Bunk Combo' (Backbencher Latte + Last Bench Croissant for ₹349, saving ₹51) "
        "during the 8–11 AM peak on Mon–Thu to lift bakery attach rates and boost mid-week average order value by ~18%."
    )
    investor_pitch = {
        "headline": "Backbenchers Café — The Campus Third-Place Brand",
        "problem": "Campus cafeterias are sterile and overpriced; upscale cafés ignore student budgets and late-night study culture.",
        "solution": "A high-margin, brand-led specialty café built around college identity, fast mobile/QR ordering, and AI-assisted service.",
        "traction": f"₹{total_revenue:,} weekly run-rate • {total_orders} orders • {coffees_sold} coffees sold • ₹{avg_order_value} avg ticket.",
        "model": "70%+ gross margin on espresso/cold brew, boosted by high-attach pastry combos and campus merchandise.",
        "ask": "Seeking ₹25 Lakhs seed for 2 additional campus-gate kiosks with a projected 11-month payback period.",
    }

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_items_sold": total_items_sold,
        "coffees_sold": coffees_sold,
        "avg_order_value": avg_order_value,
        "top_items": top_items,
        "sales_by_day": daily,
        "weekday_vs_weekend": weekday_vs_weekend,
        "busiest_periods": busiest_periods,
        "insights": insights,
        "recommendation": recommendation,
        "investor_pitch": investor_pitch,
        "recent_orders": list(reversed(live_orders[-10:])),
    }


def _append_jsonl(filepath, record):
    with open(filepath, 'a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False) + '\n')


def _read_jsonl(filepath):
    if not os.path.isfile(filepath):
        return []
    records = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


class SimpleHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200, content_type='application/json'):
        self.send_response(status)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def _read_json_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(content_length).decode('utf-8') if content_length > 0 else '{}'
        return json.loads(raw)

    def _serve_file(self, file_path, content_type):
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            self._set_headers(200, content_type)
            self.wfile.write(data)
        except Exception as e:
            self.send_error(500, f'Error serving file: {e}')

    def _guess_mime(self, path):
        ext = os.path.splitext(path)[1].lower()
        return {
            '.html': 'text/html; charset=utf-8',
            '.htm': 'text/html; charset=utf-8',
            '.js': 'application/javascript',
            '.css': 'text/css',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.svg': 'image/svg+xml',
            '.json': 'application/json',
        }.get(ext, 'application/octet-stream')

    def do_OPTIONS(self):
        self._set_headers(204)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/health':
            self._set_headers(200)
            self.wfile.write(json.dumps({
                'status': 'ok',
                'service': 'Backbenchers Café API',
                'llm_backend': os.getenv('LLM_BACKEND', 'ollama'),
                'llm_model': os.getenv('LLM_MODEL', 'gemma3:1b'),
            }).encode('utf-8'))
            return
        if parsed.path == '/api/menu':
            self._set_headers(200)
            self.wfile.write(json.dumps({'items': MENU_ITEMS}).encode('utf-8'))
            return
        if parsed.path == '/api/orders':
            self._set_headers(200)
            self.wfile.write(json.dumps({'orders': _read_jsonl(ORDERS_FILE)}).encode('utf-8'))
            return
        if parsed.path == '/api/feedback':
            self._set_headers(200)
            self.wfile.write(json.dumps({'feedback': _read_jsonl(FEEDBACK_FILE)}).encode('utf-8'))
            return
        if parsed.path == '/api/admin/analytics':
            self._set_headers(200)
            self.wfile.write(json.dumps(_build_admin_analytics()).encode('utf-8'))
            return
        if parsed.path.startswith('/docs') or parsed.path.startswith('/redoc'):
            self._set_headers(200)
            self.wfile.write(json.dumps({
                'service': 'Backbenchers Café Backend',
                'endpoints': {
                    'GET /health': 'Health & LLM status',
                    'GET /api/menu': 'Café menu items',
                    'GET /api/orders': 'List placed orders',
                    'POST /orders': 'Place a café order',
                    'GET /api/feedback': 'List submitted feedback',
                    'POST /feedback': 'Submit contact/feedback message',
                    'POST /llm': 'Chat with local Backbenchers AI Barista',
                }
            }, indent=2).encode('utf-8'))
            return

        rel_path = parsed.path.lstrip('/') or 'index.html'
        safe_path = os.path.normpath(os.path.join(STATIC_ROOT, rel_path))
        if not safe_path.startswith(STATIC_ROOT):
            self.send_error(403, 'Forbidden')
            return
        if os.path.isdir(safe_path):
            safe_path = os.path.join(safe_path, 'index.html')
        if not os.path.isfile(safe_path):
            safe_path = os.path.join(STATIC_ROOT, 'index.html')
        mime = self._guess_mime(safe_path)
        self._serve_file(safe_path, mime)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/feedback':
            try:
                data = self._read_json_body()
                name = (data.get('name') or '').strip()
                email = (data.get('email') or '').strip()
                message = (data.get('message') or '').strip()
                if not name or not email or not message:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({'detail': 'Name, email, and message are required.'}).encode('utf-8'))
                    return
                record = {
                    'id': str(uuid.uuid4())[:8],
                    'name': name,
                    'email': email,
                    'phone': (data.get('phone') or '').strip(),
                    'message': message,
                    'created_at': datetime.now(timezone.utc).isoformat(),
                }
                _append_jsonl(FEEDBACK_FILE, record)
                print('Feedback received:', record)
                self._set_headers(201)
                self.wfile.write(json.dumps({'detail': 'Feedback received', 'id': record['id']}).encode('utf-8'))
            except json.JSONDecodeError:
                self._set_headers(400)
                self.wfile.write(json.dumps({'detail': 'Invalid JSON'}).encode('utf-8'))
        elif parsed.path == '/orders':
            try:
                data = self._read_json_body()
                items = data.get('items') or []
                if not isinstance(items, list) or len(items) == 0:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({'detail': 'Order must include at least one item.'}).encode('utf-8'))
                    return
                subtotal = sum(int(i.get('price', 0)) * int(i.get('qty', 1)) for i in items)
                order = {
                    'order_id': 'BB-' + str(uuid.uuid4())[:6].upper(),
                    'items': items,
                    'subtotal': subtotal,
                    'seat': data.get('seat', 'Back Corner'),
                    'status': 'preparing',
                    'eta_minutes': 8,
                    'created_at': datetime.now(timezone.utc).isoformat(),
                }
                _append_jsonl(ORDERS_FILE, order)
                print('Order placed:', order)
                self._set_headers(201)
                self.wfile.write(json.dumps(order).encode('utf-8'))
            except (json.JSONDecodeError, ValueError, TypeError):
                self._set_headers(400)
                self.wfile.write(json.dumps({'detail': 'Invalid order payload'}).encode('utf-8'))
        elif parsed.path == '/api/admin/login':
            try:
                data = self._read_json_body()
                user_id = (data.get('username') or '').strip()
                password = (data.get('password') or '').strip()
                if user_id == 'Manav' and password == 'Manav':
                    self._set_headers(200)
                    self.wfile.write(json.dumps({'authenticated': True, 'user': 'Manav'}).encode('utf-8'))
                else:
                    self._set_headers(401)
                    self.wfile.write(json.dumps({'authenticated': False, 'detail': 'Invalid User ID or Password'}).encode('utf-8'))
            except json.JSONDecodeError:
                self._set_headers(400)
                self.wfile.write(json.dumps({'detail': 'Invalid JSON'}).encode('utf-8'))
        elif parsed.path == '/llm':
            try:
                data = self._read_json_body()
                prompt = data.get('prompt', '')
                history = data.get('history') or []
                from llm.model import generate
                result = generate(prompt, history=history)
                self._set_headers(200)
                self.wfile.write(json.dumps(result).encode('utf-8'))
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({'detail': str(e)}).encode('utf-8'))
        else:
            self.send_error(404, 'Not Found')


def run():
    server_address = (HOST, PORT)
    httpd = HTTPServer(server_address, SimpleHandler)
    print(f'Starting Backbenchers Café server on {HOST}:{PORT}')
    httpd.serve_forever()


if __name__ == '__main__':
    run()
