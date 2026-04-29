# RINADS — Faculty Presentation Content (3–6 Slides)

> **Kartik Rajput** | MSc Cybersecurity | Chandigarh University
> 
> Copy this content slide-by-slide into PowerPoint/Google Slides. Speaker notes and visual suggestions are included.

---

## Slide 1 — Title & Introduction

### Title
**RINADS: Recursive Intelligence Network Anomaly Detection System**

### Subtitle
A Multi-Pass ML Pipeline for Real-Time Network Intrusion Detection

### Details
- **Student:** Kartik Rajput
- **Programme:** MSc Cybersecurity, Chandigarh University
- **Date:** April 2026

### Visual Suggestion
- Dark-themed slide with a network topology / cyber-themed background
- RINADS logo or stylized acronym in centre
- A subtle animated graphic showing network flow → detection → alert

### Speaker Notes
> "RINADS is a multi-pass machine learning based intrusion detection system that combines four specialized models — Isolation Forest, LSTM with Attention, Graph Attention Network, and Random Forest — to analyze network traffic from statistical, temporal, graph-based, and behavioral perspectives. It achieves 99.74% detection accuracy with a false positive rate of just 0.14%, which significantly exceeds any single-model approach."

---

## Slide 2 — Methodology & Implementation

### Heading
**Methodology: Multi-Pass Recursive Detection Pipeline**

### Content — Architecture Diagram (create this as a flow diagram)

```
   Raw Network Traffic (CIC-IDS2017 — 2.83M flows, 78 features, 15 attack classes)
                              │
                   ┌──────────▼──────────┐
                   │   DATA PIPELINE     │
                   │  Clean → Encode →   │
                   │  Normalize → Split  │
                   └──────────┬──────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │                    │
   ┌─────▼─────┐       ┌─────▼─────┐       ┌─────▼─────┐       ┌─────▼─────┐
   │ PASS 1    │       │ PASS 2    │       │ PASS 3    │       │ PASS 4    │
   │ Isolation │       │ LSTM +    │       │ GNN       │       │ Random    │
   │ Forest    │       │ Attention │       │ (GAT)     │       │ Forest    │
   │ 10% wt    │       │ 25% wt    │       │ 30% wt    │       │ 35% wt    │
   │ 81.6%     │       │ 97.9%     │       │ 98.4%     │       │ 99.3%     │
   └─────┬─────┘       └─────┬─────┘       └─────┬─────┘       └─────┬─────┘
         │                    │                    │                    │
         └────────────────────┴────────────────────┴────────────────────┘
                              │
                   ┌──────────▼──────────┐
                   │  WEIGHTED ENSEMBLE  │
                   │  Score ≥ 0.5 → ATK  │
                   │  → FastAPI → React  │
                   └─────────────────────┘
```

### Key Bullet Points
- **Dataset:** CIC-IDS2017 — 2.83M network flows, 78 features, 15 attack classes
- **Pass 1 — Isolation Forest (10%):** Unsupervised anomaly screening — flags statistically unusual flows
- **Pass 2 — LSTM + Attention (25%):** Temporal pattern detection via sliding windows (trained on Azure GPU)
- **Pass 3 — GNN/GAT (30%):** Graph-based analysis — detects coordinated attacks (DDoS, port scans) via adjacency by destination port
- **Pass 4 — Random Forest (35%):** Supervised multi-class classifier — specific attack type identification
- **Ensemble:** Weighted score fusion → threshold at 0.5 → binary ATTACK/NORMAL verdict
- **Deployment:** FastAPI backend (12 endpoints) → React 19 dashboard (7 views) → Live packet capture via Scapy

### Speaker Notes
> "The core innovation of RINADS is the multi-pass recursive architecture. Instead of relying on a single model, we run each network flow through four specialized models sequentially. Isolation Forest provides a fast unsupervised screening. The LSTM with self-attention captures temporal dependencies using a sliding window of 10 flows. The Graph Attention Network builds mini-graphs connecting flows by destination port to detect coordinated multi-source attacks. Finally, Random Forest performs supervised multi-class classification to identify the specific attack type. Each model's output is a normalized score between 0 and 1, and we compute a weighted sum — with weights 10%, 25%, 30%, and 35% respectively — calibrated by each model's standalone accuracy. If the combined score exceeds 0.5, the flow is flagged as an attack. The LSTM and GNN were trained on Azure ML Studio using GPU compute (Tesla K80). The entire pipeline is served via a FastAPI backend with 12 REST endpoints, and the frontend is a React 19 dashboard with 7 interactive views including a live detection feed."

---

## Slide 3 — Preliminary Results & Prototype Demo

### Heading
**Results: 99.74% Accuracy | 0.14% False Positive Rate**

### Content — Results Table

| Metric | Target | Achieved |
|--------|--------|----------|
| **Accuracy** | ≥ 94% | **99.74%** |
| **Precision** | — | **99.32%** |
| **Recall** | — | **99.14%** |
| **F1 Score** | — | **0.9923** |
| **ROC-AUC** | — | **0.9999** |
| **False Positive Rate** | ≤ 15% | **0.14%** |

### Content — Confusion Matrix (50,000 test flows)

| | Predicted Normal | Predicted Attack |
|---|---|---|
| **Actual Normal** | 41,488 ✅ | 57 (FP) |
| **Actual Attack** | 73 (FN) | 8,382 ✅ |

### Content — Per-Model Comparison Bar Chart

| Model | Accuracy | FPR | ROC-AUC | Weight |
|-------|----------|-----|---------|--------|
| Isolation Forest | 81.6% | 12.9% | 0.730 | 10% |
| LSTM + Attention | 97.9% | 1.8% | 0.9975 | 25% |
| GNN (GAT) | 98.4% | 0.6% | 0.9989 | 30% |
| Random Forest | 99.3% | 0.77% | — | 35% |
| **Combined Pipeline** | **99.74%** | **0.14%** | **0.9999** | **100%** |

### Visual Suggestions
- Use the existing `pipeline_results.png` — 4-panel chart (ROC curve, confusion matrix, accuracy bars, weight pie)
- Screenshot of the React dashboard showing the Pipeline view with live stats
- Highlight the "combined > any individual" narrative

### Speaker Notes
> "On the evaluation set of 50,000 test flows from CIC-IDS2017, RINADS achieves 99.74% accuracy with a false positive rate of only 0.14%. Out of 8,455 actual attacks, 8,382 were correctly detected, while only 57 out of 41,545 normal flows were falsely flagged. The key insight is that the ensemble outperforms every individual model — the weakest model, Isolation Forest at 81.6%, still contributes by catching statistically unusual flows that other models might miss. The ROC-AUC of 0.9999 means nearly perfect discrimination between attack and normal traffic. For the demo, I'll show the React dashboard with real-time detection, launch simulated attacks (SYN Flood, Port Scan), and demonstrate the live packet capture engine detecting them in real time."

---

## Slide 4 — Cross-Dataset Validation & Methodology Refinement

### Heading
**Generalization Testing: CIC-IDS2017 → CSE-CIC-IDS2018**

### Content — Cross-Dataset Results

| Metric | CIC-IDS2017 (Original) | CSE-CIC-IDS2018 (Unseen) | Delta |
|--------|------------------------|--------------------------|-------|
| Accuracy | 99.74% | 77.5% | −22.2% |
| Precision | 99.32% | 96.09% | −3.2% |
| Recall | 99.14% | 14.31% | −84.8% |
| ROC-AUC | 0.9999 | 0.7786 | −0.22 |
| FPR | 0.14% | 0.21% | +0.07% |

### Content — Attack Type Detection on CIC-IDS2018

| Attack Type | Detection Rate |
|-------------|---------------|
| DoS-SlowHTTPTest | **100%** ✅ |
| FTP-BruteForce | **100%** ✅ |
| DoS-Slowloris | 62.3% |
| DoS-GoldenEye | 18.3% |
| Bot, DDOS-HOIC, SSH-BruteForce | 0% ❌ |

### Methodology Refinement (Bullet Points)
- **Finding:** High precision (96%) but very low recall (14.3%) on unseen dataset → model detects attacks accurately when it finds them, but misses most novel attack variants
- **Root Cause:** Feature distribution shift between CIC-IDS2017 and CIC-IDS2018 — new attack types (HOIC, Bot) have different traffic signatures
- **Successfully transferred:** Brute-force and slow DoS patterns generalize well (100% detection)
- **Refinement needed:** Periodic retraining with new attack signatures, domain adaptation techniques, or transfer learning to handle distribution shift
- **FPR remains excellent:** Only 0.21% even on unseen data — the model is conservative and precise

### Speaker Notes
> "To validate generalization, we tested the pipeline — trained entirely on CIC-IDS2017 — against the completely unseen CSE-CIC-IDS2018 dataset. Accuracy dropped to 77.5%, primarily due to a sharp recall drop: the model misses 85% of attacks in the new dataset. However, precision stays high at 96%, meaning when it does flag something, it's almost always correct, and the false positive rate is still just 0.21%. Looking at attack types, brute-force and slow DoS patterns transferred perfectly at 100% detection, but novel attacks like HOIC DDoS and Bot traffic were completely missed — these attack profiles simply don't exist in the training data. This finding refines our methodology: a production deployment would need periodic retraining with updated attack signatures or domain adaptation techniques, which is a standard requirement for any ML-based IDS."

---

## Slide 5 — Challenges Encountered & Solutions

### Heading
**Challenges & Solutions**

### Content — Challenge/Solution Table

| # | Challenge | Impact | Solution |
|---|-----------|--------|----------|
| 1 | **CIC-IDS2017 class imbalance** — 80% benign, some attacks < 0.1% | Models biased toward "normal" | Stratified splitting (70/15/15) to preserve class ratios; ensemble weighting compensates weak models |
| 2 | **GPU training on local hardware** — LSTM & GNN too slow on CPU | Training would take days | Migrated to **Azure ML Studio** (NC6 Tesla K80); created `train_lstm_azure.py` and `train_gnn_azure.py` scripts for cloud training |
| 3 | **Feature engineering for live capture** — Replicating 78 CIC-IDS2017 features from raw packets | Live capture accuracy depends on feature fidelity | Built a 724-line Scapy-based flow aggregator (`live_capture.py`) with bidirectional 5-tuple tracking and IAT/flag/length feature extraction |
| 4 | **GNN graph construction** — How to create meaningful graph structure from flat flow data | GAT needs adjacency matrices | Used destination-port adjacency — flows sharing the same dest port are connected, naturally grouping scan/DDoS patterns |
| 5 | **Cross-dataset generalization gap** — 99.7% → 77.5% on unseen data | Questions real-world viability | Identified root cause (feature distribution shift); documented that periodic retraining is needed; FPR stays low (0.21%) proving the model is safe against false alarms |

### Visual Suggestion
- Use icons for each challenge (⚡ for GPU, 📊 for imbalance, 🌐 for live capture, 🔗 for GNN, 🔄 for generalization)
- Maybe a before/after comparison diagram for the Azure migration challenge

### Speaker Notes
> "Five key challenges defined this project. First, severe class imbalance in CIC-IDS2017 where some attacks make up less than 0.1% of data — we handled this through stratified splitting and the ensemble architecture which lets even the weaker Isolation Forest contribute. Second, training deep learning models locally was impractical, so we migrated LSTM and GNN training to Azure ML Studio with GPU compute. Third, building the live capture engine required replicating all 78 CIC-IDS2017 features from raw packets in real time — this became a 724-line Scapy-based flow aggregator. Fourth, the GNN needed a graph structure from flat flow data — we solved this by connecting flows that share destination ports, which naturally clusters scan and DDoS traffic. Finally, the cross-dataset generalization gap from 99.7% to 77.5% on unseen data is a known challenge in ML-IDS; we documented that periodic retraining is essential, and importantly the false positive rate remained excellent at 0.21%."

---

## 🎬 Video & Live Demo Plan

### Video Recording (2–3 minutes)
Record a screen capture showing the following sequence:

1. **Terminal 1:** Start FastAPI backend → `python -m uvicorn api.server:app --reload`
2. **Terminal 2:** Start React dashboard → `cd dashboard && npm run dev`
3. **Browser:** Show the dashboard — Stats cards, pipeline flow, model metrics
4. **Terminal 3:** Start live capture → `python scripts/live_capture.py` (as admin)
5. **Terminal 4:** Launch SYN Flood attack → `python scripts/attacks/syn_flood.py <target_ip>`
6. **Browser:** Watch dashboard Live Feed tab populate with detected attacks in real-time
7. **Browser:** Show Threats tab filtering attack-only flows
8. **Browser:** Show the Pipeline view with the 4-model architecture visualization

### Live Demo Flow (for faculty)
1. Open dashboard — show 7 views briefly
2. Run `simulate_attacks.py` — demonstrates 5 scenarios (Normal, DDoS, PortScan, SSH, Mixed) using CIC-IDS2017 test data
3. Show live detection results streaming into dashboard
4. Highlight: combined accuracy > individual models
5. Show cross-dataset comparison view (if integrated into dashboard)

### Recording Tools
- **OBS Studio** or **Windows Game Bar** (`Win+G`) for screen recording
- Record at 1080p, export as MP4
- Keep narration concise — focus on detection flow, not code walkthrough

---

## 📋 Tech Stack Summary (for reference on any slide)

| Layer | Technology |
|-------|------------|
| ML/DL | PyTorch 2.x, scikit-learn, Custom GAT |
| Data | pandas, NumPy, MinMaxScaler |
| Backend | FastAPI + Uvicorn (Python 3.11) |
| Frontend | React 19 + Vite 7 + Recharts 3 |
| Packet Analysis | Scapy |
| Cloud Training | Azure ML Studio (GPU NC6, Tesla K80) |
| Dataset | CIC-IDS2017 (2.83M flows, 78 features) |
