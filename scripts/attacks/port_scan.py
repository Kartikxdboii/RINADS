"""
RINADS Attack Script — Port Scanner
=====================================

Scans a range of ports on a target using SYN packets, simulating
network reconnaissance. The live_capture.py sniffer will detect
these as PortScan flows.

USAGE (as Admin):
    python scripts/attacks/port_scan.py <target_ip>
    python scripts/attacks/port_scan.py 192.168.43.1 --start 1 --end 1024

WARNING: Only use on YOUR OWN isolated network (phone hotspot).
"""

import os
import sys
import time
import argparse
import random

# Fix Windows encoding
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

try:
    from scapy.all import IP, TCP, sr1, send, conf
    conf.verb = 0  # Suppress Scapy output
except ImportError:
    print("[!] Scapy not installed. Run: pip install scapy")
    sys.exit(1)

C_RED = "\033[91m"
C_YELLOW = "\033[93m"
C_GREEN = "\033[92m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Common ports to scan (fast scan mode)
COMMON_PORTS = [
    21, 22, 23, 25, 53, 80, 110, 111, 135, 139,
    143, 443, 445, 993, 995, 1723, 3306, 3389,
    5900, 8080, 8443, 8888
]


def port_scan(target, start_port=1, end_port=1024, mode="syn"):
    """
    Scan ports on target.

    Args:
        target: Target IP address
        start_port: Start of port range
        end_port: End of port range
        mode: "syn" (SYN scan) or "common" (common ports only)
    """
    print(f"\n{C_YELLOW}{C_BOLD}")
    print("=" * 50)
    print("  RINADS Attack: Port Scan")
    print("=" * 50)
    print(f"{C_RESET}")

    if mode == "common":
        ports = COMMON_PORTS
        print(f"  {C_CYAN}Mode:    Common ports ({len(ports)} ports){C_RESET}")
    else:
        ports = list(range(start_port, end_port + 1))
        print(f"  {C_CYAN}Mode:    Sequential scan{C_RESET}")

    print(f"  {C_CYAN}Target:  {target}{C_RESET}")
    print(f"  {C_CYAN}Ports:   {ports[0]}-{ports[-1]} ({len(ports)} total){C_RESET}")
    print(f"  {C_DIM}Sending SYN probes to each port...{C_RESET}")
    print()

    start = time.time()
    open_ports = []
    closed_ports = 0
    sent = 0

    for port in ports:
        src_port = random.randint(40000, 65535)
        pkt = IP(dst=target) / TCP(sport=src_port, dport=port, flags="S")

        try:
            send(pkt, verbose=False)
            sent += 1
        except Exception as e:
            if sent == 0:
                print(f"  {C_RED}Error: {e}{C_RESET}")
                print(f"  {C_DIM}Make sure you're running as Administrator{C_RESET}")
                return

        # Small delay to look like a real scan
        time.sleep(0.01)

        # Progress
        if sent % 100 == 0:
            elapsed = time.time() - start
            print(f"  {C_DIM}  Scanned {sent}/{len(ports)} ports ({elapsed:.1f}s){C_RESET}")

    elapsed = time.time() - start

    print(f"\n  {C_GREEN}{C_BOLD}Port scan complete!{C_RESET}")
    print(f"  {C_CYAN}  Ports scanned: {sent}{C_RESET}")
    print(f"  {C_CYAN}  Duration:      {elapsed:.1f}s{C_RESET}")
    print(f"  {C_CYAN}  Scan rate:     {sent/elapsed:.0f} ports/s{C_RESET}")
    print(f"\n  {C_DIM}Check live_capture.py terminal for PortScan detection alerts{C_RESET}\n")


def main():
    parser = argparse.ArgumentParser(description="RINADS Port Scanner Attack")
    parser.add_argument("target", help="Target IP address (e.g., 192.168.43.1)")
    parser.add_argument("--start", "-s", type=int, default=1, help="Start port (default: 1)")
    parser.add_argument("--end", "-e", type=int, default=1024, help="End port (default: 1024)")
    parser.add_argument("--common", action="store_true", help="Scan common ports only (22 ports)")
    args = parser.parse_args()

    mode = "common" if args.common else "syn"
    port_scan(args.target, args.start, args.end, mode)


if __name__ == "__main__":
    main()
