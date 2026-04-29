"""
RINADS Attack Script — Normal Traffic Generator
=================================================

Generates normal-looking HTTP/DNS traffic to provide a baseline
of benign flows for the live capture demo. This helps show the
contrast between normal and attack traffic.

USAGE:
    python scripts/attacks/normal_traffic.py
    python scripts/attacks/normal_traffic.py --duration 60

NOTE: This script does NOT require admin privileges.
"""

import os
import sys
import time
import socket
import argparse
import random
import urllib.request

# Fix Windows encoding
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

C_GREEN = "\033[92m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Safe domains to make requests to (public, lightweight)
SAFE_URLS = [
    "http://example.com",
    "http://httpbin.org/get",
    "http://httpbin.org/ip",
    "http://httpbin.org/headers",
    "http://info.cern.ch",
    "http://neverssl.com",
]

# DNS servers to query
DNS_SERVERS = ["8.8.8.8", "1.1.1.1"]
DNS_DOMAINS = [
    b"\x07example\x03com\x00",
    b"\x06google\x03com\x00",
    b"\x09microsoft\x03com\x00",
    b"\x06github\x03com\x00",
]


def generate_dns_query(domain_bytes):
    """Build a simple DNS A-record query."""
    txn_id = random.randint(0, 65535).to_bytes(2, "big")
    flags = b"\x01\x00"         # Standard query
    counts = b"\x00\x01\x00\x00\x00\x00\x00\x00"  # 1 question
    qtype = b"\x00\x01"        # A record
    qclass = b"\x00\x01"       # IN
    return txn_id + flags + counts + domain_bytes + qtype + qclass


def do_dns_query():
    """Send a real DNS query."""
    server = random.choice(DNS_SERVERS)
    domain = random.choice(DNS_DOMAINS)
    query = generate_dns_query(domain)

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(2)
        s.sendto(query, (server, 53))
        data, _ = s.recvfrom(512)
        s.close()
        return True
    except Exception:
        return False


def do_http_request():
    """Make a simple HTTP GET request."""
    url = random.choice(SAFE_URLS)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "RINADS-Normal-Traffic/1.0"})
        resp = urllib.request.urlopen(req, timeout=5)
        _ = resp.read(1024)
        resp.close()
        return True
    except Exception:
        return False


def normal_traffic(duration=30, rate=1.0):
    """
    Generate normal network traffic for a specified duration.

    Args:
        duration: How long to generate traffic (seconds)
        rate: Average delay between requests (seconds)
    """
    print(f"\n{C_GREEN}{C_BOLD}")
    print("=" * 50)
    print("  RINADS: Normal Traffic Generator")
    print("=" * 50)
    print(f"{C_RESET}")

    print(f"  {C_CYAN}Duration: {duration}s{C_RESET}")
    print(f"  {C_CYAN}Rate:     ~{1/rate:.1f} requests/s{C_RESET}")
    print(f"  {C_DIM}Generating HTTP and DNS baseline traffic...{C_RESET}")
    print()

    start = time.time()
    http_count = 0
    dns_count = 0
    errors = 0

    while (time.time() - start) < duration:
        # Alternate between HTTP and DNS
        if random.random() < 0.5:
            if do_http_request():
                http_count += 1
                print(f"  {C_GREEN}  [HTTP] GET {random.choice(SAFE_URLS)}{C_RESET}")
            else:
                errors += 1
        else:
            if do_dns_query():
                dns_count += 1
                print(f"  {C_CYAN}  [DNS]  query to {random.choice(DNS_SERVERS)}{C_RESET}")
            else:
                errors += 1

        # Random delay (jittered)
        time.sleep(rate * (0.5 + random.random()))

    elapsed = time.time() - start

    print(f"\n  {C_GREEN}{C_BOLD}Normal traffic generation complete!{C_RESET}")
    print(f"  {C_CYAN}  HTTP requests: {http_count}{C_RESET}")
    print(f"  {C_CYAN}  DNS queries:   {dns_count}{C_RESET}")
    print(f"  {C_CYAN}  Duration:      {elapsed:.1f}s{C_RESET}")
    print(f"\n  {C_DIM}These flows should appear as NORMAL in the sniffer{C_RESET}\n")


def main():
    parser = argparse.ArgumentParser(description="RINADS Normal Traffic Generator")
    parser.add_argument("--duration", "-d", type=int, default=30,
                        help="Duration in seconds (default: 30)")
    parser.add_argument("--rate", "-r", type=float, default=1.0,
                        help="Average delay between requests (default: 1.0s)")
    args = parser.parse_args()

    normal_traffic(args.duration, args.rate)


if __name__ == "__main__":
    main()
