#!/usr/bin/env python3
"""
ZEMALA Automated Load Testing Script
Simulates concurrent requests to /status and /observe endpoints to verify performance and throughput under load.
"""
import urllib.request
import urllib.error
import concurrent.futures
import time
import json

TARGETS = [
    "http://localhost:8080/status",
    "http://localhost:5000/cockpit"
]
CONCURRENT_USERS = 10
REQUESTS_PER_USER = 5

def hit_endpoint(url):
    start = time.time()
    try:
        req = urllib.request.urlopen(url, timeout=3)
        duration = (time.time() - start) * 1000
        return {"url": url, "status": req.getcode(), "latency_ms": round(duration, 2), "success": True}
    except Exception as e:
        duration = (time.time() - start) * 1000
        return {"url": url, "status": None, "latency_ms": round(duration, 2), "success": False, "error": str(e)}

def run_load_test():
    print(f"🔥 [LOAD TEST] Starting load test with {CONCURRENT_USERS} concurrent users, {REQUESTS_PER_USER} requests each...")
    total_requests = CONCURRENT_USERS * REQUESTS_PER_USER * len(TARGETS)
    start_time = time.time()
    
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENT_USERS) as executor:
        futures = []
        for _ in range(REQUESTS_PER_USER):
            for url in TARGETS:
                for _ in range(CONCURRENT_USERS):
                    futures.append(executor.submit(hit_endpoint, url))
        
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
            
    total_time = time.time() - start_time
    success_count = sum(1 for r in results if r["success"])
    fail_count = total_requests - success_count
    avg_latency = sum(r["latency_ms"] for r in results) / len(results) if results else 0
    
    report = {
        "total_requests": total_requests,
        "successful_requests": success_count,
        "failed_requests": fail_count,
        "total_duration_seconds": round(total_time, 2),
        "average_latency_ms": round(avg_latency, 2),
        "throughput_req_sec": round(total_requests / total_time, 2) if total_time > 0 else 0
    }
    print("📈 [LOAD TEST REPORT]:")
    print(json.dumps(report, indent=2))
    return report

if __name__ == "__main__":
    run_load_test()
