# CHAPTER 3: SYSTEM DESIGN AND ARCHITECTURE

## 3.1 System Overview

RINADS (Recursive Intelligence Network Anomaly Detection System) is a multi-pass machine learning pipeline designed for real-time network intrusion detection. The system architecture follows a modular design with clear separation of concerns across data processing, model inference, API services, and user interface layers.

### 3.1.1 Design Principles

The system is built on the following design principles:

**1. Modularity**: Each detection pass is an independent module that can be trained, evaluated, and deployed separately.

**2. Scalability**: The pipeline supports batch processing for offline analysis and streaming for real-time detection.

**3. Extensibility**: New models can be added as additional passes without modifying existing components.

**4. Interpretability**: Each model provides confidence scores and explanations for its predictions.

**5. Production-Readiness**: RESTful API, containerization support, and comprehensive logging enable deployment in enterprise environments.

### 3.1.2 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        RINADS ARCHITECTURE                       │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐
│ Network      │
│ Traffic      │──┐
│ (Packets)    │  │
└──────────────┘  │
                  ▼
         ┌────────────────┐
         │ Packet Capture │ (Scapy / Npcap)
         │ & Flow         │
         │ Aggregation    │
         └────────┬───────┘
                  │ 78 Features
                  ▼
         ┌────────────────┐
         │ Feature        │
         │ Normalization  │ (MinMaxScaler)
         └────────┬───────┘
                  │
                  ▼
    ┌─────────────────────────────────┐
    │   MULTI-PASS DETECTION PIPELINE  │
    │                                  │
    │  ┌──────────────────────────┐   │
    │  │ Pass 1: Isolation Forest │   │ 10% weight
    │  │ (Statistical Screening)  │   │
    │  └──────────┬───────────────┘   │
    │             │                    │
    │  ┌──────────▼───────────────┐   │
    │  │ Pass 2: LSTM + Attention │   │ 25% weight
    │  │ (Temporal Analysis)      │   │
    │  └──────────┬───────────────┘   │
    │             │                    │
    │  ┌──────────▼───────────────┐   │
    │  │ Pass 3: GNN (GAT)        │   │ 30% weight
    │  │ (Graph Correlation)      │   │
    │  └──────────┬───────────────┘   │
    │             │                    │
    │  ┌──────────▼───────────────┐   │
    │  │ Pass 4: Random Forest    │   │ 35% weight
    │  │ (Behavioral Validation)  │   │
    │  └──────────┬───────────────┘   │
    │             │                    │
    │  ┌──────────▼───────────────┐   │
    │  │ Weighted Aggregation     │   │
    │  │ (Threshold = 0.5)        │   │
    │  └──────────┬───────────────┘   │
    └─────────────┼───────────────────┘
                  │
                  ▼
         ┌────────────────┐
         │ FastAPI Server │ (12 REST Endpoints)
         │ (Port 8000)    │
         └────────┬───────┘
                  │ JSON
                  ▼
         ┌────────────────┐
         │ React Dashboard│ (7 Interactive Views)
         │ (Port 5173)    │
         └────────────────┘
```

---

## 3.2 Architecture Design

### 3.2.1 Layered Architecture

The system follows a four-layer architecture:

**Layer 1: Data Acquisition Layer**
- Packet capture using Scapy
- Flow aggregation (5-tuple keying)
- Feature extraction (78 CIC-IDS2017 features)
- Real-time and batch processing modes

**Layer 2: Model Inference Layer**
- Four independent model modules
- Parallel execution for batch processing
- Sequential execution for single-flow analysis
- Model loading and caching

**Layer 3: API Service Layer**
- FastAPI web framework
- RESTful endpoints for detection
- WebSocket support for live streaming
- Authentication and rate limiting (future)

**Layer 4: Presentation Layer**
- React-based web dashboard
- Real-time visualization
- Attack simulation controls
- Model performance monitoring

### 3.2.2 Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     COMPONENT DIAGRAM                        │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────┐
│  Live Capture Engine │
│  (live_capture.py)   │
│  - Scapy sniffer     │
│  - Flow table        │
│  - Feature extractor │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Detection Pipeline  │
│  (detection_pipeline.py)
│  - RINADSPipeline    │
│  - Model loaders     │
│  - Aggregation logic │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  FastAPI Server      │
│  (server.py)         │
│  - /detect           │
│  - /detect/batch     │
│  - /stats            │
│  - /models           │
└──────────┬───────────┘
           │ HTTP/JSON
           ▼
┌──────────────────────┐
│  React Dashboard     │
│  (App.jsx)           │
│  - Dashboard view    │
│  - Pipeline view     │
│  - Models view       │
│  - Live feed         │
│  - Threats view      │
│  - Capture view      │
│  - Attacks view      │
└──────────────────────┘
```

---

## 3.3 Technology Stack

### 3.3.1 Backend Technologies

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Language** | Python | 3.11 | Core implementation |
| **ML Framework** | scikit-learn | 1.3+ | IF, RF models |
| **DL Framework** | PyTorch | 2.0+ | LSTM, GNN models |
| **API Framework** | FastAPI | 0.104+ | REST API server |
| **ASGI Server** | Uvicorn | 0.24+ | Production server |
| **Data Processing** | pandas | 2.1+ | Data manipulation |
| **Numerical** | NumPy | 1.24+ | Array operations |
| **Packet Capture** | Scapy | 2.5+ | Live packet sniffing |
| **Serialization** | joblib | 1.3+ | Model persistence |
| **Visualization** | matplotlib | 3.8+ | Training plots |
| **Visualization** | seaborn | 0.13+ | Statistical plots |

### 3.3.2 Frontend Technologies

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Framework** | React | 19.0 | UI framework |
| **Build Tool** | Vite | 7.0 | Fast dev server |
| **Charts** | Recharts | 3.0 | Data visualization |
| **Icons** | Lucide React | Latest | Icon library |
| **HTTP Client** | Fetch API | Native | API communication |

### 3.3.3 Cloud and DevOps

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Cloud Training** | Azure ML Studio | GPU training (NC6, Tesla K80) |
| **Version Control** | Git + GitHub | Source code management |
| **Environment** | venv | Python virtual environment |
| **Packet Driver** | Npcap | Windows packet capture |

---

## 3.4 Data Flow

### 3.4.1 Training Data Flow

```
Raw Dataset (CIC-IDS2017)
    │
    ├─ 8 CSV files (Monday-Friday)
    │  Total: 2.83M flows
    │
    ▼
Data Pipeline (utils/data_pipeline.py)
    │
    ├─ Load & Concatenate
    ├─ Clean (remove NaN/Inf/duplicates)
    ├─ Encode Labels (15 classes → integers)
    ├─ Normalize (MinMaxScaler → [0,1])
    └─ Stratified Split (70/15/15)
    │
    ▼
Preprocessed Splits
    │
    ├─ train.csv (1.76M flows)
    ├─ val.csv (378K flows)
    └─ test.csv (378K flows)
    │
    ▼
Model Training (4 parallel processes)
    │
    ├─ Isolation Forest → isolation_forest_model.joblib
    ├─ LSTM + Attention → lstm_model.pt
    ├─ GNN (GAT) → gnn_model.pt
    └─ Random Forest → random_forest_model.joblib
```

### 3.4.2 Inference Data Flow

```
Live Network Traffic
    │
    ▼
Packet Capture (Scapy)
    │
    ├─ Sniff packets on interface
    ├─ Group by 5-tuple (src_ip, dst_ip, src_port, dst_port, protocol)
    └─ Bidirectional flow tracking
    │
    ▼
Flow Aggregation
    │
    ├─ Forward/Backward packet separation
    ├─ Timeout: 5s idle / 30s active
    └─ Minimum 2 packets per flow
    │
    ▼
Feature Extraction (78 features)
    │
    ├─ Packet counts, lengths (min/max/mean/std)
    ├─ Inter-Arrival Times (IAT)
    ├─ TCP flags (SYN/FIN/RST/PSH/ACK/URG)
    ├─ Flow rates (bytes/s, packets/s)
    └─ Header lengths, window sizes
    │
    ▼
Feature Normalization
    │
    └─ Apply training MinMaxScaler (feature_stats.json)
    │
    ▼
Detection Pipeline
    │
    ├─ Pass 1: IF score (0-1)
    ├─ Pass 2: LSTM score (0-1)
    ├─ Pass 3: GNN score (0-1)
    ├─ Pass 4: RF score (0-1)
    │
    ▼
Weighted Aggregation
    │
    └─ Final Score = 0.10×IF + 0.25×LSTM + 0.30×GNN + 0.35×RF
    │
    ▼
Classification
    │
    ├─ Score ≥ 0.5 → ATTACK (+ attack type from RF)
    └─ Score < 0.5 → NORMAL
    │
    ▼
API Response (JSON)
    │
    └─ { is_attack, confidence, attack_type, scores }
    │
    ▼
Dashboard Visualization
```

---

## 3.5 Component Interaction

### 3.5.1 Sequence Diagram: Single Flow Detection

```
User → Dashboard → API → Pipeline → Models → API → Dashboard → User

1. User uploads flow features via dashboard
2. Dashboard sends POST /detect with 78 features
3. API validates request schema (Pydantic)
4. API calls pipeline.predict(X)
5. Pipeline loads 4 models (if not cached)
6. Pipeline runs Pass 1 (IF) → score_1
7. Pipeline runs Pass 2 (LSTM) → score_2
8. Pipeline runs Pass 3 (GNN) → score_3
9. Pipeline runs Pass 4 (RF) → score_4 + attack_type
10. Pipeline computes weighted score
11. Pipeline applies threshold (0.5)
12. Pipeline returns { is_attack, confidence, attack_type, scores }
13. API formats JSON response
14. Dashboard displays result with color coding
```

### 3.5.2 Sequence Diagram: Live Capture

```
Sniffer → FlowTable → Extractor → API → Dashboard

1. Sniffer thread captures packets (Scapy)
2. Each packet added to FlowTable (5-tuple key)
3. Export thread checks timeouts every 1s
4. Flow timeout triggers feature extraction
5. Extractor computes 78 features
6. Extractor normalizes features
7. Extractor sends POST /detect/batch to API
8. API runs pipeline on batch
9. API returns detection results
10. Sniffer prints colored output to terminal
11. Sniffer pushes results to /simulate/result
12. Dashboard polls /simulate/results every 2s
13. Dashboard updates live feed table
```

---

## 3.6 Deployment Architecture

### 3.6.1 Development Environment

```
Developer Laptop (Windows 11)
    │
    ├─ Python 3.11 + venv
    ├─ Node.js 18 + npm
    ├─ Npcap (packet capture driver)
    │
    ├─ Terminal 1: API Server (port 8000)
    ├─ Terminal 2: Dashboard (port 5173)
    ├─ Terminal 3: Live Capture (Admin)
    └─ Terminal 4: Attack Scripts (Admin)
```

### 3.6.2 Cloud Training Environment

```
Azure ML Studio
    │
    ├─ Compute: NC6 (6 vCPUs, 56 GB RAM, Tesla K80 GPU)
    ├─ Storage: Azure Blob (train/val/test CSVs)
    │
    ├─ LSTM Training: 47 minutes (15 epochs)
    └─ GNN Training: 52 minutes (15 epochs)
```

### 3.6.3 Demo Network Topology

```
Phone Hotspot (192.168.43.1)
    │
    └─ WiFi (RINADS_Lab)
        │
        └─ Laptop (192.168.43.x)
            │
            ├─ API Server (localhost:8000)
            ├─ Dashboard (localhost:5173)
            ├─ Sniffer (captures on WiFi interface)
            │
            └─ Attack Scripts (target: 192.168.43.x)
                ├─ SYN Flood
                ├─ Port Scan
                ├─ SSH Brute Force
                └─ Normal Traffic
```

---

## 3.7 Security Considerations

### 3.7.1 API Security

- **CORS**: Currently allows all origins (development mode)
- **Rate Limiting**: Not implemented (future work)
- **Authentication**: Not implemented (future work)
- **Input Validation**: Pydantic schemas enforce type safety

### 3.7.2 Packet Capture Security

- **Admin Privileges**: Required for raw packet access
- **Isolated Network**: All demos on private hotspot
- **No External Attacks**: Scripts only target local network
- **Ethical Use**: System designed for defensive purposes only

---

**End of Chapter 3**

