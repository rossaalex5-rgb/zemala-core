from flask import Flask, jsonify, send_file
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

LOG_FILE = "z_logs.json"
DASHBOARD_FILE = "dashboard.html"

@app.route('/')
def index():
    if os.path.exists(DASHBOARD_FILE):
        return send_file(DASHBOARD_FILE)
    return "Fehler: dashboard.html nicht gefunden!", 404

@app.route('/status.json')
def get_status():
    if not os.path.exists(LOG_FILE):
        return jsonify({"total_tasks": 0, "success_first_try": 0, "success_retry": 0, "failed": 0, "avg_latency_ms": 0})
    try:
        with open(LOG_FILE, 'r') as f:
            logs = json.load(f)
        total = len(logs)
        s1 = sum(1 for l in logs if l.get('status') == 'success' and l.get('attempt') == 1)
        sr = sum(1 for l in logs if l.get('status') == 'success' and l.get('attempt', 0) > 1)
        fail = sum(1 for l in logs if l.get('status') == 'failed')
        lats = [l['latency_ms'] for l in logs if l.get('latency_ms')]
        avg_lat = int(sum(lats) / len(lats)) if lats else 0
        return jsonify({"total_tasks": total, "success_first_try": s1, "success_retry": sr, "failed": fail, "avg_latency_ms": avg_lat})
    except:
        return jsonify({"error": "Datenfehler"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

