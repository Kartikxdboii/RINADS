# APPENDIX A

# USER MANUAL

This appendix provides step-by-step instructions for setting up and running the complete RINADS (Recursive Intelligence Network Anomaly Detection System) system. The system consists of four components: the ML pipeline, the FastAPI backend, the React dashboard, and the live capture engine.

---

## A.1 Prerequisites

### A.1.1 System Requirements

| Component | Minimum Requirement |
|:---|:---|
| Operating System | Windows 10/11 (for Npcap) or Linux (for raw sockets) |
| Python | 3.10 or higher |
| Node.js | 18.0 or higher (for React dashboard) |
| RAM | 4 GB minimum (8 GB recommended for all models loaded) |
| Disk Space | 5 GB (including dataset and models) |
| Network | Network interface for live capture (WiFi or Ethernet) |
| Administrator | Required for packet capture (Npcap/Scapy) |

### A.1.2 Software Prerequisites

1. **Python 3.10+** — Download from https://www.python.org/downloads/
2. **Node.js 18+** — Download from https://nodejs.org/
3. **Git** — Download from https://git-scm.com/
4. **Npcap** (Windows only) — Download from https://npcap.com/ (install with "WinPcap API-compatible mode" checked)

## A.2 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/Kartikxdboii/RINADS.git
cd RINADS
```

### Step 2: Create Python Virtual Environment

```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install numpy pandas scipy scikit-learn joblib matplotlib seaborn tqdm PyYAML python-dotenv
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install fastapi uvicorn pydantic
pip install scapy requests
```

### Step 4: Install Dashboard Dependencies

```bash
cd dashboard
npm install
cd ..
```

### Step 5: Verify Model Files Exist

Ensure the following trained model files are present:

```
models/isolation_forest/isolation_forest_model.joblib  (1.5 MB)
models/lstm/lstm_model.pt                               (535 KB)
models/gnn/gnn_model.pt                                 (70 KB)    [if available]
models/random_forest/random_forest_model.joblib          (91 MB)
```

### Step 6: Verify Data Files Exist

```
data/processed/train.csv                                 (Training data)
data/processed/val.csv                                   (Validation data)
data/processed/test.csv                                  (Test data)
data/processed/feature_stats.json                        (Normalization parameters)
```

## A.3 Running the System

The system runs as four independent processes. Open four terminal windows for the best experience.

### A.3.1 Terminal 1: Start the API Backend

```bash
cd d:\RINADS
python -m uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Started reloader process
[RINADS] Loading models...
[RINADS] ✓ Isolation Forest loaded
[RINADS] ✓ LSTM loaded
[RINADS] ✓ GNN loaded
[RINADS] ✓ Random Forest loaded
[RINADS] Pipeline ready! 4/4 models loaded
```

**Verify:** Open http://localhost:8000/health in a browser. You should see:
```json
{
  "status": "healthy",
  "models_loaded": true,
  "model_count": 4
}
```

### A.3.2 Terminal 2: Start the React Dashboard

```bash
cd d:\RINADS\dashboard
npm run dev
```

**Expected Output:**
```
VITE v7.x.x  ready in 250 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: http://192.168.x.y:5173/
```

**Verify:** Open http://localhost:5173 in a browser. The RINADS dashboard should load with the dark-themed interface.

### A.3.3 Terminal 3: Start the Live Capture Engine (Optional — Requires Admin)

**Important:** Run this terminal as Administrator (right-click → "Run as Administrator").

```bash
cd d:\RINADS
python scripts/live_capture.py
```

Or specify a network interface:
```bash
python scripts/live_capture.py --interface "Wi-Fi"
```

To list available interfaces:
```bash
python scripts/live_capture.py --list
```

**Expected Output:**
```
============================================================
  RINADS Live Network Capture
  Real-time packet analysis with 4-model pipeline
============================================================

  API is running, all models loaded
  Capturing packets... Press Ctrl+C to stop
  Flows are exported every 3s and sent to RINADS pipeline
```

### A.3.4 Terminal 4: Run Attack Simulations (Optional)

**For demo with real test data (no admin required):**
```bash
cd d:\RINADS
python scripts/simulate_attacks.py
```

**For real packet-based attack simulation (requires admin):**

```bash
# SYN Flood simulation:
python scripts/syn_flood.py --target 192.168.x.1

# Port Scan simulation:
python scripts/port_scan.py --target 192.168.x.1

# SSH Brute Force simulation:
python scripts/ssh_brute.py --target 192.168.x.1
```

**Alternatively, use the dashboard's "Attacks" tab** to launch scripts directly from the web interface.

## A.4 Dashboard Usage Guide

### A.4.1 Dashboard Tab — System Overview

The Dashboard tab provides a high-level overview:
- **Top Stats Cards:** Total accuracy, flows analyzed, attacks detected, ROC-AUC
- **Timeline Chart:** Area chart showing detections over time (attacks in red, normal in green)
- **Attack Distribution:** Pie chart showing breakdown by attack type
- **Recent Detections:** Table of the most recent flow classifications

### A.4.2 Pipeline Tab — Multi-Pass Visualization

Displays the 4-pass pipeline architecture with:
- Animated flow diagram showing data movement through each pass
- Per-model accuracy and weight bars
- Combined pipeline metrics

### A.4.3 Models Tab — Individual Model Details

Shows 4 cards, one per model, with:
- Architecture description
- Hyperparameters
- Confusion matrix
- Accuracy, precision, recall, F1 score

### A.4.4 Live Feed Tab — Real-Time Detection

Auto-refreshing table (every 2 seconds) showing:
- Timestamp
- Source → Destination
- Per-model scores (IF, LSTM, GNN, RF)
- Combined score
- Verdict (NORMAL / ATTACK with type)

### A.4.5 Threats Tab — Attack Analysis

Filtered view showing only detected attacks:
- Attack type distribution chart
- Confidence level breakdown
- Per-attack-type detection counts

### A.4.6 Sniffer Tab — Live Capture Controls

Controls for the live capture engine:
- Start/Stop capture
- Real-time packet/flow statistics
- Network interface selection

### A.4.7 Attacks Tab — Simulation Controls

Script launcher interface:
- Select script (SYN Flood, Port Scan, SSH Brute Force, Normal)
- Enter target IP address
- Start/Stop execution
- View script output

## A.5 API Quick Reference

| Endpoint | Method | Description | Example |
|:---|:---|:---|:---|
| `/health` | GET | Health check | `curl http://localhost:8000/health` |
| `/stats` | GET | Detection statistics | `curl http://localhost:8000/stats` |
| `/models` | GET | Model information | `curl http://localhost:8000/models` |
| `/detect` | POST | Single flow detection | `curl -X POST http://localhost:8000/detect -H "Content-Type: application/json" -d '{"features": [0.1, 0.2, ..., 0.5]}'` |
| `/detect/batch` | POST | Batch detection (up to 1000 flows) | `curl -X POST http://localhost:8000/detect/batch -H "Content-Type: application/json" -d '{"flows": [{"features": [...]}, ...]}'` |

## A.6 Troubleshooting

| Issue | Solution |
|:---|:---|
| `ModuleNotFoundError: No module named 'torch'` | Install PyTorch: `pip install torch --index-url https://download.pytorch.org/whl/cpu` |
| `ModuleNotFoundError: No module named 'fastapi'` | Install FastAPI: `pip install fastapi uvicorn` |
| `OSError: [WinError 10013]` in live capture | Run terminal as Administrator |
| `Scapy: No libpcap provider available` | Install Npcap from https://npcap.com with WinPcap API-compatible mode |
| Dashboard shows "Cannot connect to API" | Ensure API is running on port 8000. Check CORS in browser console. |
| Models fail to load | Verify model files exist in `models/` directory with correct file sizes |
| `CUDA not available` during training | Install CUDA-compatible PyTorch: `pip install torch --index-url https://download.pytorch.org/whl/cu118` |
| Out of memory during RF training | Reduce training data size or increase system RAM |

## A.7 Running the Pipeline Evaluation

To reproduce the reported 99.74% accuracy result:

```bash
cd d:\RINADS
python pipeline/detection_pipeline.py
```

This will:
1. Load all 4 trained models
2. Load 50,000 test flows from `data/processed/test.csv`
3. Run the multi-pass pipeline
4. Print accuracy, precision, recall, F1, ROC-AUC, FPR
5. Generate visualization: `pipeline/results/pipeline_results.png`
6. Save metrics: `pipeline/results/pipeline_results.json`

## A.8 Running Cross-Dataset Generalization Test

```bash
cd d:\RINADS
python pipeline/test_cross_dataset.py
```

**Prerequisite:** Download and extract CSE-CIC-IDS2018 dataset to `extradataset/CSE-CIC-IDS2018/`.

This will:
1. Load and harmonize CIC-IDS2018 features with CIC-IDS2017 format
2. Normalize using CIC-IDS2017 training statistics
3. Run the pipeline
4. Generate comparison metrics and visualizations

---
---

# APPENDIX B

# API DOCUMENTATION

## B.1 Base URL

All API requests should be directed to:

```
http://localhost:8000
```

## B.2 Authentication

The current version does not require authentication. All endpoints are publicly accessible on the local network.

## B.3 Endpoint Details

### B.3.1 Health Check

**`GET /health`**

Returns the current server status and model availability.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "models_loaded": true,
  "model_count": 4,
  "uptime_seconds": 1234.56,
  "models": {
    "isolation_forest": true,
    "lstm": true,
    "gnn": true,
    "random_forest": true
  }
}
```

### B.3.2 Single Flow Detection

**`POST /detect`**

Analyze a single network flow for intrusion detection.

**Request Body:**

```json
{
  "features": [0.123, 0.456, 0.789, ..., 0.012]  // 78 float values, normalized [0,1]
}
```

**Response (200 OK):**

```json
{
  "is_attack": true,
  "confidence": 0.847,
  "attack_type": "DDoS",
  "scores": {
    "isolation_forest": 0.724,
    "lstm": 0.891,
    "gnn": 0.912,
    "random_forest": 0.834
  },
  "processing_time_ms": 52.3
}
```

### B.3.3 Batch Detection

**`POST /detect/batch`**

Analyze multiple network flows in a single request (up to 1000 flows).

**Request Body:**

```json
{
  "flows": [
    {"features": [0.1, 0.2, ..., 0.5]},
    {"features": [0.3, 0.4, ..., 0.6]}
  ]
}
```

**Response (200 OK):**

```json
{
  "total_flows": 2,
  "attacks_detected": 1,
  "processing_time_ms": 105.7,
  "results": [
    {
      "flow_index": 0,
      "is_attack": false,
      "confidence": 0.123,
      "attack_type": "BENIGN",
      "scores": { ... }
    },
    {
      "flow_index": 1,
      "is_attack": true,
      "confidence": 0.891,
      "attack_type": "PortScan",
      "scores": { ... }
    }
  ]
}
```

### B.3.4 Model Information

**`GET /models`**

Returns detailed information about each loaded model.

**Response (200 OK):**

```json
{
  "pipeline_name": "RINADS",
  "total_models": 4,
  "models": [
    {
      "name": "Isolation Forest",
      "type": "Unsupervised (Anomaly Detection)",
      "weight": 0.10,
      "accuracy": 81.6,
      "parameters": "200 trees, contamination=0.20"
    },
    {
      "name": "LSTM + Attention",
      "type": "Deep Learning (RNN)",
      "weight": 0.25,
      "accuracy": 97.9,
      "parameters": "2-layer LSTM, hidden=64, seq_len=10"
    },
    {
      "name": "GNN (GAT)",
      "type": "Deep Learning (Graph)",
      "weight": 0.30,
      "accuracy": 98.4,
      "parameters": "2-layer GAT, 4 heads, batch=256"
    },
    {
      "name": "Random Forest",
      "type": "Supervised (Ensemble)",
      "weight": 0.35,
      "accuracy": 99.3,
      "parameters": "200 trees, max_depth=30"
    }
  ]
}
```

### B.3.5 Statistics

**`GET /stats`**

Returns cumulative detection statistics since server start.

### B.3.6 Simulation Endpoints

**`POST /simulate/result`** — Push simulation scenario result
**`GET /simulate/results`** — Retrieve all simulation results
**`POST /simulate/clear`** — Clear simulation state

### B.3.7 Script Runner Endpoints

**`POST /run/script`** — Launch a whitelisted script as a background process
**`GET /run/status`** — Get status of all running background processes
**`POST /run/stop`** — Terminate a running background script

## B.4 Error Responses

All error responses follow the format:

```json
{
  "detail": "Error message description"
}
```

**Common HTTP Status Codes:**

| Code | Meaning |
|:---|:---|
| 200 | Success |
| 400 | Bad Request (invalid features, wrong count) |
| 422 | Validation Error (Pydantic schema mismatch) |
| 500 | Internal Server Error (model failure) |
| 503 | Service Unavailable (models not yet loaded) |
