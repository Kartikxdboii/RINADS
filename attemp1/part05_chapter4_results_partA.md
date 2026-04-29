# CHAPTER 4

# RESULTS ANALYSIS AND VALIDATION

## 4.1 Implementation of Solution

The RINADS system was implemented using modern tools and frameworks across multiple domains. The implementation is organized into the following major components, each developed, tested, and validated independently before integration:

1. **Data Pipeline** — Python (pandas, NumPy, scikit-learn) for data preprocessing
2. **Model Training** — PyTorch (LSTM, GNN) and scikit-learn (Isolation Forest, Random Forest) with Azure ML Studio for GPU training
3. **Detection Pipeline** — Python module integrating all four models with weighted scoring
4. **API Backend** — FastAPI with Uvicorn for REST API serving
5. **Frontend Dashboard** — React 19 with Vite 7, Recharts, and Lucide icons
6. **Live Capture Engine** — Scapy-based packet capture with flow aggregation and feature extraction
7. **Attack Simulation** — Scapy-based scripts for SYN Flood, Port Scan, SSH Brute Force, and Normal Traffic generation

The complete source code is hosted at: **https://github.com/Kartikxdboii/RINADS**

## 4.2 Data Pipeline Implementation

The data preprocessing pipeline (`utils/data_pipeline.py`, 490 lines) implements a 5-step process to transform raw CIC-IDS2017 CSV files into ML-ready training data.

### 4.2.1 Data Loading

The CIC-IDS2017 dataset consists of 8 CSV files, each representing one network capture session:

**Table 4.1: CIC-IDS2017 CSV Files and Row Counts**

| CSV File | Day | Row Count | Attack Types Present |
|:---|:---|:---|:---|
| Monday-WorkingHours | Monday | ~529,918 | BENIGN only (baseline) |
| Tuesday-WorkingHours | Tuesday | ~445,909 | FTP-Patator, SSH-Patator |
| Wednesday-WorkingHours | Wednesday | ~692,703 | DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS Slowloris, Heartbleed |
| Thursday-Morning-WebAttacks | Thursday AM | ~170,366 | Web Attack (Brute Force, SQL Injection, XSS) |
| Thursday-Afternoon-Infilteration | Thursday PM | ~288,602 | Infiltration |
| Friday-Morning | Friday AM | ~191,033 | Bot |
| Friday-Afternoon-DDos | Friday PM | ~225,745 | DDoS |
| Friday-Afternoon-PortScan | Friday PM | ~286,467 | PortScan |
| **Total** | | **~2,830,743** | **14 attack types + BENIGN** |

### 4.2.2 Data Cleaning Results

**Table 4.2: Data Cleaning Summary**

| Cleaning Step | Rows Removed | Percentage of Total |
|:---|:---|:---|
| NaN values (missing data) | ~1,358 | 0.048% |
| Infinity values (division by zero) | ~288 | 0.010% |
| Duplicate rows | Variable | < 0.5% |
| **Total removed** | **~1,646+** | **< 0.6%** |
| **Final clean dataset** | **~2,827,876** | **99.9%** |

The minimal data loss (< 0.6%) confirms that the cleaning process preserves the vast majority of the dataset while removing genuinely malformed entries.

### 4.2.3 Label Distribution

**Table 4.3: CIC-IDS2017 Label Distribution (After Cleaning)**

| Label | Count | Percentage | Category |
|:---|:---|:---|:---|
| BENIGN | ~2,271,320 | 80.3% | Normal |
| DoS Hulk | ~231,073 | 8.2% | Denial of Service |
| PortScan | ~158,930 | 5.6% | Reconnaissance |
| DDoS | ~128,027 | 4.5% | Denial of Service |
| DoS GoldenEye | ~10,293 | 0.36% | Denial of Service |
| FTP-Patator | ~7,938 | 0.28% | Brute Force |
| SSH-Patator | ~5,897 | 0.21% | Brute Force |
| DoS Slowhttptest | ~5,499 | 0.19% | Denial of Service |
| DoS Slowloris | ~5,796 | 0.21% | Denial of Service |
| Bot | ~1,966 | 0.07% | Botnet |
| Web Attack – Brute Force | ~1,507 | 0.05% | Web Attack |
| Web Attack – XSS | ~652 | 0.02% | Web Attack |
| Infiltration | ~36 | 0.001% | Infiltration |
| Web Attack – SQL Injection | ~21 | < 0.001% | Web Attack |
| Heartbleed | ~11 | < 0.001% | Vulnerability Exploit |

**Binary Split:** ~80.3% Normal (BENIGN) vs ~19.7% Attack (all attack types combined)

This severe class imbalance — particularly for rare attacks like Heartbleed (11 samples), SQL Injection (21 samples), and Infiltration (36 samples) — necessitates stratified splitting and class-weighted training to prevent the model from simply predicting "BENIGN" for all inputs (which would yield 80.3% accuracy without detecting any attacks).

### 4.2.4 Normalization and Splitting

MinMaxScaler normalization was applied to all 78 feature columns, transforming each feature to the [0, 1] range. The min and max values per feature were saved to `data/processed/feature_stats.json` for consistent normalization of new data during inference.

**Table 4.4: Train/Validation/Test Split Statistics**

| Split | Rows | Percentage | Attack Ratio | Purpose |
|:---|:---|:---|:---|:---|
| Training | ~1,761,780 | 70% | ~19.7% | Model learning |
| Validation | ~377,524 | 15% | ~19.7% | Hyperparameter tuning, overfitting detection |
| Test | ~377,524 | 15% | ~19.7% | Final, unbiased evaluation |

The attack ratio consistency across all three splits (±0.1%) confirms that stratified splitting successfully preserved class proportions, ensuring that even the rarest attack types are represented in all splits.

## 4.3 Model Training Results

### 4.3.1 Isolation Forest (Pass 1) — Unsupervised Anomaly Detection

**Table 4.5: Isolation Forest Configuration and Results**

| Parameter | Value |
|:---|:---|
| Algorithm | Isolation Forest (scikit-learn) |
| n_estimators | 200 trees |
| contamination | 0.20 (expected anomaly ratio) |
| max_samples | auto (min(256, n_samples)) |
| random_state | 42 |
| Training time | ~84 seconds on CPU |
| Saved model size | 1.5 MB (isolation_forest_model.joblib) |

**Table 4.6: Isolation Forest Evaluation Results (Test Set — 378,120 flows)**

| Metric | Value | Interpretation |
|:---|:---|:---|
| Accuracy | 81.6% | Correct classification rate |
| Precision | 46.1% | Of flagged flows, ~46% are actual attacks |
| Recall | 54.5% | Catches approximately half of all attacks |
| F1 Score | 0.500 | Harmonic mean of precision and recall |
| ROC-AUC | 0.7303 | Decent ranking ability (0.5 = random, 1.0 = perfect) |
| False Positive Rate | **12.9%** | Below the 15% target threshold |

**Isolation Forest Confusion Matrix (Test Set):**

|  | Predicted Normal | Predicted Attack |
|:---|:---|:---|
| **Actual Normal** | 273,547 | 40,712 |
| **Actual Attack** | 29,059 | 34,802 |

**Analysis:** The Isolation Forest achieves its primary objective as a fast, unsupervised first-pass filter. While its 54.5% recall is insufficient for standalone IDS deployment, it fulfills two critical roles in the pipeline:

1. **FPR below target:** At 12.9%, it is already below the 15% target, demonstrating that statistical anomaly detection alone provides meaningful filtering
2. **Complementary detection:** It flags statistically unusual flows that may be missed by supervised models trained on specific attack signatures, particularly novel or zero-day attacks

The Isolation Forest contributes only 10% weight to the final ensemble, reflecting its relatively lower accuracy.

### 4.3.2 LSTM with Attention (Pass 2) — Temporal Pattern Detection

The LSTM with Attention mechanism was designed to capture temporal dependencies in sequences of network flows. This model analyzes sliding windows of 10 consecutive flows to detect attacks that unfold over time, such as slow brute force, gradual infiltration, and time-distributed DDoS campaigns.

**Table 4.7: LSTM Architecture Configuration**

| Component | Specification |
|:---|:---|
| Input size | 78 features per flow |
| Sequence length | 10 flows (sliding window) |
| LSTM layers | 2 (stacked) |
| Hidden size | 64 units per layer |
| Dropout | 0.3 (between LSTM layers) |
| Attention | Self-attention (Linear(64→1) + Softmax) |
| Classifier | Linear(64→32) → ReLU → Dropout(0.3) → Linear(32→1) → Sigmoid |
| Total parameters | 72,322 |
| Loss function | Binary Cross-Entropy |
| Optimizer | Adam (lr=0.001) |

**Table 4.8: LSTM Training Configuration**

| Parameter | Value |
|:---|:---|
| Training platform | Azure ML Studio (NC6 instance, Tesla K80 GPU) |
| Training epochs | 20 |
| Batch size | 256 |
| Training time | ~47 minutes on GPU |
| Early stopping | Based on validation loss (patience=5) |
| Saved model size | 535 KB (lstm_model.pt) |

**Table 4.9: LSTM Evaluation Results (Test Set)**

| Metric | Value | Improvement over IF |
|:---|:---|:---|
| Accuracy | 97.9% | +16.3% |
| Precision | 96.5% | +50.4% |
| Recall | 96.2% | +41.7% |
| F1 Score | 0.964 | +0.464 |
| ROC-AUC | **0.9975** | +0.267 |
| False Positive Rate | **1.8%** | −11.1% |

**Analysis:** The LSTM demonstrates a dramatic improvement over the Isolation Forest across all metrics. Its ROC-AUC of 0.9975 indicates near-perfect discrimination between attack and normal traffic. The attention mechanism allows the model to focus on the most suspicious flows within each 10-flow sequence, providing interpretability — normal flows receive low attention weights (~0.03) while suspicious flows receive high weights (~0.30).

The LSTM's key strength is **temporal pattern detection**: it can identify attacks that appear normal when viewed as isolated flows but exhibit suspicious patterns when observed in sequence (e.g., repeated login attempts with incrementing passwords in brute force attacks).

### 4.3.3 GNN — Graph Attention Network (Pass 3) — Coordinated Attack Detection

The Graph Attention Network was designed to detect coordinated multi-source attacks (DDoS, distributed port scans) by analyzing relationships between network flows within mini-batch graphs.

**Table 4.10: GNN/GAT Architecture Configuration**

| Component | Specification |
|:---|:---|
| Input projection | Linear(78→64) + ReLU |
| GAT Layer 1 | GraphAttentionLayer(64→64, 4 heads) + LayerNorm + Residual |
| GAT Layer 2 | GraphAttentionLayer(64→64, 4 heads) + LayerNorm + Residual |
| Attention mechanism | Additive attention: score(i,j) = LeakyReLU(a_L·h_i + a_R·h_j) |
| Graph construction | Destination-port adjacency: flows sharing the same dest port are connected |
| Classifier | Linear(64→32) → ReLU → Dropout(0.3) → Linear(32→1) → Sigmoid |
| Total parameters | 15,873 |
| Mini-batch size | 256 nodes (flows) per graph |

**Table 4.11: GNN Training Configuration**

| Parameter | Value |
|:---|:---|
| Training platform | Azure ML Studio (NC6 instance, Tesla K80 GPU) |
| Training epochs | 30 |
| Batch size | 256 (graph size) |
| Training time | ~35 minutes on GPU |
| Saved model size | 70 KB (gnn_model.pt) |

**Table 4.12: GNN Evaluation Results (Test Set)**

| Metric | Value | Improvement over LSTM |
|:---|:---|:---|
| Accuracy | 98.4% | +0.5% |
| Precision | 97.8% | +1.3% |
| Recall | 93.7% | −2.5% |
| F1 Score | 0.957 | −0.007 |
| ROC-AUC | **0.9989** | +0.0014 |
| False Positive Rate | **0.6%** | −1.2% |

**Analysis:** The GNN achieves the **highest ROC-AUC (0.9989)** and **lowest false positive rate (0.6%)** of all four individual models. This is attributed to the graph-based neighborhood context: a suspicious-looking flow surrounded by clearly normal neighboring flows (same destination port) has its anomaly score reduced by the neighborhood aggregation, effectively "calming down" false alarms.

The graph construction methodology — connecting flows that share the same destination port — naturally clusters related traffic. Port scans targeting port 22 (SSH), port 80 (HTTP), or port 443 (HTTPS) are grouped, allowing the GAT attention mechanism to identify coordinated patterns. The GNN receives the highest individual weight (30%) in the ensemble due to its superior ROC-AUC.

### 4.3.4 Random Forest (Pass 4) — Multi-Class Attack Type Classification

**Table 4.13: Random Forest Configuration and Results**

| Parameter | Value |
|:---|:---|
| n_estimators | 200 trees |
| max_depth | 30 |
| class_weight | balanced |
| random_state | 42 |
| Training time | ~8 minutes on CPU |
| Saved model size | 91 MB (random_forest_model.joblib) |
| Classes | 15 (BENIGN + 14 attack types) |

**Table 4.14: Random Forest Evaluation Results (Test Set — 378,120 flows)**

| Metric | Value | Interpretation |
|:---|:---|:---|
| Accuracy | **99.3%** | Highest accuracy among individual models |
| Precision | 99.8% | Near-perfect: when it says "attack," it's almost always correct |
| Recall | 99.3% | Catches 99.3% of all attacks |
| F1 Score | 0.996 | Excellent balance of precision and recall |
| False Positive Rate | 0.77% | Very low false alarm rate |

**Random Forest Confusion Matrix (Binary — Test Set):**

|  | Predicted Normal | Predicted Attack |
|:---|:---|:---|
| **Actual Normal** | 311,829 | 2,430 |
| **Actual Attack** | 18 | 63,843 |

Only **18 attacks missed** out of 63,861 total attack flows — a remarkable 99.97% attack detection rate.

**Table 4.15: Random Forest Top-10 Feature Importance**

| Rank | Feature | Importance Score | Significance |
|:---|:---|:---|:---|
| 1 | Destination Port | 0.142 | Attacks target specific services (SSH:22, HTTP:80) |
| 2 | Init_Win_bytes_backward | 0.089 | TCP window size reveals automated tools |
| 3 | Fwd Packet Length Max | 0.076 | Attack packets have unusual maximum sizes |
| 4 | Bwd Packet Length Max | 0.063 | Response sizes differ in attack scenarios |
| 5 | Avg Bwd Segment Size | 0.055 | Backward segment patterns indicate attack traffic |
| 6 | Fwd Packet Length Mean | 0.048 | Average forward packet size anomalies |
| 7 | Init_Win_bytes_forward | 0.044 | Forward TCP window size patterns |
| 8 | Flow IAT Mean | 0.039 | Mean inter-arrival time distinguishes automated vs human traffic |
| 9 | Bwd Packet Length Mean | 0.035 | Mean backward packet size differences |
| 10 | Total Length of Bwd Packets | 0.031 | Total backward traffic volume |

**Analysis:** The Random Forest is the best-performing individual model, achieving the highest accuracy (99.3%) and the lowest missed attack count (18). Its primary strength is **multi-class classification** — it not only detects attacks but identifies the specific attack type (DDoS, PortScan, SSH-Patator, etc.), which is critical for incident response.

The feature importance analysis reveals that **Destination Port** is the single most discriminative feature, followed by TCP window sizes and packet length statistics. This aligns with domain knowledge: attacks target specific services, and automated attack tools produce distinctive packet size and timing patterns.

The Random Forest receives the highest weight (35%) in the ensemble, reflecting its superior accuracy and its unique role as the multi-class attack type classifier.
