# VIVA - Part 11: Live Network Capture & Real Attack Demo

> **Live Capture:** `scripts/live_capture.py`
> **Attack Scripts:** `scripts/attacks/`
> **Simulation:** `scripts/simulate_attacks.py`
> **Prerequisites:** Npcap, Scapy, Admin privileges

---

### Q69: What is the difference between simulation and live capture?

**Answer:** Two demo modes:

| Mode | Data Source | Purpose |
|------|------------|---------|
| **Simulation** (`simulate_attacks.py`) | Real CIC-IDS2017 **test data** from disk | Prove pipeline accuracy on labeled data |
| **Live Capture** (`live_capture.py`) | **Real-time packets** from the network | Prove pipeline works on live, unseen traffic |

Simulation proves accuracy against ground truth. Live capture proves the system works in **production-like conditions**.

### Q70: How does live capture work? Explain the architecture.

**Answer:** 4 stages:

```
Raw Packets (Scapy) → Flow Aggregation → 78 Feature Extraction → RINADS API
```

1. **Packet Sniffing** — Scapy's `sniff()` captures raw packets on WiFi using Npcap. Background thread.
2. **Flow Aggregation** — Packets grouped into bidirectional flows by 5-tuple: `(src_ip, dst_ip, src_port, dst_port, protocol)`
3. **Feature Extraction** — On export (5s idle timeout), compute all 78 CIC-IDS2017 features
4. **Normalization + API** — Normalize using training `feature_stats.json`, POST to `/detect/batch`

### Q71: What is Scapy and why did you use it?

**Answer:** Python packet manipulation library for sniffing, forging, and decoding packets.

Why Scapy:
1. **Native Python** — No Java dependencies (unlike CICFlowMeter)
2. **Full control** — Access every packet field (IP headers, TCP flags, window sizes)
3. **Cross-platform** — Windows (Npcap), Linux, macOS
4. **Industry standard** — Used in penetration testing and network research

### Q72: What is Npcap and why is it required?

**Answer:** Npcap is a **Windows packet capture driver**. Provides kernel-level access to raw network packets.

- **Windows security model** — Normal programs can't see raw packets. Need kernel driver.
- **Promiscuous mode** — Captures all packets on the interface, not just ours.
- **Admin privileges** — Required because you're reading all network traffic.

Install with **WinPcap API-compatible mode** for Scapy compatibility.

### Q73: How do you aggregate packets into flows?

**Answer:** 5-tuple keying:

```python
flow_key = (src_ip, dst_ip, src_port, dst_port, protocol)
```

- **Bidirectional:** A→B and B→A are the same flow. Normalize with `min(forward, reverse)`.
- **Forward/Backward:** First packet defines forward direction.
- **Export triggers:** Idle timeout (5s), Active timeout (30s), Minimum 2 packets.

### Q74: How do you compute the 78 features from raw packets?

**Answer:** 8 categories:

| Category | Count | Computation |
|----------|-------|-------------|
| Packet counts | 2 | Count per direction |
| Packet lengths | 12 | Min/Max/Mean/Std for Fwd, Bwd, All |
| Flow rates | 4 | Totals / duration |
| Inter-Arrival Times | 14 | Time gaps between consecutive packets |
| TCP Flags | 12 | From TCP header `flags` field |
| Header/Segment | 8 | IP + TCP header sizes, window sizes |
| Behavioral | 9 | Down/Up ratio, Active/Idle time stats |
| Other | 17 | Port, duration, bulk/subflow stats |

Top features for detection: **Destination Port**, **Init_Win_bytes_backward**, **Fwd Packet Length Max**.

### Q75: How do you normalize live features? Why is this critical?

**Answer:** Same MinMaxScaler from training:

```
X_normalized = (X_raw - X_min_train) / (X_max_train - X_min_train)
```

Min/max from `data/processed/feature_stats.json`.

**Why critical?** Wrong normalization = **catastrophic accuracy loss**. `Flow Duration` ranges 0-120M μs. Un-normalized, model sees 120M instead of 1.0.

Edge cases: Out-of-range values **clipped** to [0, 1]. NaN/Inf replaced with 0.0.

### Q76: What attack scripts did you build?

**Answer:**

| Script | Attack | Technique |
|--------|--------|-----------|
| `syn_flood.py` | DDoS | 500 TCP SYN packets from random source ports |
| `port_scan.py` | PortScan | SYN probes to ports 1-1024 |
| `ssh_brute.py` | SSH-Patator | SYN probes + TCP connections to port 22 |
| `normal_traffic.py` | BENIGN | HTTP/DNS requests for baseline |

All except `normal_traffic.py` require **Admin privileges** (raw packet crafting).

### Q77: Why self-attack mode?

**Answer:** Simplest and most reliable:
1. One device needed — no multi-device coordination
2. Sniffer sees all traffic (attacks + responses)
3. No dependency on target running services
4. Phone hotspot = isolated, safe network

Pipeline detects **traffic patterns**, not service responses. SYN flood creates detectable patterns regardless of whether port 80 has a web server.

### Q78: What is the lab network setup?

**Answer:**

```
Phone Hotspot → WiFi → Laptop
                        ├── T1: API (port 8000)
                        ├── T2: Dashboard (port 5173)
                        ├── T3: Sniffer (Admin)
                        └── T4: Attack scripts (Admin)
```

Phone hotspot = isolated network, private IPs, legal safety, portable.

### Q79: Walk through a demo scenario.

**Answer:** ~3-5 minutes:

| Step | Action | Professor Sees |
|------|--------|----------------|
| 1 | Start API | "4 models loaded" |
| 2 | Start dashboard | Stats at localhost:5173 |
| 3 | Start sniffer (Admin) | "Sniffing on Wi-Fi..." |
| 4 | Run normal_traffic.py | NORMAL (green) |
| 5 | Run port_scan.py | **PortScan DETECTED** (red) |
| 6 | Run syn_flood.py | **DDoS DETECTED** (red) |
| 7 | Run ssh_brute.py | **SSH-Patator DETECTED** (red) |
| 8 | Check dashboard | Stats: flows, attacks, detection rate |

### Q80: What if live capture fails during demo?

**Answer:** Fallback: `simulate_attacks.py` uses real CIC-IDS2017 test data. 5 scenarios (Normal, DDoS, PortScan, SSH, Mixed). Same pipeline, same per-model scores. Proves ML works even if Npcap has issues.

### Q81: How do you handle feature alignment?

**Answer:** Biggest challenge — models trained on CICFlowMeter features, live system uses custom Python.

Mitigations:
1. Exact feature ordering from `feature_stats.json`
2. Same min/max normalization
3. CIC-IDS2017 paper formulas followed
4. Out-of-range values clipped to [0, 1]
5. Bulk features set to 0 (same as training data)

### Q82: Flow export timing and detection latency?

**Answer:** 5-30 second detection latency:
- Idle timeout: 5 seconds (flow complete)
- Active timeout: 30 seconds (force export)

Normal for flow-based IDS. Suricata and Snort have similar delays. Trade-off: shorter = faster but noisier, longer = accurate but delayed.

### Q83: What are the limitations?

**Answer:**
1. **Feature mismatch** — May not be 100% identical to CICFlowMeter
2. **Encrypted traffic** — Can analyze flow-level features but not payload
3. **Speed** — Python/Scapy slower than C-based sniffers at high speeds
4. **Proof-of-concept** — Production IDS uses kernel-level capture (DPDK, eBPF)
5. **Self-attack** — Clean/predictable vs real-world attack variation

Despite limitations, demonstrates multi-pass ML pipeline detects attacks in real-time on live traffic — the core project claim.
