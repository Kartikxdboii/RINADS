"""
RINADS — Real Attack Simulation Script (Professor Demo)
=========================================================

Sends REAL CIC-IDS2017 test flows through the 4-model detection pipeline
and shows live detection results in the terminal.

USAGE:
    1. Start the API first:
       python -m uvicorn api.server:app --port 8000

    2. Run this script:
       python scripts/simulate_attacks.py

    3. (Optional) Open dashboard at http://localhost:5173 to see live updates
"""

import os
import sys
import time
import json

# Fix Windows console encoding for emoji/unicode output
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import requests
import numpy as np
import pandas as pd

API_BASE = "http://localhost:8000"
SPLITS_DIR = r"d:\RINADS\data\splits"
LABEL_MAPPING_PATH = r"d:\RINADS\data\processed\label_mapping.json"

# Load label mapping
with open(LABEL_MAPPING_PATH, "r") as f:
    LABEL_MAPPING = json.load(f)

REVERSE_LABELS = {v: k for k, v in LABEL_MAPPING.items()}

# 78 feature columns (exclude Label and label_encoded)
LABEL_COLS = ["Label", "label_encoded", "label_binary"]


# ============================================================
# Terminal styling helpers
# ============================================================

class Colors:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def bar(value, width=20, fill_char="█", empty_char="░"):
    filled = int(value * width)
    return fill_char * filled + empty_char * (width - filled)


def print_header():
    print(f"\n{Colors.CYAN}{Colors.BOLD}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║          RINADS ATTACK SIMULATION — Professor Demo          ║")
    print("║        Real CIC-IDS2017 Data • 4-Model Pipeline             ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"{Colors.RESET}")


def print_scenario_header(num, title, description, count):
    print(f"\n{Colors.BOLD}{'━' * 62}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.YELLOW}  SCENARIO {num}: {title}{Colors.RESET}")
    print(f"  {Colors.DIM}{description}{Colors.RESET}")
    print(f"  {Colors.DIM}Sending {count} real network flows...{Colors.RESET}")
    print(f"{Colors.BOLD}{'━' * 62}{Colors.RESET}\n")


def print_model_scores(scores):
    models = [
        ("Isolation Forest", "isolation_forest", Colors.RED),
        ("LSTM + Attention", "lstm", Colors.YELLOW),
        ("GNN (GAT)       ", "gnn", Colors.GREEN),
        ("Random Forest   ", "random_forest", Colors.BLUE),
    ]
    for name, key, color in models:
        val = scores.get(key, 0)
        b = bar(val, 15)
        print(f"     {color}{name}: {b} {val:.3f}{Colors.RESET}")
    pipeline_val = scores.get("pipeline", 0)
    pipeline_b = bar(pipeline_val, 15)
    pipeline_color = Colors.RED if pipeline_val > 0.5 else Colors.GREEN
    print(f"     {Colors.BOLD}{pipeline_color}Pipeline Score : {pipeline_b} {pipeline_val:.3f}{Colors.RESET}")


def print_results_summary(results, expected_type, scenario_num):
    total = len(results)
    attacks = sum(1 for r in results if r["is_attack"])
    normals = total - attacks

    if expected_type == "BENIGN":
        correct = normals
        icon = "✅"
        color = Colors.GREEN
        verdict = f"{correct}/{total} correctly classified as NORMAL"
    else:
        correct = attacks
        icon = "🚨"
        color = Colors.RED
        verdict = f"{correct}/{total} ATTACKS DETECTED ({correct/total*100:.0f}%)"

    print(f"\n  {icon} {color}{Colors.BOLD}{verdict}{Colors.RESET}")

    # Attack type breakdown
    if attacks > 0:
        type_counts = {}
        for r in results:
            if r["is_attack"]:
                t = r["attack_type"]
                type_counts[t] = type_counts.get(t, 0) + 1
        type_str = ", ".join(f"{k}: {v}" for k, v in sorted(type_counts.items(), key=lambda x: -x[1]))
        print(f"  🎯 {Colors.CYAN}Types detected: {type_str}{Colors.RESET}")

    # Avg confidence
    avg_conf = np.mean([r["confidence"] for r in results])
    print(f"  📊 {Colors.DIM}Avg pipeline score: {avg_conf:.4f}{Colors.RESET}")

    # Show sample scores for a representative flow
    sample = results[min(2, len(results)-1)]
    print(f"\n  {Colors.DIM}Sample flow per-model breakdown:{Colors.RESET}")
    print_model_scores(sample["scores"])


# ============================================================
# Data loading
# ============================================================

def load_test_data():
    print(f"\n{Colors.DIM}  Loading test dataset...{Colors.RESET}", end="", flush=True)
    t = time.time()
    df = pd.read_csv(os.path.join(SPLITS_DIR, "test.csv"), nrows=100_000)
    elapsed = time.time() - t
    print(f" {Colors.GREEN}✓{Colors.RESET} {len(df):,} rows in {elapsed:.1f}s")
    return df


def get_feature_cols(df):
    return [c for c in df.columns if c not in LABEL_COLS]


def get_flows_by_type(df, feature_cols, attack_type, count=50):
    if attack_type == "BENIGN":
        subset = df[df["label_encoded"] == 0]
    else:
        label_id = LABEL_MAPPING.get(attack_type)
        if label_id is None:
            print(f"  {Colors.RED}Warning: Attack type '{attack_type}' not found in label mapping{Colors.RESET}")
            return None
        subset = df[df["label_encoded"] == label_id]

    if len(subset) < count:
        print(f"  {Colors.YELLOW}Note: Only {len(subset)} '{attack_type}' flows available (requested {count}){Colors.RESET}")
        count = len(subset)

    if count == 0:
        return None

    sampled = subset.sample(n=count, random_state=42)
    features = sampled[feature_cols].values.tolist()
    return features


# ============================================================
# API calls
# ============================================================

def check_api():
    try:
        r = requests.get(f"{API_BASE}/health", timeout=5)
        data = r.json()
        if data.get("models_loaded"):
            print(f"  {Colors.GREEN}✓ API is running, all models loaded{Colors.RESET}")
            return True
        else:
            print(f"  {Colors.YELLOW}⏳ API is loading models...{Colors.RESET}")
            return False
    except requests.ConnectionError:
        print(f"  {Colors.RED}✗ Cannot connect to API at {API_BASE}{Colors.RESET}")
        print(f"  {Colors.DIM}  Start it with: python -m uvicorn api.server:app --port 8000{Colors.RESET}")
        return False


def send_batch(flows):
    payload = {"flows": [{"features": f} for f in flows]}
    t = time.time()
    r = requests.post(f"{API_BASE}/detect/batch", json=payload, timeout=60)
    elapsed_ms = (time.time() - t) * 1000

    if r.status_code != 200:
        print(f"  {Colors.RED}API Error {r.status_code}: {r.text[:200]}{Colors.RESET}")
        return None, elapsed_ms

    data = r.json()
    return data, elapsed_ms


def notify_simulation(scenario_name, results_data, elapsed_ms):
    """Send simulation results to the API for the dashboard to pick up."""
    try:
        requests.post(
            f"{API_BASE}/simulate/result",
            json={
                "scenario": scenario_name,
                "total_flows": results_data["total_flows"],
                "attacks_detected": results_data["attacks_detected"],
                "processing_time_ms": round(elapsed_ms, 1),
                "results": results_data["results"],
            },
            timeout=5,
        )
    except Exception:
        pass


# ============================================================
# Scenarios
# ============================================================

SCENARIOS = [
    {
        "num": 1,
        "title": "Normal Baseline",
        "description": "Sending benign network flows — the pipeline should classify all as NORMAL",
        "attack_type": "BENIGN",
        "count": 50,
    },
    {
        "num": 2,
        "title": "DDoS Attack",
        "description": "Real DDoS flows from CIC-IDS2017 — high-volume distributed denial of service",
        "attack_type": "DDoS",
        "count": 50,
    },
    {
        "num": 3,
        "title": "Port Scan",
        "description": "Network reconnaissance — attacker scanning for open ports and services",
        "attack_type": "PortScan",
        "count": 50,
    },
    {
        "num": 4,
        "title": "SSH Brute Force",
        "description": "SSH-Patator attack — automated password guessing against SSH servers",
        "attack_type": "SSH-Patator",
        "count": 50,
    },
    {
        "num": 5,
        "title": "Mixed Traffic (Real-World)",
        "description": "Blend of normal traffic + multiple attack types — simulating real network",
        "attack_type": "mixed",
        "count": 50,
    },
]


def run_scenario(df, feature_cols, scenario):
    num = scenario["num"]
    title = scenario["title"]
    attack_type = scenario["attack_type"]
    count = scenario["count"]

    print_scenario_header(num, title, scenario["description"], count)

    if attack_type == "mixed":
        # Build mixed batch: 30 benign + 8 DDoS + 6 PortScan + 6 SSH
        flows = []
        benign = get_flows_by_type(df, feature_cols, "BENIGN", 30)
        ddos = get_flows_by_type(df, feature_cols, "DDoS", 8)
        portscan = get_flows_by_type(df, feature_cols, "PortScan", 6)
        ssh = get_flows_by_type(df, feature_cols, "SSH-Patator", 6)

        for group in [benign, ddos, portscan, ssh]:
            if group:
                flows.extend(group)

        if not flows:
            print(f"  {Colors.RED}No flows available for mixed scenario{Colors.RESET}")
            return

        # Shuffle
        np.random.seed(42)
        np.random.shuffle(flows)
        expected = "mixed"
    else:
        flows = get_flows_by_type(df, feature_cols, attack_type, count)
        if flows is None:
            print(f"  {Colors.RED}Skipping — no flows available{Colors.RESET}")
            return
        expected = attack_type

    print(f"  {Colors.DIM}Sending {len(flows)} flows to pipeline...{Colors.RESET}")

    data, elapsed_ms = send_batch(flows)
    if data is None:
        return

    print(f"  ⏱  {Colors.CYAN}Processing time: {elapsed_ms:.0f}ms ({elapsed_ms/len(flows):.1f}ms/flow){Colors.RESET}")

    if expected == "mixed":
        total = data["total_flows"]
        attacks = data["attacks_detected"]
        normals = total - attacks
        print(f"\n  📊 {Colors.BOLD}Mixed Traffic Results:{Colors.RESET}")
        print(f"     {Colors.GREEN}Normal: {normals}{Colors.RESET}  |  {Colors.RED}Attacks: {attacks}{Colors.RESET}")

        type_counts = {}
        for r in data["results"]:
            if r["is_attack"]:
                t = r["attack_type"]
                type_counts[t] = type_counts.get(t, 0) + 1
        if type_counts:
            type_str = ", ".join(f"{k}: {v}" for k, v in sorted(type_counts.items(), key=lambda x: -x[1]))
            print(f"     🎯 {Colors.CYAN}Attack types: {type_str}{Colors.RESET}")

        # Sample attack flow scores
        attack_results = [r for r in data["results"] if r["is_attack"]]
        if attack_results:
            sample = attack_results[0]
            print(f"\n  {Colors.DIM}Sample attack flow breakdown:{Colors.RESET}")
            print_model_scores(sample["scores"])
    else:
        print_results_summary(data["results"], expected, num)

    # Notify dashboard
    notify_simulation(title, data, elapsed_ms)


# ============================================================
# Main
# ============================================================

def main():
    print_header()

    # Check API connection
    print(f"  {Colors.DIM}Checking API connection...{Colors.RESET}")
    if not check_api():
        sys.exit(1)

    # Load test data
    df = load_test_data()
    feature_cols = get_feature_cols(df)
    print(f"  {Colors.DIM}Features: {len(feature_cols)} columns{Colors.RESET}")

    # Verify feature count
    if len(feature_cols) != 78:
        print(f"  {Colors.YELLOW}Warning: Expected 78 features, got {len(feature_cols)}{Colors.RESET}")
        print(f"  {Colors.DIM}Columns: {feature_cols[:5]}...{Colors.RESET}")

    # Run each scenario with pause
    for i, scenario in enumerate(SCENARIOS):
        run_scenario(df, feature_cols, scenario)

        if i < len(SCENARIOS) - 1:
            print(f"\n  {Colors.DIM}Next scenario in 3 seconds...{Colors.RESET}")
            time.sleep(3)

    # Final summary
    print(f"\n{'━' * 62}")
    print(f"{Colors.BOLD}{Colors.GREEN}")
    print("  ╔════════════════════════════════════════════════╗")
    print("  ║   ✅ SIMULATION COMPLETE — All 5 Scenarios     ║")
    print("  ╚════════════════════════════════════════════════╝")
    print(f"{Colors.RESET}")

    # Fetch final stats
    try:
        r = requests.get(f"{API_BASE}/stats", timeout=5)
        stats = r.json()
        print(f"  {Colors.CYAN}Total flows analyzed:  {stats['total_detections']:,}{Colors.RESET}")
        print(f"  {Colors.RED}Total attacks found:   {stats['total_attacks']:,}{Colors.RESET}")
        print(f"  {Colors.GREEN}Attack ratio:          {stats['attack_ratio']:.2%}{Colors.RESET}")
    except Exception:
        pass

    print(f"\n  {Colors.DIM}Dashboard: http://localhost:5173{Colors.RESET}")
    print(f"  {Colors.DIM}API Docs:  http://localhost:8000/docs{Colors.RESET}\n")


if __name__ == "__main__":
    main()
