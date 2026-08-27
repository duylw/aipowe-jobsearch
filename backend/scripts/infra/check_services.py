#!/usr/bin/env python3
"""
AI Job Aggregator - Infrastructure Multi-DB Health Check Script
Verifies TCP connectivity and service responsiveness for PostgreSQL, Apache Solr, MongoDB, and Redis.
"""

import os
import sys
import time
import socket
import urllib.request
import json

POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5433"))
SOLR_PORT = int(os.getenv("SOLR_PORT", "8983"))
MONGO_PORT = int(os.getenv("MONGO_PORT", "27017"))
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

SERVICES = {
    "PostgreSQL 16": ("127.0.0.1", POSTGRES_PORT),
    "Apache Solr 9.x": ("127.0.0.1", SOLR_PORT),
    "MongoDB 7.x": ("127.0.0.1", MONGO_PORT),
    "Redis 7.x": ("127.0.0.1", REDIS_PORT)
}

def check_tcp_port(name: str, host: str, port: int, retries: int = 5, delay: float = 2.0) -> bool:
    print(f"[*] Checking TCP connection to {name} ({host}:{port})...", end="", flush=True)
    for attempt in range(1, retries + 1):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3.0)
        result = sock.connect_ex((host, port))
        sock.close()
        if result == 0:
            print(f" [PASS] (Port {port} is OPEN)")
            return True
        if attempt < retries:
            time.sleep(delay)
    print(f" [FAIL] (Could not connect after {retries} attempts)")
    return False

def check_solr_core_ping(host: str = "127.0.0.1", port: int = 8983, core: str = "job_listings") -> bool:
    url = f"http://{host}:{port}/solr/{core}/admin/ping?wt=json"
    print(f"[*] Checking Solr Core '{core}' Ping API ({url})...", end="", flush=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "JobAggregatorHealthCheck/1.0"})
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                if data.get("status") == "OK":
                    print(" [PASS] (Solr Core is OK & ready for search)")
                    return True
    except Exception as e:
        print(f" [FAIL] ({e})")
        return False
    return False

def main() -> int:
    print("=" * 70)
    print(" AI Job Aggregator - Infrastructure Stack Verification")
    print("=" * 70)
    
    all_passed = True
    for name, (host, port) in SERVICES.items():
        if not check_tcp_port(name, host, port):
            all_passed = False
            
    print("-" * 70)
    if not check_solr_core_ping():
        all_passed = False
        
    print("=" * 70)
    if all_passed:
        print(">>> ALL 4 MULTI-DB SERVICES ARE HEALTHY AND READY! <<<")
        return 0
    else:
        print(">>> ONE OR MORE SERVICES FAILED THE HEALTH CHECK! <<<")
        return 1

if __name__ == "__main__":
    sys.exit(main())
