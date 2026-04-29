# RINADS — Recursive Intelligence Network Anomaly Detection System

> A multi-pass machine learning pipeline for real-time network intrusion detection, combining 4 models to achieve **99.74% accuracy** and **0.9999 ROC-AUC**.

---

## 🏗️ Architecture

```
Network Traffic → Data Pipeline → 4-Model Detection → API → Dashboard
                     │
        ┌────────────┼────────────┐
        │            │            │
    CIC-IDS2017   Feature     Train/Val/Test
    (2.83M flows) Extraction   70/15/15 Split
                     │
    ┌────────────────┼────────────────┐
    │                │                │
  Pass 1          Pass 2          Pass 3          Pass 4
  Isolation       LSTM +          GNN             Random
  Forest          Attention       (GAT)           Forest
  (10%)           (25%)           (30%)           (35%)
    │                │                │                │
    └────────────────┴────────────────┴────────────────┘
                         │
                  Weighted Scoring
                  (threshold ≥ 0.5)
                         │
                    FastAPI Server (:8000)
                         │
                    React Dashboard (:5173)
```

## 📊 Results

| Model | Type | Accuracy | FPR | ROC-AUC |
|-------|------|----------|-----|---------|
| Isolation Forest | Unsupervised | 81.6% | 12.9% | 0.730 |
| LSTM + Attention | Deep Learning | 97.9% | 1.8% | 0.9975 |
| GNN (GAT) | Graph Neural Net | 98.4% | 0.6% | 0.9989 |
| Random Forest | Ensemble | 99.3% | 0.77% | — |
| **★ Pipeline** | **Combined** | **99.74%** | **0.14%** | **0.9999** |

### Confusion Matrix (50,000 test flows)

```
Actual Normal:   41,488 correct  |  57 false alarms
Actual Attack:   73 missed       |  8,382 caught
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### Setup
```bash
# Clone and setup
git clone <repo-url> && cd RINADS

# Python environment
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Dashboard
cd dashboard && npm install
```

### Run
```bash
# Terminal 1: Start API server
python -m uvicorn api.server:app --port 8000

# Terminal 2: Start dashboard
cd dashboard && npm run dev
```

Visit:
- **Dashboard**: http://localhost:5173
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

```
RINADS/
├── api/
│   └── server.py              # FastAPI backend (6 endpoints)
├── dashboard/
│   └── src/
│       ├── App.jsx            # React dashboard (5 pages)
│       └── index.css          # Dark theme design system
├── data/
│   ├── raw/                   # Original CIC-IDS2017 CSV files
│   └── splits/                # Train/Val/Test splits
├── models/
│   ├── isolation_forest/      # Pass 1: Unsupervised anomaly detection
│   ├── lstm/                  # Pass 2: LSTM + Attention (temporal)
│   ├── gnn/                   # Pass 3: Graph Attention Network
│   └── random_forest/         # Pass 4: Multi-class classification
├── pipeline/
│   ├── detection_pipeline.py  # Unified 4-model pipeline
│   └── results/               # Evaluation metrics + visualizations
├── preprocessing/
│   └── preprocess.py          # Data cleaning + feature engineering
├── docs/
│   ├── VIVA_PREP.md           # 68 Q&A for project defense
│   └── viva/                  # Detailed Q&A by topic (10 files)
└── README.md
```

## 🔬 Detection Pipeline

Each network flow passes through 4 models sequentially:

1. **Isolation Forest** (10% weight) — Fast statistical screening for outliers
2. **LSTM + Attention** (25% weight) — Temporal pattern detection in sequences
3. **GNN / GAT** (30% weight) — Graph-based coordinated attack detection
4. **Random Forest** (35% weight) — Multi-class attack type classification

Scores are combined via **weighted average**. If score ≥ 0.5, flow is flagged as an attack.

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| ML Models | PyTorch, scikit-learn |
| Data Processing | pandas, NumPy |
| Visualization | matplotlib, seaborn, Recharts |
| API Backend | FastAPI, Uvicorn |
| Frontend | React (Vite), Recharts, Lucide |
| Cloud Training | Azure ML Studio |
| Dataset | CIC-IDS2017 (2.83M network flows) |

## 📖 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Server health check |
| GET | `/stats` | Model performance statistics |
| GET | `/models` | Individual model details |
| POST | `/detect` | Analyze single flow |
| POST | `/detect/batch` | Batch flow analysis |

## 📚 References

- CIC-IDS2017 Dataset: https://www.unb.ca/cic/datasets/ids-2017.html
- Isolation Forest: Liu et al. (2008)
- Graph Attention Networks: Veličković et al. (2018)
- LSTM: Hochreiter & Schmidhuber (1997)

---

*Built as part of MSc Cybersecurity final project — February 2026*
