import json
import os
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from http.server import HTTPServer
from server import SimpleHandler


def _start_test_server():
    httpd = HTTPServer(('127.0.0.1', 0), SimpleHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def test_health_and_menu():
    httpd, port = _start_test_server()
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/health') as r:
            assert r.status == 200
            data = json.loads(r.read().decode())
            assert data['status'] == 'ok'

        with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/menu') as r:
            assert r.status == 200
            menu = json.loads(r.read().decode())
            assert len(menu['items']) >= 9
    finally:
        httpd.shutdown()


def test_feedback_and_orders():
    httpd, port = _start_test_server()
    try:
        req = urllib.request.Request(
            f'http://127.0.0.1:{port}/feedback',
            data=json.dumps({'name': 'Test', 'email': 'test@example.com', 'message': 'Great latte!'}).encode(),
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        with urllib.request.urlopen(req) as r:
            assert r.status == 201
            assert json.loads(r.read().decode())['detail'] == 'Feedback received'

        oreq = urllib.request.Request(
            f'http://127.0.0.1:{port}/orders',
            data=json.dumps({'items': [{'name': 'Backbencher Latte', 'price': 220, 'qty': 2}], 'seat': 'Back Corner'}).encode(),
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        with urllib.request.urlopen(oreq) as r:
            assert r.status == 201
            order = json.loads(r.read().decode())
            assert order['subtotal'] == 440
            assert order['order_id'].startswith('BB-')
    finally:
        httpd.shutdown()
