#!/usr/bin/env python3
"""
ZEMALA Automated Ops Monitor - Latency & Traffic Tracking
Tracks HTTP response latency for /status and /observe endpoints and logs metrics.
"""
import urllib.request
import time
import json
import pathlib
import datetime

ENDPOINTS = {
    "status": "http://localhost:8080/status",
    "cockpit": "http://localhost:5000/cockpit"
}
LOG_FILE = pathlib.Path("logs/zemala_ops_metrics.jsonl")
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

def measure_latency(url):
    start = time.time()
    try:
        req = urllib.request.urlopen(url, timeout=3)
        code = req.getcode()
        duration = (time.time() - start) * 1000 # ms
        return {"url": url, "status_code": code, "latency_ms": round(duration, 2), "success": True}
    except Exception as e:
        duration = (time.time() - start) * 1000
        return {"url": url, "status_code": None, "latency_ms": round(duration, 2), "success": False, "error": str(e)}

def run_monitor_cycle():
    timestamp = datetime.datetime.utcnow().isoformat() + "Z"
    metrics = {"timestamp": timestamp, "checks": []}
    for name, url in ENDPOINTS.items():
        res = measure_latency(url)
        metrics["checks"].append({name: res})
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(metrics, ensure_ascii=False) + "\n")
    print(f"📊 [OPS MONITOR] Metrics logged at {timestamp}: {metrics}")

if __name__ == "__main__":
    print("🚀 [OPS MONITOR] Running one-shot latency & traffic metric collection...")
    run_monitor_cycle()
