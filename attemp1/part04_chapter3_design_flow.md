# CHAPTER 3

# DESIGN FLOW / PROCESS

## 3.1 Evaluation and Selection of Specifications / Features

The design of RINADS required careful evaluation and selection of specifications across three dimensions: the dataset, the feature set, and the technology stack.

### 3.1.1 Dataset Evaluation

Multiple benchmark datasets for intrusion detection were evaluated before selecting CIC-IDS2017:

**Table 3.1: Dataset Comparison for IDS Research**

| Dataset | Year | Size | Attack Types | Features | Limitations |
|:---|:---|:---|:---|:---|:---|
| KDD Cup 1999 | 1999 | 5M records | 4 categories | 41 | Outdated attacks, redundant records, unrealistic distribution |
| NSL-KDD | 2009 | 150K records | 4 categories | 41 | Still based on 1998 traffic; outdated protocol behavior |
| UNSW-NB15 | 2015 | 2.5M records | 9 categories | 49 | Limited attack diversity; synthetic generation artifacts |
| CICIDS2017 | 2017 | 2.83M flows | 14 attack types + benign | 78 | Class imbalance; some rare attacks (Heartbleed: 11 samples) |
| CSE-CIC-IDS2018 | 2018 | 16M+ flows | 14 attack types + benign | 80 | Very large; different feature naming conventions |

**Selected: CIC-IDS2017** — chosen for the following reasons:
1. **Realistic traffic generation:** Captured in a controlled but realistic network environment over 5 days with natural traffic patterns
2. **Comprehensive attack coverage:** 14 distinct attack types across 6 categories (DoS, DDoS, Brute Force, Web Attacks, Infiltration, Botnet)
3. **Rich feature set:** 78 flow-level features extracted by CICFlowMeter, capturing statistical, temporal, and behavioral characteristics
4. **Benchmark status:** Widely used in recent IDS research, enabling direct comparison with published results
5. **Manageable size:** ~2.83 million flows are large enough for deep learning but tractable for training within the project timeline

### 3.1.2 Feature Set Analysis

The CIC-IDS2017 dataset contains 78 features per network flow, which can be categorized as follows:

**Table 3.2: Feature Categories in CIC-IDS2017**

| Category | Count | Example Features | Relevance to IDS |
|:---|:---|:---|:---|
| Packet Counts | 2 | Total Fwd Packets, Total Backward Packets | Flow volume profiling |
| Packet Length Statistics | 12 | Fwd Pkt Len Max/Min/Mean/Std, Bwd Pkt Len stats | Payload size anomaly detection |
| Flow Rates | 4 | Flow Bytes/s, Flow Packets/s, Fwd/Bwd Packets/s | Volumetric attack detection |
| Inter-Arrival Times (IAT) | 14 | Flow IAT Mean/Std/Max/Min, Fwd/Bwd IAT stats | Timing pattern analysis |
| TCP Flags | 12 | FIN/SYN/RST/PSH/ACK/URG/CWE/ECE, directional flags | Protocol state analysis |
| Header/Segment Sizes | 8 | Fwd/Bwd Header Length, Avg Segment Size, Window Size | Protocol anomaly detection |
| Behavioral Metrics | 9 | Down/Up Ratio, Active/Idle Time statistics | Connection behavior profiling |
| Other (Port, Duration, Bulk, Subflow) | 17 | Destination Port, Flow Duration, Bulk/Subflow statistics | Service identification and flow characterization |
| **Total** | **78** | | |

All 78 features are retained for model training, as the ensemble approach allows different models to leverage different feature subsets: Isolation Forest uses all features for statistical anomaly detection, LSTM uses all features in sequence context, GNN uses features with adjacency defined by destination port, and Random Forest's built-in feature importance mechanism automatically identifies the most discriminative features.

### 3.1.3 Technology Stack Selection

**Table 3.3: Technology Stack Selection and Rationale**

| Layer | Selected Technology | Alternatives Considered | Rationale for Selection |
|:---|:---|:---|:---|
| ML/DL Framework | PyTorch 2.x | TensorFlow, JAX | Dynamic computation graphs; pythonic API; strong research community; easier debugging |
| Traditional ML | scikit-learn | XGBoost, LightGBM | Well-documented API; includes Isolation Forest; consistent preprocessing utilities |
| API Backend | FastAPI (Python) | Flask, Django, Node.js | Async support; automatic API documentation (Swagger); Pydantic validation; same language as ML code |
| Frontend | React 19 + Vite 7 | Vue.js, Angular, Svelte | Rich ecosystem; component-based architecture; extensive charting libraries (Recharts) |
| Visualization | Recharts (web), matplotlib/seaborn (training) | D3.js, Chart.js | Recharts integrates natively with React; matplotlib/seaborn are standard for ML research |
| Cloud Training | Azure ML Studio (NC6, Tesla K80 GPU) | AWS SageMaker, Google Colab Pro | Azure student credits available ($100); ML Studio workflow integration; NC6 GPU suitable for project scale |
| Packet Capture | Scapy (Python) | CICFlowMeter (Java), Zeek, tcpdump | Native Python integration; full packet manipulation; cross-platform; no Java dependency |
| Dataset | CIC-IDS2017 | NSL-KDD, UNSW-NB15, CIC-IDS2018 | Benchmark standard; realistic; 78 features; 15 classes; manageable size |

## 3.2 Design Constraints

The system design was subject to the following constraints:

### 3.2.1 Economic Constraints
- **Budget:** Limited to Azure student credits ($100) for cloud GPU training
- **Hardware:** Development and evaluation conducted on a single laptop (no dedicated server infrastructure)
- **Implication:** Model architectures were designed to be lightweight enough for CPU inference during deployment, with GPU used only for training

### 3.2.2 Environmental and Platform Constraints
- **Operating System:** Primary development on Windows 10/11 (Npcap driver required for packet capture)
- **Python Version:** Python 3.10+ required for match/case syntax and modern type hints
- **Node.js Version:** Node.js 18+ required for React 19 and Vite 7 build system
- **Network:** Live capture requires Administrator privileges and Npcap installation

### 3.2.3 Safety and Ethical Constraints
- **Isolated Network:** All live attack simulations performed on an isolated phone hotspot network (private 192.168.x.x IP range), ensuring no external infrastructure is affected
- **No Malicious Payload:** Attack scripts generate network traffic patterns only (SYN packets, connection attempts) without delivering actual exploits or malware
- **Legal Compliance:** All activities conducted within the bounds of the project scope on self-owned devices and networks

### 3.2.4 Professional and Technical Constraints
- **Processing Speed:** Python-based inference is limited to approximately 50–500 flows/second on CPU, which is adequate for demonstration but not for backbone-speed production deployment
- **Feature Alignment:** Live capture features computed by custom Python code may have minor variations from CICFlowMeter-generated training features, potentially affecting live detection accuracy
- **Class Imbalance:** The CIC-IDS2017 dataset is inherently imbalanced (~80% benign), requiring stratified sampling and class weighting to prevent majority-class bias
- **Model Size:** All four models must fit in CPU memory simultaneously (~94 MB total: IF 1.5 MB + LSTM 535 KB + GNN 70 KB + RF 91 MB)

### 3.2.5 Regulatory Constraints
- **Data Privacy:** CIC-IDS2017 is a publicly available anonymized dataset; no personal data is processed
- **GDPR/Privacy:** Live capture on isolated private network; no third-party traffic is captured or stored

## 3.3 Analysis and Feature Finalization Subject to Constraints

Subject to the above constraints, the following feature refinements were made:

1. **Feature Count:** All 78 CIC-IDS2017 features are retained. Unlike dimensionality reduction approaches (PCA, feature selection), retaining all features allows each model to leverage features most relevant to its analysis paradigm. Random Forest's feature importance analysis later confirmed that only ~15–20 features carry most of the discriminative power, but removing the remaining features provides negligible performance improvement while increasing the risk of losing information relevant to specific attack types.

2. **Normalization Strategy:** MinMaxScaler was selected over StandardScaler (z-score normalization) because:
   - MinMaxScaler produces values in a bounded [0, 1] range, which is better suited for neural network inputs
   - The saved min/max values can be directly applied to normalize live capture features
   - Neural networks (LSTM, GNN) with sigmoid/softmax outputs are more numerically stable with [0, 1] inputs

3. **Sequence Length (LSTM):** A sliding window of 10 flows was selected based on empirical analysis: shorter windows (3–5) miss slow attacks, longer windows (50+) increase memory consumption and training time without proportional accuracy gains. A window of 10 captures sufficient temporal context while remaining computationally efficient.

4. **Graph Batch Size (GNN):** Mini-batch graphs of 256 flows were used instead of the full-dataset graph. This allows efficient GPU memory usage during training and enables graph construction at inference time without maintaining a persistent graph structure.

5. **Ensemble Weights:** The model weights (IF: 10%, LSTM: 25%, GNN: 30%, RF: 35%) were determined empirically based on each model's individual ROC-AUC and accuracy on the validation set, not through automated optimization (e.g., grid search over weight space). This simple approach proved sufficient given the wide performance disparity between models.

## 3.4 Design Flow — Alternative Designs

Two alternative system designs were considered before the final architecture was selected:

### 3.4.1 Alternative Design 1: Single-Model IDS

```
Network Traffic → Feature Extraction → Single ML Model → Alert
                                         (e.g., Random Forest)
```

**Description:** Deploy a single high-accuracy model (Random Forest, which achieves 99.3% individually) as the sole detection engine.

**Advantages:**
- Simplest architecture; minimal engineering complexity
- Fastest inference time (single model evaluation per flow)
- Lowest memory footprint (~91 MB for Random Forest alone)

**Disadvantages:**
- Each model type has blind spots: RF treats each flow independently and cannot detect temporal patterns (slow brute force) or coordinated attacks (distributed DDoS from multiple sources)
- No redundancy: if the single model fails to detect an attack type, there is no fallback
- RF misses 18 attacks out of 63,861 test attack flows; these missed attacks may be critical

### 3.4.2 Alternative Design 2: Multi-Pass Heterogeneous Ensemble (RINADS — Selected)

```
Network Traffic → Feature Extraction
                      │
       ┌──────────────┼──────────────┐──────────────┐
       ▼              ▼              ▼              ▼
   Isolation      LSTM +         GNN/GAT        Random
   Forest         Attention                     Forest
   (Score 1)      (Score 2)      (Score 3)      (Score 4)
       │              │              │              │
       └──────────────┴──────────────┴──────────────┘
                      │
              Weighted Average
              (0.10×S1 + 0.25×S2 + 0.30×S3 + 0.35×S4)
                      │
              Threshold ≥ 0.5 → ATTACK
```

**Description:** Combine four fundamentally different model types, each analyzing flows from a unique perspective, and aggregate their scores via weighted averaging.

**Advantages:**
- **Complementary coverage:** Each model catches different attack types that others miss
- **Reduced false positives:** Consensus requirement (weighted score above threshold) filters out individual model errors
- **Multi-class capability:** Random Forest in Pass 4 provides specific attack type identification
- **Graceful degradation:** If one model underperforms on a specific attack type, the other three can still produce a correct verdict
- **Interpretability:** Per-model scores provide transparency into which analysis paradigm contributed to each decision

**Disadvantages:**
- Higher computational cost per flow (4 model evaluations instead of 1)
- Larger memory footprint (all 4 models must be loaded: ~94 MB total)
- More complex engineering: model training, integration, weight calibration, and debugging

## 3.5 Design Selection

**Selected: Alternative Design 2 — Multi-Pass Heterogeneous Ensemble**

The multi-pass design was selected based on the following quantitative and qualitative analysis:

**Table 3.4: Design Alternative Comparison**

| Criterion | Single-Model (RF) | Multi-Pass Ensemble (RINADS) | Winner |
|:---|:---|:---|:---|
| Accuracy | 99.3% | 99.74% | RINADS (+0.44%) |
| Missed Attacks (out of ~8,455) | 18 flows | 73 flows | RF (fewer misses) |
| False Positive Rate | 0.77% | 0.14% | RINADS (5.5× better) |
| ROC-AUC | Not applicable (class probabilities) | 0.9999 | RINADS |
| Temporal Attack Detection | No capability | LSTM captures temporal patterns | RINADS |
| Coordinated Attack Detection | No capability | GNN detects multi-source coordination | RINADS |
| Attack Type Classification | Yes (native) | Yes (via RF in Pass 4) | Tie |
| Inference Speed | ~5,000 flows/sec | ~500 flows/sec | RF (faster) |
| Memory Requirement | ~91 MB | ~94 MB | RF (marginally lower) |
| Per-decision Explainability | Feature importance only | Per-model scores + feature importance | RINADS |

**Decision Rationale:** While the single-model approach offers simplicity and slightly higher inference speed, the multi-pass ensemble achieves a **5.5× improvement in false positive rate** (0.14% vs 0.77%) and demonstrates **complementary coverage** across attack types. The 0.14% FPR represents only 57 false alarms out of 41,545 normal test flows — a dramatic reduction from the 30–40% FPR typical of traditional anomaly-based IDS systems. The increased computational cost per flow (approximately 10× slower) is acceptable for the project's demonstration scope, where processing speed of ~500 flows/sec is more than adequate for real-time dashboard updates.

## 3.6 Implementation Plan / Methodology

### 3.6.1 Data Preprocessing Pipeline Flowchart

```
START
  │
  ▼
[Load 8 CSV files from CIC-IDS2017]
  │ Combined: ~2.83M rows × 79 columns
  ▼
[Clean: Strip column whitespace]
  │
  ▼
[Clean: Remove NaN rows] ──── (~1,358 rows removed)
  │
  ▼
[Clean: Remove Infinity rows] ──── (division-by-zero artifacts)
  │
  ▼
[Clean: Remove duplicate rows] ──── (prevents training bias)
  │
  ▼
[Encode: Label text → integers] ──── (BENIGN=0, DDoS=2, PortScan=10, ...)
  │
  ▼
[Encode: Create binary label] ──── (0=Normal, 1=Attack)
  │
  ▼
[Normalize: MinMaxScaler to [0,1]] ──── (Save min/max to feature_stats.json)
  │
  ▼
[Split: Stratified 70/15/15] ──── (Preserves class proportions)
  │
  ├── train.csv (~1.76M rows, 70%)
  ├── val.csv (~377K rows, 15%)
  └── test.csv (~377K rows, 15%)
  │
  ▼
END (Data ready for model training)
```

### 3.6.2 Multi-Pass Detection Pipeline Algorithm

```
ALGORITHM: RINADS Multi-Pass Detection

INPUT: X = feature matrix (n_flows × 78 features), normalized to [0,1]
OUTPUT: predictions = {is_attack, confidence, attack_type} for each flow

PROCEDURE:
  1. LOAD all 4 trained models into memory
  2. FOR each batch of flows X:
     a. PASS 1 — Isolation Forest:
        scores_IF = 1 - normalize(decision_function(X))    // Invert: lower = more normal
        // Range: [0, 1], higher = more anomalous

     b. PASS 2 — LSTM with Attention:
        FOR i = seq_length to n_flows:
            sequence = X[i-seq_length+1 : i+1]             // Sliding window of 10
            scores_LSTM[i], attention_weights = LSTM(sequence)
        // First (seq_length-1) flows: copy score from first available window

     c. PASS 3 — GNN (GAT):
        FOR each mini-batch of 256 flows:
            adjacency = construct_port_adjacency(batch)     // Same dest port = connected
            scores_GNN[batch], attn = GAT(batch, adjacency)

     d. PASS 4 — Random Forest:
        probabilities = RF.predict_proba(X)                 // Class probabilities
        scores_RF = 1 - P(BENIGN)                           // Attack score
        classes = RF.predict(X)                             // Multi-class prediction

     e. COMBINE — Weighted Average:
        final_score = 0.10 × scores_IF
                    + 0.25 × scores_LSTM
                    + 0.30 × scores_GNN
                    + 0.35 × scores_RF

     f. THRESHOLD:
        is_attack = (final_score ≥ 0.5)
        attack_type = LABEL_MAP[classes]                    // From RF prediction

  3. RETURN {is_attack, final_score, attack_type, per_model_scores}
```

### 3.6.3 Model Architecture Specifications

**Table 3.5: Model Architecture Summary**

| Model | Type | Architecture | Parameters | Training Platform |
|:---|:---|:---|:---|:---|
| Isolation Forest | Unsupervised | 200 random trees, contamination=0.20 | ~200 trees | Local CPU |
| LSTM + Attention | Deep Learning (RNN) | 2-layer LSTM (hidden=64) + Self-Attention + Linear(64→32→1) + Sigmoid | 72,322 | Azure ML Studio (NC6, K80 GPU) |
| GNN (GAT) | Deep Learning (Graph) | Input Projection (78→64) + 2× GAT layers (4 heads) + LayerNorm + Linear(64→32→1) + Sigmoid | 15,873 | Azure ML Studio (NC6, K80 GPU) |
| Random Forest | Supervised Ensemble | 200 decision trees, max_depth=30, class_weight=balanced | ~200 trees | Local CPU |

### 3.6.4 Full System Architecture

```
┌───────────────────────────────────────────────────────────────────┐
│                      DEPLOYMENT ARCHITECTURE                       │
└───────────────────────────────────────────────────────────────────┘

  ┌────────────────┐     ┌────────────────────────────────────────┐
  │ Live Capture   │     │        React 19 Dashboard              │
  │ Engine         │     │  ┌──────────────────────────────────┐  │
  │                │     │  │ Dashboard │ Pipeline │ Models    │  │
  │ Scapy Sniffer  │     │  │ Live Feed │ Threats  │ Capture   │  │
  │ Flow Table     │     │  │ Attacks   │          │           │  │
  │ Feature Extract│     │  └──────────────────────────────────┘  │
  │ Normalizer     │     │  Charts: Recharts (Area, Pie, Bar)    │
  └───────┬────────┘     │  Icons: Lucide React                  │
          │              │  Style: Custom Dark Theme (index.css)  │
          │ HTTP POST    └───────────────┬────────────────────────┘
          │ /detect/batch                │ HTTP GET/POST
          ▼                              ▼
  ┌──────────────────────────────────────────────────────────┐
  │               FastAPI Backend (Port 8000)                 │
  │                                                           │
  │  Endpoints:                                               │
  │  GET  /health, /stats, /models                           │
  │  POST /detect, /detect/batch                             │
  │  POST /simulate/result, GET /simulate/results            │
  │  POST /run/script, GET /run/status, POST /run/stop       │
  │                                                           │
  │  Middleware: CORS (allow all origins)                     │
  │  Schemas: Pydantic request/response models               │
  │  On Startup: Load RINADSPipeline (4 models)              │
  └──────────────────────┬───────────────────────────────────┘
                         │
                         ▼
  ┌──────────────────────────────────────────────────────────┐
  │             RINADSPipeline (detection_pipeline.py)        │
  │                                                           │
  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐    │
  │  │ IF Model │ │ LSTM     │ │ GNN/GAT  │ │ RF Model │    │
  │  │ joblib   │ │ PyTorch  │ │ PyTorch  │ │ joblib   │    │
  │  │ 1.5 MB   │ │ 535 KB   │ │ 70 KB    │ │ 91 MB    │    │
  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘    │
  │                                                           │
  │  Score Aggregation:                                       │
  │  final = 0.10×IF + 0.25×LSTM + 0.30×GNN + 0.35×RF       │
  │  verdict = final ≥ 0.5 → ATTACK                          │
  └──────────────────────────────────────────────────────────┘
```
