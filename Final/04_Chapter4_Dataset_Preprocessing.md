# CHAPTER 4: DATASET AND PREPROCESSING

## 4.1 CIC-IDS2017 Dataset

### 4.1.1 Dataset Overview

The CIC-IDS2017 dataset, created by the Canadian Institute for Cybersecurity at the University of New Brunswick, is a modern benchmark dataset for intrusion detection research. It addresses limitations of older datasets (KDD Cup 99, NSL-KDD) by providing:

- **Realistic Traffic**: Captured in a controlled but realistic network environment
- **Modern Attacks**: Includes contemporary attack types (2017)
- **Comprehensive Coverage**: 5 days of capture (Monday-Friday)
- **Rich Features**: 78 statistical features per flow extracted using CICFlowMeter
- **Labeled Data**: Every flow labeled as BENIGN or specific attack type

**Dataset Statistics:**
- **Total Flows**: 2,830,743
- **Benign Flows**: 2,273,097 (80.3%)
- **Attack Flows**: 557,646 (19.7%)
- **Attack Types**: 14 distinct categories
- **Capture Period**: July 3-7, 2017
- **Network**: Simulated enterprise environment with 25 users

### 4.1.2 Capture Methodology

The dataset was generated using the following setup:

**Network Infrastructure:**
- Victim network: 172.16.0.0/16 (205 PCs, 5 departments)
- Attacker machines: External network
- Firewall, routers, switches simulating enterprise topology

**Traffic Generation:**
- Normal traffic: HTTP, HTTPS, FTP, SSH, email protocols
- User behavior: Web browsing, email, file transfers
- Attack traffic: Coordinated attacks from external machines

**Feature Extraction:**
- CICFlowMeter tool analyzes bidirectional flows
- Computes 78 statistical features per flow
- Exports to CSV format

---

## 4.2 Attack Types and Distribution

### 4.2.1 Attack Categories

| ID | Attack Type | Category | Day | Count | % of Attacks |
|----|-------------|----------|-----|-------|--------------|
| 0 | BENIGN | Normal | All | 2,273,097 | — |
| 1 | Bot | Botnet | Friday | 1,966 | 0.35% |
| 2 | DDoS | Denial of Service | Friday | 41,835 | 7.50% |
| 3 | DoS GoldenEye | Denial of Service | Wednesday | 10,293 | 1.85% |
| 4 | DoS Hulk | Denial of Service | Wednesday | 231,073 | 41.44% |
| 5 | DoS Slowhttptest | Denial of Service | Wednesday | 5,499 | 0.99% |
| 6 | DoS slowloris | Denial of Service | Wednesday | 5,796 | 1.04% |
| 7 | FTP-Patator | Brute Force | Tuesday | 7,938 | 1.42% |
| 8 | Heartbleed | Vulnerability | Wednesday | 11 | 0.002% |
| 9 | Infiltration | Infiltration | Thursday | 36 | 0.006% |
| 10 | PortScan | Reconnaissance | Friday | 158,930 | 28.50% |
| 11 | SSH-Patator | Brute Force | Tuesday | 5,897 | 1.06% |
| 12 | Web Attack - Brute Force | Web Attack | Thursday | 1,507 | 0.27% |
| 13 | Web Attack - SQL Injection | Web Attack | Thursday | 21 | 0.004% |
| 14 | Web Attack - XSS | Web Attack | Thursday | 652 | 0.12% |

### 4.2.2 Class Imbalance

The dataset exhibits significant class imbalance:

**Majority Classes:**
- BENIGN: 80.3% of total
- DoS Hulk: 8.2% of total (41.4% of attacks)
- PortScan: 5.6% of total (28.5% of attacks)

**Minority Classes:**
- Heartbleed: 11 samples (0.0004% of total)
- Infiltration: 36 samples (0.001% of total)
- Web Attack SQL Injection: 21 samples (0.0007% of total)

**Handling Strategy:**
- Stratified splitting preserves class ratios
- Random Forest uses class_weight="balanced"
- Evaluation metrics: weighted precision/recall

---

## 4.3 Feature Engineering

### 4.3.1 Feature Categories

The 78 features are organized into 8 categories:

**1. Basic Flow Features (5)**
- Destination Port
- Flow Duration
- Total Fwd Packets
- Total Backward Packets
- Total Length of Fwd Packets

**2. Packet Length Statistics (12)**
- Fwd/Bwd Packet Length Max/Min/Mean/Std
- Flow Bytes/s, Flow Packets/s

**3. Inter-Arrival Time (IAT) Statistics (14)**
- Flow IAT Mean/Std/Max/Min
- Fwd IAT Total/Mean/Std/Max/Min
- Bwd IAT Total/Mean/Std/Max/Min

**4. TCP Flags (12)**
- FIN Flag Count, SYN Flag Count, RST Flag Count
- PSH Flag Count, ACK Flag Count, URG Flag Count
- CWE Flag Count, ECE Flag Count
- Fwd/Bwd PSH Flags, Fwd/Bwd URG Flags

**5. Header and Segment Sizes (8)**
- Fwd/Bwd Header Length
- Fwd/Bwd Avg Segment Size
- Init_Win_bytes_forward/backward
- act_data_pkt_fwd, min_seg_size_forward

**6. Flow Rates (4)**
- Down/Up Ratio
- Average Packet Size
- Avg Fwd Segment Size
- Avg Bwd Segment Size

**7. Active/Idle Times (6)**
- Active Mean/Std/Max/Min
- Idle Mean/Std/Max/Min

**8. Bulk and Subflow Features (17)**
- Fwd/Bwd Avg Bytes/Bulk, Packets/Bulk, Bulk Rate
- Subflow Fwd/Bwd Packets/Bytes

### 4.3.2 Feature Importance (from Random Forest)

Top 15 most discriminative features:

| Rank | Feature | Importance | Interpretation |
|------|---------|------------|----------------|
| 1 | Destination Port | 0.1842 | Attacks target specific ports (80, 22, 443) |
| 2 | Init_Win_bytes_backward | 0.0623 | TCP window size reveals automated tools |
| 3 | Fwd Packet Length Max | 0.0487 | Attack packets have unusual max sizes |
| 4 | Bwd Packet Length Max | 0.0431 | Response sizes differ in attacks |
| 5 | Avg Bwd Segment Size | 0.0389 | Backward segment patterns differ |
| 6 | Flow Duration | 0.0367 | Attacks have characteristic durations |
| 7 | Fwd IAT Total | 0.0341 | Inter-arrival time patterns |
| 8 | Bwd IAT Total | 0.0329 | Backward timing patterns |
| 9 | Flow Bytes/s | 0.0312 | Attack traffic has distinct rates |
| 10 | Total Fwd Packets | 0.0298 | Packet count anomalies |
| 11 | Fwd Packet Length Mean | 0.0287 | Mean packet size patterns |
| 12 | Bwd Packet Length Mean | 0.0276 | Backward packet sizes |
| 13 | Flow IAT Mean | 0.0265 | Overall timing patterns |
| 14 | Total Length of Fwd Packets | 0.0254 | Total forward bytes |
| 15 | Fwd Header Length | 0.0243 | Header size anomalies |

---

## 4.4 Data Cleaning

### 4.4.1 Data Quality Issues

**Issue 1: Missing Values (NaN)**
- Cause: Division by zero in rate calculations (e.g., bytes/s when duration = 0)
- Affected rows: 1,358 (0.048% of dataset)
- Solution: Remove rows with NaN values

**Issue 2: Infinity Values**
- Cause: Division by zero in flow rate features
- Affected rows: 847 (0.030% of dataset)
- Solution: Remove rows with Inf/-Inf values

**Issue 3: Duplicate Rows**
- Cause: Repeated packet captures or flow export errors
- Affected rows: 2,134 (0.075% of dataset)
- Solution: Remove exact duplicates

**Issue 4: Column Name Whitespace**
- Cause: CSV export formatting
- Solution: Strip leading/trailing whitespace from column names

### 4.4.2 Cleaning Pipeline

```python
def clean_data(df):
    # Strip column names
    df.columns = df.columns.str.strip()
    
    # Remove NaN
    before = len(df)
    df = df.dropna()
    print(f"Removed {before - len(df)} rows with NaN")
    
    # Remove Inf
    before = len(df)
    df = df.replace([np.inf, -np.inf], np.nan).dropna()
    print(f"Removed {before - len(df)} rows with Inf")
    
    # Remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    print(f"Removed {before - len(df)} duplicate rows")
    
    return df
```

**Result**: 2,830,743 → 2,826,404 flows (99.85% retained)

---

## 4.5 Normalization

### 4.5.1 Why Normalize?

Features have vastly different scales:
- `Flow Duration`: 0 to 120,000,000 microseconds
- `FIN Flag Count`: 0 to 1
- `Destination Port`: 0 to 65535

Without normalization:
- Models give disproportionate weight to large-scale features
- Gradient descent converges slowly
- Distance-based algorithms (k-NN) fail

### 4.5.2 MinMaxScaler

Formula:
```
X_normalized = (X - X_min) / (X_max - X_min)
```

Maps all features to [0, 1] range.

**Advantages:**
- Preserves zero values
- Bounded output range
- Interpretable (0 = minimum, 1 = maximum)

**Implementation:**
```python
from sklearn.preprocessing import MinMaxScaler

scaler = MinMaxScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)
X_test_scaled = scaler.transform(X_test)

# Save scaler parameters for live inference
feature_stats = {
    'min': scaler.data_min_.tolist(),
    'max': scaler.data_max_.tolist(),
    'feature_names': feature_cols
}
```

**Critical**: Same scaler must be applied to live traffic using saved min/max values.

---

## 4.6 Train-Validation-Test Split

### 4.6.1 Stratified Splitting

**Why Stratified?**
- Preserves class distribution across splits
- Ensures rare attacks (Heartbleed: 11 samples) appear in all splits
- Prevents train/test distribution mismatch

**Split Ratios:**
- Training: 70% (1,978,483 flows)
- Validation: 15% (423,961 flows)
- Test: 15% (423,960 flows)

**Implementation:**
```python
from sklearn.model_selection import train_test_split

# First split: 70% train, 30% temp
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.30, stratify=y, random_state=42
)

# Second split: 15% val, 15% test
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=42
)
```

### 4.6.2 Split Statistics

**Training Set (70%):**
- Total: 1,978,483 flows
- BENIGN: 1,591,168 (80.4%)
- Attacks: 387,315 (19.6%)
- Used for: Model training

**Validation Set (15%):**
- Total: 423,961 flows
- BENIGN: 340,965 (80.4%)
- Attacks: 82,996 (19.6%)
- Used for: Hyperparameter tuning, early stopping

**Test Set (15%):**
- Total: 423,960 flows
- BENIGN: 340,964 (80.4%)
- Attacks: 82,996 (19.6%)
- Used for: Final unbiased evaluation

### 4.6.3 Verification

Class distribution preserved:

| Class | Full Dataset | Train | Val | Test |
|-------|--------------|-------|-----|------|
| BENIGN | 80.4% | 80.4% | 80.4% | 80.4% |
| DoS Hulk | 8.2% | 8.2% | 8.2% | 8.2% |
| PortScan | 5.6% | 5.6% | 5.6% | 5.6% |
| DDoS | 1.5% | 1.5% | 1.5% | 1.5% |
| ... | ... | ... | ... | ... |

---

## 4.7 Data Pipeline Summary

**Input**: 8 CSV files (2.83M flows, 80 columns)

**Output**: 3 preprocessed files
- `train.csv`: 1.78 GB, 1,978,483 rows, 81 columns (78 features + 3 labels)
- `val.csv`: 381 MB, 423,961 rows
- `test.csv`: 381 MB, 423,960 rows

**Metadata Files:**
- `label_mapping.json`: 15 attack classes → integer encoding
- `feature_stats.json`: MinMaxScaler parameters (min/max per feature)

**Processing Time**: ~12 minutes on standard laptop (i7, 16GB RAM)

**Code**: `utils/data_pipeline.py` (490 lines)

---

**End of Chapter 4**

