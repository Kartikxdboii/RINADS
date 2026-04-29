"""
RINADS — Live Network Capture Engine
======================================

Captures REAL network packets using Scapy, aggregates them into flows,
extracts 78 CIC-IDS2017 features, normalizes them, and sends to the
RINADS API for real-time intrusion detection.

PREREQUISITES:
    1. Install Npcap: https://npcap.com (with WinPcap API-compatible mode)
    2. Run as Administrator (packet capture requires elevated privileges)

USAGE:
    # Start the API first:
    python -m uvicorn api.server:app --port 8000

    # Then run this script (as Admin):
    python scripts/live_capture.py

    # Optional: specify interface
    python scripts/live_capture.py --interface "Wi-Fi"
"""

import os
import sys
import time
import json
import threading
import argparse
import statistics
from collections import defaultdict
from datetime import datetime

# Fix Windows console encoding
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import numpy as np
import requests

try:
    from scapy.all import sniff, IP, TCP, UDP, ICMP, conf, get_if_list
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False
    print("[!] Scapy not installed. Install with: pip install scapy")
    print("    Also install Npcap from https://npcap.com")

# ============================================================
# CONFIGURATION
# ============================================================

API_BASE = "http://localhost:8000"
FEATURE_STATS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "processed", "feature_stats.json"
)

# Flow export settings
FLOW_TIMEOUT = 5          # Export flows after 5 seconds of inactivity
ACTIVE_TIMEOUT = 30       # Force-export flows older than 30 seconds
EXPORT_INTERVAL = 3       # Check for exportable flows every 3 seconds
MIN_PACKETS = 2           # Minimum packets for a valid flow
BATCH_SIZE = 50           # Send up to 50 flows per API call

# ============================================================
# TERMINAL COLORS
# ============================================================

class C:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


# ============================================================
# FLOW TRACKER
# ============================================================

class Flow:
    """
    Tracks a bidirectional network flow.

    A flow is identified by a 5-tuple: (src_ip, dst_ip, src_port, dst_port, protocol).
    We track the "forward" direction as the first packet direction seen.
    """

    def __init__(self, src_ip, dst_ip, src_port, dst_port, protocol):
        self.src_ip = src_ip
        self.dst_ip = dst_ip
        self.src_port = src_port
        self.dst_port = dst_port
        self.protocol = protocol

        self.start_time = time.time()
        self.last_time = self.start_time

        # Packet data per direction
        self.fwd_packets = []      # list of (timestamp, length, header_len, flags)
        self.bwd_packets = []

        # TCP flags seen
        self.fwd_flags = defaultdict(int)
        self.bwd_flags = defaultdict(int)
        self.all_flags = defaultdict(int)

        # TCP window sizes (from SYN)
        self.init_win_fwd = -1
        self.init_win_bwd = -1

        # Active/Idle tracking
        self.active_periods = []
        self.idle_periods = []
        self._last_active_start = self.start_time
        self._last_active_end = self.start_time
        self._idle_threshold = 1.0  # 1 second = idle

    def add_packet(self, timestamp, length, header_len, flags, is_forward, win_size=0):
        """Add a packet to this flow."""
        pkt_data = (timestamp, length, header_len, flags)

        if is_forward:
            self.fwd_packets.append(pkt_data)
            for f in flags:
                self.fwd_flags[f] += 1
            if self.init_win_fwd == -1 and win_size > 0:
                self.init_win_fwd = win_size
        else:
            self.bwd_packets.append(pkt_data)
            for f in flags:
                self.bwd_flags[f] += 1
            if self.init_win_bwd == -1 and win_size > 0:
                self.init_win_bwd = win_size

        for f in flags:
            self.all_flags[f] += 1

        # Active/Idle tracking
        gap = timestamp - self._last_active_end
        if gap > self._idle_threshold:
            active_dur = self._last_active_end - self._last_active_start
            if active_dur > 0:
                self.active_periods.append(active_dur * 1e6)  # microseconds
            self.idle_periods.append(gap * 1e6)
            self._last_active_start = timestamp

        self._last_active_end = timestamp
        self.last_time = timestamp

    @property
    def total_packets(self):
        return len(self.fwd_packets) + len(self.bwd_packets)

    @property
    def duration_us(self):
        """Flow duration in microseconds."""
        return (self.last_time - self.start_time) * 1e6

    def extract_features(self):
        """
        Compute all 78 CIC-IDS2017 features from accumulated packets.

        Returns a dict with feature names as keys, raw values as values.
        """
        dur = self.duration_us
        dur_s = dur / 1e6 if dur > 0 else 1e-6  # seconds, avoid div by zero

        fwd_lens = [p[1] for p in self.fwd_packets]
        bwd_lens = [p[1] for p in self.bwd_packets]
        all_lens = fwd_lens + bwd_lens

        fwd_headers = [p[2] for p in self.fwd_packets]
        bwd_headers = [p[2] for p in self.bwd_packets]

        # Inter-arrival times
        fwd_times = sorted([p[0] for p in self.fwd_packets])
        bwd_times = sorted([p[0] for p in self.bwd_packets])
        all_times = sorted(fwd_times + bwd_times)

        flow_iats = self._compute_iats(all_times)
        fwd_iats = self._compute_iats(fwd_times)
        bwd_iats = self._compute_iats(bwd_times)

        n_fwd = len(self.fwd_packets)
        n_bwd = len(self.bwd_packets)
        total_fwd_len = sum(fwd_lens) if fwd_lens else 0
        total_bwd_len = sum(bwd_lens) if bwd_lens else 0
        total_bytes = total_fwd_len + total_bwd_len
        total_pkts = n_fwd + n_bwd

        # Final active period
        last_active = self._last_active_end - self._last_active_start
        if last_active > 0:
            self.active_periods.append(last_active * 1e6)

        features = {
            # 1. Destination Port
            "Destination Port": self.dst_port,

            # 2. Flow Duration (microseconds)
            "Flow Duration": dur,

            # 3-4. Packet counts
            "Total Fwd Packets": n_fwd,
            "Total Backward Packets": n_bwd,

            # 5-6. Length totals
            "Total Length of Fwd Packets": total_fwd_len,
            "Total Length of Bwd Packets": total_bwd_len,

            # 7-10. Forward packet length stats
            "Fwd Packet Length Max": max(fwd_lens) if fwd_lens else 0,
            "Fwd Packet Length Min": min(fwd_lens) if fwd_lens else 0,
            "Fwd Packet Length Mean": self._mean(fwd_lens),
            "Fwd Packet Length Std": self._std(fwd_lens),

            # 11-14. Backward packet length stats
            "Bwd Packet Length Max": max(bwd_lens) if bwd_lens else 0,
            "Bwd Packet Length Min": min(bwd_lens) if bwd_lens else 0,
            "Bwd Packet Length Mean": self._mean(bwd_lens),
            "Bwd Packet Length Std": self._std(bwd_lens),

            # 15-16. Flow rates
            "Flow Bytes/s": total_bytes / dur_s,
            "Flow Packets/s": total_pkts / dur_s,

            # 17-20. Flow IAT
            "Flow IAT Mean": self._mean(flow_iats),
            "Flow IAT Std": self._std(flow_iats),
            "Flow IAT Max": max(flow_iats) if flow_iats else 0,
            "Flow IAT Min": min(flow_iats) if flow_iats else 0,

            # 21-25. Forward IAT
            "Fwd IAT Total": sum(fwd_iats) if fwd_iats else 0,
            "Fwd IAT Mean": self._mean(fwd_iats),
            "Fwd IAT Std": self._std(fwd_iats),
            "Fwd IAT Max": max(fwd_iats) if fwd_iats else 0,
            "Fwd IAT Min": min(fwd_iats) if fwd_iats else 0,

            # 26-30. Backward IAT
            "Bwd IAT Total": sum(bwd_iats) if bwd_iats else 0,
            "Bwd IAT Mean": self._mean(bwd_iats),
            "Bwd IAT Std": self._std(bwd_iats),
            "Bwd IAT Max": max(bwd_iats) if bwd_iats else 0,
            "Bwd IAT Min": min(bwd_iats) if bwd_iats else 0,

            # 31-34. PSH/URG flags
            "Fwd PSH Flags": min(self.fwd_flags.get("P", 0), 1),
            "Bwd PSH Flags": min(self.bwd_flags.get("P", 0), 1),
            "Fwd URG Flags": min(self.fwd_flags.get("U", 0), 1),
            "Bwd URG Flags": min(self.bwd_flags.get("U", 0), 1),

            # 35-36. Header lengths
            "Fwd Header Length": sum(fwd_headers),
            "Bwd Header Length": sum(bwd_headers),

            # 37-38. Directional rates
            "Fwd Packets/s": n_fwd / dur_s,
            "Bwd Packets/s": n_bwd / dur_s,

            # 39-43. All-packet length stats
            "Min Packet Length": min(all_lens) if all_lens else 0,
            "Max Packet Length": max(all_lens) if all_lens else 0,
            "Packet Length Mean": self._mean(all_lens),
            "Packet Length Std": self._std(all_lens),
            "Packet Length Variance": self._var(all_lens),

            # 44-51. TCP flags (binary: seen or not)
            "FIN Flag Count": min(self.all_flags.get("F", 0), 1),
            "SYN Flag Count": min(self.all_flags.get("S", 0), 1),
            "RST Flag Count": min(self.all_flags.get("R", 0), 1),
            "PSH Flag Count": min(self.all_flags.get("P", 0), 1),
            "ACK Flag Count": min(self.all_flags.get("A", 0), 1),
            "URG Flag Count": min(self.all_flags.get("U", 0), 1),
            "CWE Flag Count": min(self.all_flags.get("C", 0), 1),
            "ECE Flag Count": min(self.all_flags.get("E", 0), 1),

            # 52. Down/Up Ratio
            "Down/Up Ratio": n_bwd / n_fwd if n_fwd > 0 else 0,

            # 53-55. Averages
            "Average Packet Size": self._mean(all_lens),
            "Avg Fwd Segment Size": self._mean(fwd_lens),
            "Avg Bwd Segment Size": self._mean(bwd_lens),

            # 56. Fwd Header Length.1 (CIC duplicate)
            "Fwd Header Length.1": sum(fwd_headers),

            # 57-62. Bulk stats (typically all zeros)
            "Fwd Avg Bytes/Bulk": 0,
            "Fwd Avg Packets/Bulk": 0,
            "Fwd Avg Bulk Rate": 0,
            "Bwd Avg Bytes/Bulk": 0,
            "Bwd Avg Packets/Bulk": 0,
            "Bwd Avg Bulk Rate": 0,

            # 63-66. Subflow stats (same as totals for single subflow)
            "Subflow Fwd Packets": n_fwd,
            "Subflow Fwd Bytes": total_fwd_len,
            "Subflow Bwd Packets": n_bwd,
            "Subflow Bwd Bytes": total_bwd_len,

            # 67-68. Initial TCP window sizes
            "Init_Win_bytes_forward": self.init_win_fwd,
            "Init_Win_bytes_backward": self.init_win_bwd,

            # 69-70. Segment stats
            "act_data_pkt_fwd": sum(1 for l in fwd_lens if l > 0),
            "min_seg_size_forward": min(fwd_headers) if fwd_headers else 0,

            # 71-74. Active time stats
            "Active Mean": self._mean(self.active_periods),
            "Active Std": self._std(self.active_periods),
            "Active Max": max(self.active_periods) if self.active_periods else 0,
            "Active Min": min(self.active_periods) if self.active_periods else 0,

            # 75-78. Idle time stats
            "Idle Mean": self._mean(self.idle_periods),
            "Idle Std": self._std(self.idle_periods),
            "Idle Max": max(self.idle_periods) if self.idle_periods else 0,
            "Idle Min": min(self.idle_periods) if self.idle_periods else 0,
        }

        return features

    @staticmethod
    def _compute_iats(timestamps):
        """Compute inter-arrival times in microseconds."""
        if len(timestamps) < 2:
            return []
        return [(timestamps[i+1] - timestamps[i]) * 1e6 for i in range(len(timestamps)-1)]

    @staticmethod
    def _mean(vals):
        return statistics.mean(vals) if vals else 0.0

    @staticmethod
    def _std(vals):
        return statistics.pstdev(vals) if len(vals) > 1 else 0.0

    @staticmethod
    def _var(vals):
        return statistics.pvariance(vals) if len(vals) > 1 else 0.0


# ============================================================
# FLOW TABLE (manages all active flows)
# ============================================================

class FlowTable:
    def __init__(self):
        self.flows = {}   # flow_key -> Flow
        self.lock = threading.Lock()
        self.stats = {
            "packets_captured": 0,
            "flows_created": 0,
            "flows_exported": 0,
        }

    def _make_key(self, src_ip, dst_ip, src_port, dst_port, proto):
        """Create a bidirectional flow key."""
        forward = (src_ip, dst_ip, src_port, dst_port, proto)
        reverse = (dst_ip, src_ip, dst_port, src_port, proto)
        return min(forward, reverse)  # consistent ordering

    def process_packet(self, pkt):
        """Process a Scapy packet and add to appropriate flow."""
        if not pkt.haslayer(IP):
            return

        ip = pkt[IP]
        src_ip = ip.src
        dst_ip = ip.dst
        proto = ip.proto
        timestamp = float(pkt.time)
        pkt_len = len(pkt)

        src_port = dst_port = 0
        flags = ""
        header_len = ip.ihl * 4  # IP header
        win_size = 0

        if pkt.haslayer(TCP):
            tcp = pkt[TCP]
            src_port = tcp.sport
            dst_port = tcp.dport
            flags = str(tcp.flags)
            header_len += tcp.dataofs * 4 if tcp.dataofs else 20
            win_size = tcp.window
        elif pkt.haslayer(UDP):
            udp = pkt[UDP]
            src_port = udp.sport
            dst_port = udp.dport
            header_len += 8  # UDP header is 8 bytes

        key = self._make_key(src_ip, dst_ip, src_port, dst_port, proto)
        forward_key = (src_ip, dst_ip, src_port, dst_port, proto)

        with self.lock:
            self.stats["packets_captured"] += 1

            if key not in self.flows:
                # New flow — first packet defines forward direction
                self.flows[key] = Flow(src_ip, dst_ip, src_port, dst_port, proto)
                self.stats["flows_created"] += 1

            flow = self.flows[key]
            is_forward = (src_ip == flow.src_ip and src_port == flow.src_port)
            flow.add_packet(timestamp, pkt_len, header_len, flags, is_forward, win_size)

    def export_mature_flows(self):
        """Export flows that have timed out or exceeded active timeout."""
        now = time.time()
        exported = []

        with self.lock:
            to_remove = []
            for key, flow in self.flows.items():
                idle_time = now - flow.last_time
                age = now - flow.start_time

                if idle_time >= FLOW_TIMEOUT or age >= ACTIVE_TIMEOUT:
                    if flow.total_packets >= MIN_PACKETS:
                        exported.append(flow)
                        self.stats["flows_exported"] += 1
                    to_remove.append(key)

            for key in to_remove:
                del self.flows[key]

        return exported


# ============================================================
# FEATURE NORMALIZER
# ============================================================

class FeatureNormalizer:
    """Normalizes features using min/max values from training data."""

    def __init__(self, stats_path):
        with open(stats_path, "r") as f:
            stats = json.load(f)

        self.feature_columns = stats["feature_columns"]
        self.min_values = stats["min_values"]
        self.max_values = stats["max_values"]

    def normalize(self, features_dict):
        """
        Normalize a feature dict to [0, 1] using training min/max.
        Returns a list of 78 floats in feature_columns order.
        """
        result = []
        for col in self.feature_columns:
            raw = features_dict.get(col, 0.0)
            min_v = self.min_values[col]
            max_v = self.max_values[col]

            if max_v == min_v:
                normalized = 0.0
            else:
                normalized = (raw - min_v) / (max_v - min_v)

            # Clip to [0, 1]
            normalized = max(0.0, min(1.0, normalized))

            # Handle NaN/Inf
            if not np.isfinite(normalized):
                normalized = 0.0

            result.append(float(normalized))

        return result


# ============================================================
# LIVE CAPTURE ENGINE
# ============================================================

class LiveCaptureEngine:
    def __init__(self, interface=None):
        self.interface = interface
        self.flow_table = FlowTable()
        self.normalizer = FeatureNormalizer(FEATURE_STATS_PATH)
        self.running = False
        self._sniffer_thread = None
        self._export_thread = None

    def start(self):
        """Start the capture engine."""
        self.running = True

        # Start packet sniffer in background thread
        self._sniffer_thread = threading.Thread(target=self._sniff_loop, daemon=True)
        self._sniffer_thread.start()

        # Start flow exporter in background thread
        self._export_thread = threading.Thread(target=self._export_loop, daemon=True)
        self._export_thread.start()

    def stop(self):
        self.running = False

    def _sniff_loop(self):
        """Continuously sniff packets."""
        print(f"  {C.GREEN}Sniffer started on interface: {self.interface or 'default'}{C.RESET}")
        try:
            sniff(
                iface=self.interface,
                prn=self.flow_table.process_packet,
                store=False,
                stop_filter=lambda _: not self.running,
            )
        except Exception as e:
            print(f"  {C.RED}Sniffer error: {e}{C.RESET}")
            self.running = False

    def _export_loop(self):
        """Periodically export mature flows and send to API."""
        while self.running:
            time.sleep(EXPORT_INTERVAL)

            flows = self.flow_table.export_mature_flows()
            if not flows:
                continue

            # Extract and normalize features
            batch = []
            flow_info = []
            for flow in flows:
                try:
                    raw_features = flow.extract_features()
                    normalized = self.normalizer.normalize(raw_features)
                    batch.append(normalized)
                    flow_info.append({
                        "src": f"{flow.src_ip}:{flow.src_port}",
                        "dst": f"{flow.dst_ip}:{flow.dst_port}",
                        "pkts": flow.total_packets,
                        "dur_ms": flow.duration_us / 1000,
                    })
                except Exception as e:
                    print(f"  {C.YELLOW}Feature extraction error: {e}{C.RESET}")

            if not batch:
                continue

            # Send to API
            self._send_to_api(batch, flow_info)

    def _send_to_api(self, batch, flow_info):
        """Send a batch of flows to the RINADS API."""
        payload = {"flows": [{"features": f} for f in batch]}

        try:
            t = time.time()
            r = requests.post(f"{API_BASE}/detect/batch", json=payload, timeout=30)
            elapsed_ms = (time.time() - t) * 1000

            if r.status_code != 200:
                print(f"  {C.RED}API error {r.status_code}{C.RESET}")
                return

            data = r.json()
            self._print_results(data, flow_info, elapsed_ms)

            # Push to simulation endpoint for dashboard
            try:
                requests.post(f"{API_BASE}/simulate/result", json={
                    "scenario": "Live Capture",
                    "total_flows": data["total_flows"],
                    "attacks_detected": data["attacks_detected"],
                    "processing_time_ms": round(elapsed_ms, 1),
                    "results": data["results"],
                }, timeout=5)
            except Exception:
                pass

        except requests.ConnectionError:
            print(f"  {C.RED}Cannot connect to API at {API_BASE}{C.RESET}")
        except Exception as e:
            print(f"  {C.RED}API error: {e}{C.RESET}")

    def _print_results(self, data, flow_info, elapsed_ms):
        """Print detection results for a batch."""
        ts = datetime.now().strftime("%H:%M:%S")
        n = data["total_flows"]
        attacks = data["attacks_detected"]

        if attacks > 0:
            print(f"\n  {C.RED}{C.BOLD}[{ts}] {attacks} ATTACK(S) DETECTED in {n} flows ({elapsed_ms:.0f}ms){C.RESET}")
        else:
            print(f"\n  {C.GREEN}[{ts}] {n} flows analyzed - all NORMAL ({elapsed_ms:.0f}ms){C.RESET}")

        for i, result in enumerate(data["results"]):
            if i >= 10:  # Limit output
                remaining = n - 10
                if remaining > 0:
                    print(f"  {C.DIM}  ... and {remaining} more flows{C.RESET}")
                break

            info = flow_info[i] if i < len(flow_info) else {}
            src = info.get("src", "?")
            dst = info.get("dst", "?")
            pkts = info.get("pkts", 0)

            if result["is_attack"]:
                icon = "!!"
                color = C.RED
                verdict = f"ATTACK [{result['attack_type']}]"
            else:
                icon = "ok"
                color = C.GREEN
                verdict = "NORMAL"

            conf = result["confidence"]
            scores = result["scores"]
            print(f"  {color}  [{icon}] {src} -> {dst} ({pkts}pkts) | {verdict} | conf={conf:.3f} | IF={scores.get('isolation_forest',0):.2f} LSTM={scores.get('lstm',0):.2f} GNN={scores.get('gnn',0):.2f} RF={scores.get('random_forest',0):.2f}{C.RESET}")

    def print_status(self):
        """Print current capture status."""
        s = self.flow_table.stats
        active = len(self.flow_table.flows)
        print(f"  {C.CYAN}Packets: {s['packets_captured']:,} | Active flows: {active} | Exported: {s['flows_exported']:,}{C.RESET}")


# ============================================================
# MAIN
# ============================================================

def list_interfaces():
    """List available network interfaces."""
    if not SCAPY_AVAILABLE:
        print("Scapy not available")
        return

    print(f"\n  {C.BOLD}Available Network Interfaces:{C.RESET}")
    for iface in get_if_list():
        print(f"    - {iface}")
    print()


def main():
    parser = argparse.ArgumentParser(description="RINADS Live Network Capture")
    parser.add_argument("--interface", "-i", type=str, default=None,
                        help="Network interface to sniff on (e.g., 'Wi-Fi')")
    parser.add_argument("--list", "-l", action="store_true",
                        help="List available network interfaces")
    args = parser.parse_args()

    if args.list:
        list_interfaces()
        return

    if not SCAPY_AVAILABLE:
        print("Cannot run without Scapy. Install with: pip install scapy")
        sys.exit(1)

    # Header
    print(f"\n{C.CYAN}{C.BOLD}")
    print("=" * 60)
    print("  RINADS Live Network Capture")
    print("  Real-time packet analysis with 4-model pipeline")
    print("=" * 60)
    print(f"{C.RESET}")

    # Check API
    print(f"  {C.DIM}Checking API connection...{C.RESET}")
    try:
        r = requests.get(f"{API_BASE}/health", timeout=5)
        d = r.json()
        if d.get("models_loaded"):
            print(f"  {C.GREEN}API is running, all models loaded{C.RESET}")
        else:
            print(f"  {C.YELLOW}API is loading models, please wait...{C.RESET}")
    except requests.ConnectionError:
        print(f"  {C.RED}Cannot connect to API at {API_BASE}{C.RESET}")
        print(f"  {C.DIM}Start it with: python -m uvicorn api.server:app --port 8000{C.RESET}")
        sys.exit(1)

    # Clear previous simulation data
    try:
        requests.post(f"{API_BASE}/simulate/clear", timeout=5)
    except Exception:
        pass

    # Start capture
    engine = LiveCaptureEngine(interface=args.interface)
    engine.start()

    print(f"\n  {C.GREEN}{C.BOLD}Capturing packets... Press Ctrl+C to stop{C.RESET}")
    print(f"  {C.DIM}Flows are exported every {EXPORT_INTERVAL}s and sent to RINADS pipeline{C.RESET}")
    print(f"  {C.DIM}Run attack scripts in another terminal to see detections!{C.RESET}\n")

    try:
        while engine.running:
            time.sleep(10)
            engine.print_status()
    except KeyboardInterrupt:
        print(f"\n\n  {C.YELLOW}Stopping capture...{C.RESET}")
        engine.stop()

    # Final stats
    s = engine.flow_table.stats
    print(f"\n  {C.BOLD}Capture Summary:{C.RESET}")
    print(f"    Packets captured:  {s['packets_captured']:,}")
    print(f"    Flows created:     {s['flows_created']:,}")
    print(f"    Flows exported:    {s['flows_exported']:,}")
    print()


if __name__ == "__main__":
    main()
