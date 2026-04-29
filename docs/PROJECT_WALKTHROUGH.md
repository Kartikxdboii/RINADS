# RINADS — Complete Project Analysis

> **Recursive Intelligence Network Anomaly Detection System**
> MSc Cybersecurity Final Year Project — Kartik Rajput, Chandigarh University

---

## 🎯 What Is RINADS?

A **multi-pass ML-based Network Intrusion Detection System** that combines 4 specialized ML models to analyze network traffic from different perspectives (statistical, temporal, graph-based, behavioral), achieving **99.74% accuracy** and **0.9999 ROC-AUC** — far exceeding any single model.

```
Network Traffic → Data Pipeline → 4-Model Detection → FastAPI → React Dashboard
                                        │
                    ┌───────────────────┼───────────────────┐
                    │                   │                   │
              Isolation Forest     LSTM+Attention     GNN (GAT)      Random Forest
              (10% weight)         (25% weight)       (30% weight)   (35% weight)
              81.6% acc            97.9% acc          98.4% acc      99.3% acc
                    │                   │                   │              │
                    └───────────────────┴───────────────────┘──────────────┘
                                        │
                                Weighted Score ≥ 0.5 → ATTACK
```

---

## 📊 Project Completion Status

| Phase | Description | Status |
|-------|-------------|--------|
| **Phase 1** | Foundation — Data pipeline, IF, RF | ✅ Complete |
| **Phase 2** | Deep Learning — LSTM, GNN (Azure) | ✅ Complete |
| **Phase 3** | Integration — Pipeline + FastAPI | ✅ Complete |
| **Phase 4** | Frontend + Live Demo | ✅ Complete |
| **Phase 5** | Polish — Docs, testing, viva prep | ⚠️ Partial |

---

## 🧱 Component-by-Component Breakdown

### 1. Data Pipeline — `utils/data_pipeline.py`

**Status:** ✅ Fully built and executed

| Step | What It Does |
|------|-------------|
| **LOAD** | Reads 8 CIC-IDS2017 CSV files (~2.83M network flows) |
| **CLEAN** | Strips column names, removes NaN/Inf/duplicates |
| **ENCODE** | Maps 15 attack labels → integers (BENIGN=0, DDoS=2, PortScan=10, etc.) |
| **NORMALIZE** | MinMaxScaler to [0, 1] range across all 78 features |
| **SPLIT** | Stratified 70/15/15 → train/val/test preserving class ratios |

**Output files:**
- [train.csv](file:///d:/RINADS/data/splits/train.csv) — 1.78 GB, ~1.76M rows
- [val.csv](file:///d:/RINADS/data/splits/val.csv) — 381 MB
- [test.csv](file:///d:/RINADS/data/splits/test.csv) — 381 MB
- [label_mapping.json](file:///d:/RINADS/data/processed/label_mapping.json) — 15 attack classes
- [feature_stats.json](file:///d:/RINADS/data/processed/feature_stats.json) — min/max for normalization

---

### 2. ML Models (4 trained models)

#### Pass 1: Isolation Forest — [train.py](file:///d:/RINADS/models/isolation_forest/train.py)

| Metric | Value |
|--------|-------|
| Type | Unsupervised anomaly detection |
| Accuracy | 81.6% |
| FPR | 12.9% |
| ROC-AUC | 0.730 |
| Weight | 10% |
| Saved Model | `isolation_forest_model.joblib` (1.5 MB) |

Role: Fast initial screening — flags statistically unusual flows.

---

#### Pass 2: LSTM + Attention — [train.py](file:///d:/RINADS/models/lstm/train.py)

| Metric | Value |
|--------|-------|
| Type | Recurrent Neural Network (PyTorch) |
| Architecture | 2-layer LSTM (64 hidden) + Attention + Classifier |
| Parameters | ~72,322 |
| Accuracy | 97.9% |
| FPR | 1.8% |
| ROC-AUC | 0.9975 |
| Weight | 25% |
| Trained On | Azure ML Studio (GPU NC6, Tesla K80) |
| Saved Model | `lstm_model.pt` (535 KB → local, 295 KB → results) |

Role: Detects temporal patterns in flow sequences (sliding window of 10 flows).

> Also has [train_lstm_azure.py](file:///d:/RINADS/models/lstm/train_lstm_azure.py) for Azure ML, and [retrain_local.py](file:///d:/RINADS/models/lstm/retrain_local.py) for local CPU retraining.

---

#### Pass 3: GNN (Graph Attention Network) — [train_gnn_azure.py](file:///d:/RINADS/models/gnn/train_gnn_azure.py)

| Metric | Value |
|--------|-------|
| Type | Graph Neural Network (PyTorch, custom GAT) |
| Architecture | Input Proj → 2× GAT layers (4 heads) + LayerNorm + Classifier |
| Parameters | ~15,873 |
| Accuracy | 98.4% |
| FPR | 0.6% |
| ROC-AUC | 0.9989 |
| Weight | 30% |
| Trained On | Azure ML Studio |
| Saved Model | `gnn_model.pt` (70 KB) |

Role: Detects coordinated/multi-source attacks (DDoS, port scans) by building flow graphs where nodes sharing destination ports are connected.

---

#### Pass 4: Random Forest — [train.py](file:///d:/RINADS/models/random_forest/train.py)

| Metric | Value |
|--------|-------|
| Type | Supervised ensemble (scikit-learn) |
| Config | 200 trees, max_depth=30 |
| Accuracy | 99.3% |
| FPR | 0.77% |
| Weight | 35% |
| Classes | 15 (multi-class attack classification) |
| Saved Model | `random_forest_model.joblib` (91 MB) |

Role: Final behavioral validation — classifies specific attack types (DDoS, PortScan, SSH-Patator, etc.)

---

### 3. Detection Pipeline — [detection_pipeline.py](file:///d:/RINADS/pipeline/detection_pipeline.py)

**Status:** ✅ Fully built and evaluated

The brain of RINADS. Loads all 4 models and processes flows sequentially:

1. **IF scores** → normalized anomaly scores [0,1]
2. **LSTM scores** → sliding window sequences through LSTM
3. **GNN scores** → mini-batch graphs (adj matrix by dest port) through GAT
4. **RF scores** → class probabilities (1 - P(benign))
5. **Weighted sum** → `0.10×IF + 0.25×LSTM + 0.30×GNN + 0.35×RF`
6. **Threshold** → score ≥ 0.5 = ATTACK

**Evaluated Results (50,000 test flows):**

```
Accuracy:  99.74%    Precision: 99.32%
Recall:    99.14%    F1 Score:  0.9923
ROC-AUC:   0.9999   FPR:       0.14%

Confusion Matrix:
  Actual Normal  → 41,488 correct | 57 false alarms
  Actual Attack  → 73 missed      | 8,382 caught
```

**Artifacts:**
- [pipeline_results.json](file:///d:/RINADS/pipeline/results/pipeline_results.json) — Evaluation metrics
- [pipeline_results.png](file:///d:/RINADS/pipeline/results/pipeline_results.png) — 4-panel visualization (ROC, CM, accuracy bars, weight pie)

---

### 4. FastAPI Backend — [server.py](file:///d:/RINADS/api/server.py)

**Status:** ✅ Fully built (595 lines)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check + uptime |
| `/stats` | GET | Detection counts + model info |
| `/models` | GET | Pipeline weights + per-model details |
| `/detect` | POST | Single flow detection (78 features → verdict) |
| `/detect/batch` | POST | Batch detection (up to 1000 flows) |
| `/simulate/result` | POST | Receive simulation results from script |
| `/simulate/results` | GET | Polled by dashboard for live updates |
| `/simulate/clear` | POST | Reset simulation state |
| `/run/script` | POST | Launch whitelisted attack/capture scripts |
| `/run/status` | GET | Check running process status |
| `/run/stop` | POST | Terminate a running script |

Features:
- CORS middleware (all origins for dev)
- Pydantic request/response schemas
- Loads pipeline on startup
- Script runner (subprocess) for 6 whitelisted scripts
- Swagger docs at `/docs`

---

### 5. React Dashboard — [App.jsx](file:///d:/RINADS/dashboard/src/App.jsx)

**Status:** ✅ Fully built (787 lines, 7 views)

| View | Tab | Description |
|------|-----|-------------|
| **Dashboard** | `dashboard` | Stats cards (accuracy, flows, attacks, ROC-AUC) + timeline chart + attack pie chart + recent detections table |
| **Pipeline** | `pipeline` | Visual flow diagram of 4 passes → combined + bar chart comparison |
| **Models** | `models` | 4 model cards with metrics + confusion matrix display |
| **Live Feed** | `live` | Real-time flow detection table (auto-updates) |
| **Threats** | `threats` | Filtered attack-only view with stats |
| **Sniffer** | `capture` | Live packet capture controls + results (uses `/run/script` API) |
| **Attacks** | `attacks` | Attack script launcher (SYN Flood, Port Scan, SSH Brute, Normal Traffic) with target IP input |

**Tech Stack:**
- React 19 + Vite 7
- Recharts (AreaChart, PieChart, BarChart)
- Lucide React (icons)
- Custom dark theme CSS ([index.css](file:///d:/RINADS/dashboard/src/index.css) — 18 KB design system)
- Polls API every 2–10s for live data

---

### 6. Live Capture Engine — [live_capture.py](file:///d:/RINADS/scripts/live_capture.py)

**Status:** ✅ Fully built (724 lines)

A complete network packet capture → flow aggregation → feature extraction → detection pipeline:

```
Scapy Sniffer → FlowTable (bidirectional flow tracking)
                    → Flow.extract_features() [78 CIC-IDS2017 features]
                        → FeatureNormalizer (uses training min/max)
                            → HTTP POST to /detect/batch API
                                → Terminal output + Dashboard push
```

Features:
- Bidirectional flow tracking with 5-tuple keys
- Computes all 78 CIC-IDS2017 features (IATs, flags, lengths, etc.)
- Flow timeout (5s idle) and active timeout (30s)
- Thread-based: sniffer thread + export thread
- Color-coded terminal output for attacks vs normal
- Pushes results to `/simulate/result` for dashboard display
- Requires Npcap + Admin privileges

---

### 7. Attack Simulation Scripts

| Script | File | Purpose |
|--------|------|---------|
| **SYN Flood** | [syn_flood.py](file:///d:/RINADS/scripts/attacks/syn_flood.py) | TCP SYN flood DDoS (500 packets, configurable rate) |
| **Port Scan** | [port_scan.py](file:///d:/RINADS/scripts/attacks/port_scan.py) | SYN probe scan (1-1024 or common 22 ports) |
| **SSH Brute Force** | [ssh_brute.py](file:///d:/RINADS/scripts/attacks/ssh_brute.py) | Automated SSH login attempts with common credentials |
| **Normal Traffic** | [normal_traffic.py](file:///d:/RINADS/scripts/attacks/normal_traffic.py) | Benign HTTP/DNS traffic generation (baseline) |
| **Demo Simulation** | [simulate_attacks.py](file:///d:/RINADS/scripts/simulate_attacks.py) | 5-scenario demo using real CIC-IDS2017 test data (Normal, DDoS, PortScan, SSH, Mixed) |

All attack scripts use Scapy, support target IP arguments, and integrate with the live capture engine.

---

### 8. Viva/Defense Preparation — [docs/](file:///d:/RINADS/docs/)

**Status:** ✅ Comprehensive (11 topic files + master Q&A)

| Document | Coverage |
|----------|----------|
| [VIVA_PREP.md](file:///d:/RINADS/docs/VIVA_PREP.md) | 68 Q&A for project defense (41 KB) |
| [01_project_overview.md](file:///d:/RINADS/docs/viva/01_project_overview.md) | Architecture, innovation, business value |
| [02_dataset.md](file:///d:/RINADS/docs/viva/02_dataset.md) | CIC-IDS2017, attack types, splits |
| [03_data_preprocessing.md](file:///d:/RINADS/docs/viva/03_data_preprocessing.md) | Cleaning, encoding, normalization |
| [04_tech_stack_and_concepts.md](file:///d:/RINADS/docs/viva/04_tech_stack_and_concepts.md) | PyTorch, FastAPI, React, Azure |
| [05_isolation_forest.md](file:///d:/RINADS/docs/viva/05_isolation_forest.md) | IF algorithm, training, results |
| [06_random_forest.md](file:///d:/RINADS/docs/viva/06_random_forest.md) | RF, feature importance, multi-class |
| [07_lstm.md](file:///d:/RINADS/docs/viva/07_lstm.md) | LSTM + Attention, temporal analysis |
| [08_gnn.md](file:///d:/RINADS/docs/viva/08_gnn.md) | GAT, graph construction, training |
| [09_pipeline_api.md](file:///d:/RINADS/docs/viva/09_pipeline_api.md) | Pipeline integration, API design |
| [10_ml_fundamentals.md](file:///d:/RINADS/docs/viva/10_ml_fundamentals.md) | General ML Q&A |
| [11_live_capture.md](file:///d:/RINADS/docs/viva/11_live_capture.md) | Live capture, attack scripts, demo |

---

## 📁 Full File Tree

```
RINADS/
├── api/
│   ├── server.py                          # FastAPI backend (595 lines, 12 endpoints)
│   ├── __init__.py
│   ├── middleware/                         # (empty — placeholder)
│   └── routes/                            # (empty — placeholder)
│
├── dashboard/                             # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx                        # Main app (787 lines, 7 views)
│   │   ├── index.css                      # Dark theme design system (18 KB)
│   │   ├── main.jsx                       # React entry point
│   │   └── App.css                        # Minimal overrides
│   ├── dist/                              # Production build
│   ├── package.json                       # React 19, Recharts 3, Lucide
│   └── vite.config.js
│
├── data/
│   ├── raw/                               # (empty — original CSVs in MachineLearningCSV/)
│   ├── processed/
│   │   ├── label_mapping.json             # 15 attack classes → integers
│   │   └── feature_stats.json             # Min/max for normalization
│   ├── splits/
│   │   ├── train.csv                      # 1.78 GB (~1.76M rows, 70%)
│   │   ├── val.csv                        # 381 MB (15%)
│   │   └── test.csv                       # 381 MB (15%)
│   └── azure_upload/                      # (empty)
│
├── MachineLearningCSV/                    # Raw CIC-IDS2017 dataset (8 CSV files)
│   ├── Monday-WorkingHours.pcap_ISCX.csv
│   ├── Tuesday-WorkingHours.pcap_ISCX.csv
│   ├── Wednesday-workingHours.pcap_ISCX.csv
│   ├── Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv
│   ├── Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv
│   ├── Friday-WorkingHours-Morning.pcap_ISCX.csv
│   ├── Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
│   └── Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv
│
├── models/
│   ├── isolation_forest/
│   │   ├── train.py                       # Training script (15 KB)
│   │   ├── isolation_forest_model.joblib   # Trained model (1.5 MB)
│   │   ├── feature_columns.json
│   │   └── results/                       # Evaluation + plots
│   ├── lstm/
│   │   ├── train.py                       # Local training script (25 KB)
│   │   ├── train_lstm_azure.py            # Azure ML training script
│   │   ├── retrain_local.py               # Quick local retrain
│   │   ├── lstm_model.pt                  # Trained model (535 KB)
│   │   ├── training_config.json
│   │   └── results/                       # Model, history, plots
│   ├── gnn/
│   │   ├── train_gnn_azure.py             # Azure ML training (22 KB)
│   │   └── results/                       # Model (70 KB), history, plots
│   └── random_forest/
│       ├── train.py                       # Training script (17 KB)
│       ├── random_forest_model.joblib      # Trained model (91 MB)
│       └── results/                       # Evaluation, feature importance
│
├── pipeline/
│   ├── detection_pipeline.py              # Core 4-model pipeline (559 lines)
│   └── results/
│       ├── pipeline_results.json          # Final metrics (99.74% acc)
│       └── pipeline_results.png           # 4-panel visualization
│
├── scripts/
│   ├── live_capture.py                    # Real-time packet capture engine (724 lines)
│   ├── simulate_attacks.py                # 5-scenario demo simulation (404 lines)
│   ├── explore_dataset.py                 # Data exploration utility
│   ├── prepare_azure_data.py              # Azure data upload prep
│   ├── exploration_results.txt
│   └── attacks/
│       ├── syn_flood.py                   # DDoS SYN flood (Scapy)
│       ├── port_scan.py                   # Port scanner (SYN probes)
│       ├── ssh_brute.py                   # SSH brute force
│       └── normal_traffic.py              # Benign traffic generator
│
├── utils/
│   ├── data_pipeline.py                   # Data loading & preprocessing (490 lines)
│   └── __init__.py
│
├── training/
│   ├── configs/                           # (empty)
│   ├── experiments/                       # (empty)
│   └── __init__.py
│
├── tests/
│   ├── unit/                              # (empty)
│   ├── integration/                       # (empty)
│   └── __init__.py
│
├── docs/
│   ├── VIVA_PREP.md                       # 68 Q&A for defense (41 KB)
│   └── viva/                              # 11 topic-specific Q&A files
│
├── docker/                                # (empty — placeholder)
├── azure/                                 # (empty — placeholder)
├── frontend/                              # (empty — was replaced by dashboard/)
├── notebooks/                             # (empty)
│
├── README.md                              # Professional project readme
├── requirements.txt                       # Python dependencies
├── antigravity_project_brief.md           # 16-week development plan
├── __init__.py                            # Package init
└── .gitignore
```

---

## 🏆 Key Achievements

| Metric | Target | Achieved |
|--------|--------|----------|
| Detection Accuracy | ≥94% | **99.74%** ✅ |
| False Positive Rate | ≤15% | **0.14%** ✅ |
| ROC-AUC | — | **0.9999** ✅ |
| ML Models | 4 | **4** ✅ |
| API Endpoints | 5 | **12** ✅ |
| Dashboard Views | 5 | **7** ✅ |
| Attack Scripts | 3 | **4 + 1 demo** ✅ |
| Live Capture | Yes | **Yes (Scapy)** ✅ |
| Viva Prep | — | **68 Q&A + 11 topics** ✅ |
| Azure Training | GPU | **LSTM + GNN on NC6** ✅ |

---

## ⚠️ What's Incomplete / Remaining

| Area | Status | Details |
|------|--------|---------|
| **Unit Tests** | ❌ Empty | `tests/unit/` and `tests/integration/` are empty |
| **Docker** | ❌ Empty | `docker/` directory has no Dockerfiles |
| **Azure Deployment** | ❌ Empty | `azure/` has no ARM templates or deployment configs |
| **CI/CD** | ❌ Empty | `.github/workflows/` has no pipeline files |
| **requirements.txt** | ⚠️ Stale | Several deps are still commented out (FastAPI, torch, scapy) |
| **frontend/** | ⚠️ Dead | Empty directory — replaced by `dashboard/` but never removed |
| **training/configs** | ⚠️ Empty | Training configs exist in model dirs but not here |
| **Multi-device Demo** | ❓ Unknown | Scripts exist but no evidence of 6-device test run |

---

## 🔧 Tech Stack Summary

| Layer | Technology |
|-------|-----------|
| **ML/DL** | PyTorch 2.x, scikit-learn, custom GAT implementation |
| **Data** | pandas, NumPy, MinMaxScaler |
| **Backend** | FastAPI + Uvicorn (Python 3.11) |
| **Frontend** | React 19 + Vite 7 + Recharts 3 + Lucide |
| **Packet Analysis** | Scapy (live capture + attack scripts) |
| **Visualization** | matplotlib, seaborn (training), Recharts (dashboard) |
| **Cloud Training** | Azure ML Studio (GPU NC6, Tesla K80) |
| **Dataset** | CIC-IDS2017 (2.83M flows, 15 classes, 78 features) |
