# RINADS — VIVA Preparation Guide

> **Project:** Recursive Intelligence Network Anomaly Detection System
> **Student:** Kartik Rajput | B.Tech CSE (Cyber Security) | Chandigarh University
> **Status:** Week 1 Complete — Environment Setup & Data Pipeline

---

## Section 1: Project Overview Questions

### Q1: What is RINADS? Explain your project in brief.

**Answer:** RINADS stands for **Recursive Intelligence Network Anomaly Detection System**. It is a machine learning-based Intrusion Detection System (IDS) that uses a **multi-pass approach** — instead of using a single ML model like traditional IDS, it uses **4 specialized models** that analyze network traffic from different perspectives:

1. **Isolation Forest** — Detects statistical anomalies
2. **LSTM** — Analyzes temporal (time-based) patterns
3. **Graph Neural Network** — Detects correlated attacks across multiple sources
4. **Random Forest** — Validates findings against known attack signatures

Each model generates a confidence-weighted score, and these are **aggregated** to produce a final anomaly score (0.0 to 1.0). This reduces false positives from the industry standard of ~35% to below 15%.

### Q2: Why multi-pass instead of a single model?

**Answer:** A single model can only look at network traffic from one angle. For example:
- An Isolation Forest can detect statistical outliers but **cannot** see time-based patterns like slow DDoS attacks
- An LSTM can see temporal patterns but **cannot** correlate attacks coming from multiple IPs simultaneously
- A GNN can detect multi-source correlation but **cannot** validate against known attack signatures

By combining 4 models, each covering a different weakness, we get a **more robust and accurate** detection system. This is similar to how a hospital uses multiple tests (blood test, X-ray, MRI) instead of just one to diagnose a patient.

### Q3: What is the business value of your project?

**Answer:** The key business metric is **false positive reduction**. In industry, traditional IDS systems have a false positive rate of 30-40%, meaning security teams waste significant time investigating false alarms. RINADS aims to reduce this to below 15% while maintaining 94%+ detection accuracy. This directly translates to:
- Reduced analyst fatigue in Security Operations Centers (SOC)
- Faster response to real threats
- Lower operational costs

### Q4: Who are the target users?

**Answer:** Security Operations Centers (SOC), Network Administrators, and Cybersecurity Teams who need real-time network monitoring and threat detection.

---

## Section 2: Dataset Questions

### Q5: What dataset are you using and why?

**Answer:** We use **CICIDS2017** (Canadian Institute for Cybersecurity Intrusion Detection Dataset) because:
1. It contains ~**2.83 million** labeled network flows — large enough for deep learning
2. It covers **14 different attack types** including DDoS, Port Scan, Brute Force, Web Attacks, Infiltration, and Botnet
3. It was generated in a **realistic network environment** with both normal and attack traffic
4. It is a **benchmark dataset** widely used in IDS research, so our results are comparable to published papers
5. Each flow is pre-labeled as BENIGN or a specific attack type — this is essential for supervised learning

### Q6: What is the class distribution in your dataset?

**Answer:** The dataset is **imbalanced**:
- **BENIGN (normal traffic):** ~80.3% (~2.27 million flows)
- **Attack traffic:** ~19.7% (~557,000 flows)
- The ratio is approximately **4:1** (normal : attack)

The rarest attack type is **Heartbleed** with only 11 samples, and the most common attack is **DoS Hulk**.

This imbalance is a real-world characteristic — in actual networks, most traffic IS normal. We handle this during model training using techniques like class weighting and stratified sampling.

### Q7: What are the 14 attack types in your dataset?

**Answer:**

| ID  | Attack Type       | Category         | Day Captured |
| --- | ----------------- | ---------------- | ------------ |
| 1   | Bot               | Botnet           | Friday       |
| 2   | DDoS              | Denial of Service| Friday       |
| 3   | DoS GoldenEye     | Denial of Service| Wednesday    |
| 4   | DoS Hulk          | Denial of Service| Wednesday    |
| 5   | DoS Slowhttptest  | Denial of Service| Wednesday    |
| 6   | DoS slowloris     | Denial of Service| Wednesday    |
| 7   | FTP-Patator       | Brute Force      | Tuesday      |
| 8   | Heartbleed        | Vulnerability    | Wednesday    |
| 9   | Infiltration      | Infiltration     | Thursday     |
| 10  | PortScan          | Reconnaissance   | Friday       |
| 11  | SSH-Patator       | Brute Force      | Tuesday      |
| 12  | Web Attack Brute  | Web Attack       | Thursday     |
| 13  | Web Attack SQL Inj| Web Attack       | Thursday     |
| 14  | Web Attack XSS    | Web Attack       | Thursday     |

### Q8: How many features does each flow have?

**Answer:** Each network flow has **78 numeric features** extracted by CICFlowMeter, including:
- **Packet statistics:** Length (min, max, mean, std) for forward and backward packets
- **Flow statistics:** Duration, bytes/sec, packets/sec
- **Inter-Arrival Time (IAT):** Time between consecutive packets
- **Flag counts:** SYN, FIN, RST, PSH, ACK, URG — these TCP flags indicate connection state
- **Behavioral features:** Down/Up ratio, subflow metrics, active/idle times

---

## Section 3: Data Preprocessing Questions

### Q9: What preprocessing steps did you perform and why?

**Answer:** We built a 5-step pipeline:

1. **Loading** — Combined all 8 CSV files (one per capture session) into a single DataFrame so models can learn from all traffic patterns

2. **Cleaning** — Fixed three critical data quality issues:
   - **NaN values** (missing data) — ML models crash on NaN, so we removed ~1,358 affected rows
   - **Infinity values** — Caused by division-by-zero in flow rate calculations; also crash ML models
   - **Duplicate rows** — Removed to prevent model bias and save memory

3. **Label Encoding** — Converted text labels to integers (BENIGN=0, Bot=1, DDoS=2, etc.) because ML algorithms only work with numerical data. Also created a binary label (0=Normal, 1=Attack) for the Isolation Forest model.

4. **Normalization** — Applied MinMaxScaler to scale all 78 features to [0, 1] range

5. **Stratified Splitting** — Split data into Train (70%), Validation (15%), Test (15%)

### Q10: Why did you normalize the features? What method did you use?

**Answer:** Different features have vastly different scales:
- `Flow Duration` ranges from 0 to 120,000,000 microseconds
- `FIN Flag Count` ranges from 0 to 1

Without normalization, the model gives disproportionate importance to large-scale features simply because their numbers are bigger, not because they're more informative.

We used **MinMaxScaler** which applies the formula:

```
X_normalized = (X - X_min) / (X_max - X_min)
```

This maps every feature to [0, 1]. We save the min/max values in `feature_stats.json` so we can apply the **same** transformation to new data during real-time prediction.

### Q11: Why 70/15/15 split? Why not 80/20?

**Answer:** We use **three sets**, not two:

- **Training set (70%):** The model learns patterns from this data
- **Validation set (15%):** Used **during** training to tune hyperparameters and detect overfitting. The model does NOT learn from this — it's used to check "how well am I doing on unseen data?"
- **Test set (15%):** Used **only once** at the end for final, unbiased evaluation

If we only used train/test (80/20), we'd have no way to tune hyperparameters without contaminating the test set. The validation set acts as a "practice exam" while the test set is the "final exam" the model has never seen.

### Q12: What is stratified splitting and why is it important?

**Answer:** Stratified splitting ensures that each split (train/val/test) maintains the **same proportion** of each class as the original dataset.

For example, if the full dataset has 80% BENIGN and 20% attack, then:
- Train set will also be ~80% BENIGN / ~20% attack
- Validation set will also be ~80% / ~20%
- Test set will also be ~80% / ~20%

This is critical because some attacks are very rare. **Heartbleed has only 11 samples**. Random splitting might accidentally put all 11 into the training set and zero into the test set — then we can't evaluate Heartbleed detection at all. Stratified splitting prevents this by distributing rare samples proportionally.

### Q13: Why did you remove NaN/Inf rows instead of filling them?

**Answer:** In network traffic data, NaN/Inf values typically mean the flow was **incomplete or malformed** — for example, a connection that was established but no data was ever sent, causing a 0/0 division in rate calculations.

These aren't "normal" flows with missing values that we can meaningfully **impute** (fill in). They're fundamentally broken data points. Removing them is safer than guessing values. With ~2.83 million total rows, losing ~1,358 rows (0.05%) has zero impact on model performance.

---

## Section 4: Technical Architecture Questions

### Q14: What is your tech stack?

**Answer:**

| Layer      | Technology                                      |
| ---------- | ----------------------------------------------- |
| ML/DL      | PyTorch (LSTM, GNN), scikit-learn (IF, RF)     |
| Backend    | FastAPI (REST API), Python 3.11                 |
| Frontend   | React 18 + TypeScript, D3.js for visualization |
| Cloud      | Microsoft Azure (Functions, ML Studio, Storage) |
| Database   | Redis (flow history, sessions)                  |
| DevOps     | Docker, GitHub Actions                          |

### Q15: Why Python for backend instead of Java or Node.js?

**Answer:** Python is the **de facto standard** for ML/AI projects because:
1. All major ML libraries (PyTorch, scikit-learn, TensorFlow) are Python-first
2. Seamless integration between ML models and API code — no language bridging needed
3. FastAPI provides high-performance async API capabilities comparable to Node.js
4. Azure has excellent Python SDK support

### Q16: What is a virtual environment and why did you use one?

**Answer:** A virtual environment is an **isolated Python installation** specific to one project. It has its own `pip` and its own packages separate from the system Python.

Why? Different projects may need different versions of the same library. Without virtual environments, installing `pandas 3.0` for RINADS would break another project that requires `pandas 1.0`. Virtual environments prevent this conflict — each project gets its own sandbox.

Command to create: `python -m venv venv`

---

## Section 5: Key Concepts to Know

### What is an Intrusion Detection System (IDS)?

A security tool that monitors network traffic for suspicious activity and known threats. Two main types:
- **Signature-based:** Matches traffic against known attack patterns (like antivirus signatures). Fast but cannot detect new/unknown attacks.
- **Anomaly-based:** Learns "normal" behavior and flags deviations. Can detect unknown attacks but may have higher false positives. **RINADS uses this approach.**

### What is a network flow?

A **bidirectional communication** between two IP addresses characterized by the 5-tuple: Source IP, Destination IP, Source Port, Destination Port, and Protocol. A flow captures the complete conversation between two endpoints.

### What is overfitting?

When a model **memorizes** the training data instead of learning general patterns. It performs excellently on training data but poorly on new, unseen data. Like a student who memorizes exam answers without understanding the subject — they fail when questions are rephrased.

We detect overfitting by comparing training accuracy vs validation accuracy. If training accuracy is 99% but validation is 70%, the model is overfitting.

### What is a false positive in IDS context?

Normal traffic **incorrectly classified as an attack**. High false positive rates cause "alert fatigue" — security analysts start ignoring alerts, potentially missing real attacks. RINADS targets <15% false positive rate.

### What is MinMaxScaler?

A data normalization technique that scales features to a fixed range [0, 1]:
```
X_scaled = (X - X_min) / (X_max - X_min)
```
Useful when features have different scales and you want to prevent large-valued features from dominating the model.

---

## Section 6: Isolation Forest (Pass 1) Questions

### Q17: What is Isolation Forest and how does it work?

**Answer:** Isolation Forest is an **unsupervised anomaly detection algorithm**. The key insight is that anomalies are "few and different" — they are easier to isolate than normal points.

It works by building random decision trees:
1. Randomly pick a feature (e.g., Packet Length)
2. Randomly pick a split value between min and max
3. Split the data into two groups
4. Repeat until each point is alone (isolated)

**Anomalies get isolated in fewer splits** because they have unusual values that stand out. Normal data points need many splits because they blend in with the crowd.

The **path length** (number of splits) becomes the anomaly score. Short path = anomaly. Long path = normal.

### Q18: Why is Isolation Forest the first pass in your pipeline?

**Answer:** Three reasons:
1. **Speed** — It's unsupervised, so it trains fast (84 seconds for 1.76M flows)
2. **Filtering** — It quickly eliminates ~70-80% of obviously normal traffic so that the expensive deep learning models (LSTM, GNN) only analyze suspicious flows
3. **No labels needed** — It doesn't need to know what type of attack something is, just that it's "different"

It acts like the **metal detector at an airport gate** — a fast first check. You still need bag scanners and security guards (the other 3 models) for thorough inspection.

### Q19: What were your Isolation Forest results?

**Answer:** Trained with 200 trees on 1.76 million flows, tested on 378,120 flows.

| Metric | Value | Meaning |
|--------|-------|---------|
| Accuracy | 81.6% | Correct on 81.6% of all flows |
| ROC-AUC | 0.7303 | Decent ranking (1.0 = perfect, 0.5 = random guess) |
| Recall | 54.5% | Catches about half the attacks |
| Precision | 46.1% | Of flagged flows, ~46% are real attacks |
| False Positive Rate | **12.9%** | **Already below our 15% target** |

**Confusion Matrix (Test Set):**
```
                    Predicted Normal   Predicted Attack
Actual Normal          273,547            40,712
Actual Attack           29,059            34,802
```

> Result files:
> - Model: `models/isolation_forest/isolation_forest_model.joblib`
> - Metrics: `models/isolation_forest/results/evaluation_results.json`
> - Charts: `models/isolation_forest/results/isolation_forest_results.png`

### Q20: Is 54.5% recall acceptable? Why or why not?

**Answer:** **Not acceptable as a standalone IDS**, but completely expected for Pass 1. Isolation Forest is a **statistical filter**, not a complete detector. It only looks at feature-level statistics — it cannot:
- Detect slow attacks that unfold over time (that's the LSTM's job)
- Correlate flows from multiple sources like DDoS (that's the GNN's job)
- Match against known attack signatures (that's the Random Forest's job)

When all 4 passes combine their scores with **confidence-weighted aggregation**, the overall system recall targets >94%.

### Q21: What is ROC-AUC and why do you use it?

**Answer:** ROC stands for **Receiver Operating Characteristic**. The ROC curve plots True Positive Rate (recall) vs False Positive Rate at every possible threshold.

AUC (Area Under Curve) summarizes this into one number:
- **1.0** = perfect model (separates all attacks from normal)
- **0.5** = random guessing (no better than a coin flip)
- **Our 0.73** = the model has learned useful patterns but there's room for improvement

We use ROC-AUC because it evaluates ranking quality **across all thresholds**, not just one. This is important in IDS because different SOC teams may want different sensitivity levels.

### Q22: What hyperparameters did you use and why?

**Answer:**
- **n_estimators = 200** — Number of trees. More trees = more stable results but slower. 200 is a good balance.
- **contamination = 0.20** — Tells the model to expect ~20% anomalies (matching our dataset's attack ratio)
- **max_samples = "auto"** — Uses min(256, n_samples) per tree. Small samples create more diverse trees.
- **random_state = 42** — Fixed seed for reproducibility (same results every run)
- **n_jobs = -1** — Uses all CPU cores for parallel training

### Q23: What is the difference between precision and recall? Which matters more in IDS?

**Answer:**
- **Precision** = Of all flows I flagged as attacks, how many were actually attacks?
  - Formula: TP / (TP + FP)
- **Recall** = Of all actual attacks, how many did I catch?
  - Formula: TP / (TP + FN)

In IDS, **recall is more important** because:
- A false positive (FP) = false alarm → wastes analyst time
- A false negative (FN) = missed attack → **security breach!**

Missing a real attack is far worse than a false alarm. So we prioritize catching as many attacks as possible (high recall) even if it means some false alarms.

---

## Section 7: Random Forest (Pass 4) Questions

### Q24: What is Random Forest and how is it different from Isolation Forest?

**Answer:**

| Aspect | Isolation Forest | Random Forest |
|--------|-----------------|---------------|
| Type | Unsupervised | **Supervised** |
| Uses labels? | No | **Yes** (learns from labeled data) |
| Output | Binary (normal/anomaly) | **Multi-class** (identifies specific attack type) |
| Goal | Find "weird" data statistically | **Classify** flows into known attack categories |

Random Forest builds 200 decision trees where each tree learns rules from labeled examples. For prediction, all trees **vote** and majority wins.

### Q25: Why is Random Forest Pass 4 (last) in the pipeline?

**Answer:** It acts as the **final validator**:
1. **Confirms** the attack by matching against learned patterns
2. **Classifies** the specific attack type (DDoS vs PortScan vs Brute Force)
3. **Provides confidence** for the final aggregated decision

### Q26: What were your Random Forest results?

**Answer:** Trained with 200 trees, tested on 378,120 flows.

| Metric | Isolation Forest | Random Forest | Improvement |
|--------|-----------------|---------------|-------------|
| Accuracy | 81.6% | **99.3%** | +17.7% |
| Recall | 54.5% | **99.3%** | +44.8% |
| Precision | 46.1% | **99.8%** | +53.7% |
| FPR | 12.9% | **0.77%** | -12.1% |

**Confusion Matrix (Binary - Test Set):**
```
                    Predicted Normal   Predicted Attack
Actual Normal          311,829            2,430
Actual Attack               18           63,843
```

Only **18 attacks missed** out of 63,861 total.

> Result files:
> - Model: `models/random_forest/random_forest_model.joblib`
> - Metrics: `models/random_forest/results/evaluation_results.json`
> - Charts: `models/random_forest/results/random_forest_results.png`
> - Feature Importance: `models/random_forest/results/feature_importance.json`

### Q27: What is feature importance and what were your top features?

**Answer:** Feature importance measures how useful each feature is for predictions by tracking impurity reduction across all trees.

| Rank | Feature | Why It Matters |
|------|---------|----------------|
| 1 | **Destination Port** | Attacks target specific ports (80, 22, 443) |
| 2 | **Init_Win_bytes_backward** | TCP window size reveals automated tools |
| 3 | **Fwd Packet Length Max** | Attack packets have unusual max sizes |
| 4 | **Bwd Packet Length Max** | Response sizes differ in attacks |
| 5 | **Avg Bwd Segment Size** | Backward segment patterns differ |

### Q28: What is class_weight="balanced" and why did you use it?

**Answer:** Our dataset is 80% BENIGN. Without balancing, the model would just predict "BENIGN" for everything and get 80% accuracy — but catch ZERO attacks. `class_weight="balanced"` makes the model pay MORE attention to rare classes using:
```
weight = n_total_samples / (n_classes * n_samples_in_class)
```

### Q29: Which attack types does your model struggle with?

**Answer:** Struggles with:
- **Web Attacks** (XSS, SQL Injection) — mimic normal HTTP traffic
- **Infiltration** — multi-stage attack that starts normal
- **Heartbleed** — only 11 samples, not enough to learn patterns

This is why we need LSTM (temporal) and GNN (correlation) to catch these subtle attacks.

### Q30: What is the difference between supervised and unsupervised learning?

**Answer:**
- **Supervised:** Uses labeled data. Predicts a known output. Higher accuracy but requires expensive labeled data. (Random Forest, LSTM)
- **Unsupervised:** No labels needed. Finds hidden patterns. Works without labels but can't name specific attacks. (Isolation Forest)

### Q31: What is ensemble learning?

**Answer:** Combining multiple "weak" models into one "strong" model. Random Forest is an ensemble of 200 decision trees. Each may make mistakes, but the **majority vote** is almost always correct. Like asking 200 doctors instead of 1.

### Q32: Why use max_depth=30 instead of unlimited depth?

**Answer:** **Regularization** — limiting complexity to prevent overfitting. Without limits, trees memorize training data. Our train accuracy (99.3%) matches test accuracy (99.3%), confirming **no overfitting**.

---

## Section 8: LSTM with Attention (Pass 2) Questions

### Q33: What is LSTM and why do we need it when Random Forest gets 99.3%?

**Answer:** LSTM (Long Short-Term Memory) reads **sequences** of flows and remembers patterns over time. Random Forest sees each flow independently — LSTM sees 10 consecutive flows as a "story" and detects attacks that develop over time (brute force, slow DDoS, infiltration).

### Q34: How do LSTM gates work?

**Answer:** 3 gates: **Forget** (discard old irrelevant info), **Input** (store new important info), **Output** (report current assessment). All gates are learned during training.

### Q35: What is Attention?

**Answer:** Lets the model focus on the most critical flows in a sequence. Like highlighting key paragraphs in a report. Normal flows get low weights (~0.03), suspicious flows get high weights (~0.30).

### Q36: LSTM Results?

| Metric | Isolation Forest | LSTM+Attention | Random Forest |
|--------|-----------------|----------------|---------------|
| Accuracy | 81.6% | **97.9%** | 99.3% |
| Recall | 54.5% | **96.2%** | 99.3% |
| FPR | 12.9% | **1.8%** | 0.77% |
| ROC-AUC | 0.73 | **0.9975** | — |

Trained on Azure ML Studio (F16s_v2, 16 cores) for 47 minutes. ROC-AUC 0.9975 = near-perfect separation.

### Q37: Why is LSTM lower than RF?

**Answer:** Different tasks — LSTM analyzes temporal sequences (catches time-based attacks), RF analyzes individual flows (catches static patterns). They **complement** each other in the pipeline.

### Q38: Why sequence length 10?

**Answer:** Balance: too short (3-5) misses slow attacks, too long (50+) wastes memory. 10 captures enough temporal context efficiently.

---

## Section 9: GNN (Pass 3) Questions

### Q42: What is GNN and why do we need it?

**Answer:** GNN (Graph Neural Network) analyzes **relationships** between flows. LSTM sees flows over time; GNN sees flows across connections. It connects flows targeting the same destination port to detect coordinated attacks (DDoS).

### Q43: How is the graph built?

**Answer:** Nodes = flows, Edges = same destination port. This creates clusters per service (port 80 group, port 22 group). Message passing lets each flow learn from its neighbors.

### Q44: What is GAT (Graph Attention)?

**Answer:** Like regular attention but across graph neighbors. Each flow asks: "which neighbors are most relevant?" Uses 4 attention heads with additive attention: `score(i,j) = LeakyReLU(a_left^T·h_i + a_right^T·h_j)`.

### Q45: GNN Results?

| Metric | IF | LSTM | **GNN** | RF |
|--------|-----|------|---------|------|
| Accuracy | 81.6% | 97.9% | **98.4%** | 99.3% |
| FPR | 12.9% | 1.8% | **0.6%** | 0.77% |
| ROC-AUC | 0.73 | 0.9975 | **0.9989** | — |

**Standout:** Lowest FPR (0.6%) and highest ROC-AUC (0.9989) of all models.

### Q46: Why lowest FPR?

**Answer:** Graph context reduces false alarms. A suspicious flow surrounded by normal neighbors gets "calmed down" by its neighborhood context.

---

## Section 10: Multi-Pass Pipeline + FastAPI

### Q49: Why combine 4 models?

**Answer:** Each model catches different attacks. RF misses temporal attacks → LSTM catches those. LSTM misses coordinated attacks → GNN catches those. Together, missed attacks drop from 212 → **73** (65% fewer).

### Q50: How does weighted aggregation work?

```
Final Score = 0.10×IF + 0.25×LSTM + 0.30×GNN + 0.35×RF
```

### Q51: Pipeline results?

| Metric | Best Individual | **Pipeline** |
|--------|----------------|-------------|
| Accuracy | 99.3% (RF) | **99.74%** |
| ROC-AUC | 0.9989 (GNN) | **0.9999** |
| Missed attacks | — | Only **73** |

### Q52: What is FastAPI?

**Answer:** Python web framework that serves the ML pipeline as a REST API. Dashboard sends flows via HTTP → API runs 4 models → returns predictions as JSON.

### Q53-Q55: API Endpoints, CORS, /detect flow

See `docs/viva/09_pipeline_api.md` for full details.

---

## Section 11: ML Fundamentals & Metrics

### All Model Metrics Summary (Test Set)

| Model / Stage | Accuracy | Precision | Recall | F1 Score | ROC-AUC | FPR | TP | TN | FP | FN |
|---------------|----------|-----------|--------|----------|---------|-----|----|----|----|----|
| Isolation Forest | 81.55% | 46.09% | 54.50% | 0.4994 | 0.7303 | 12.95% | 34,802 | 273,547 | 40,712 | 29,059 |
| LSTM + Attention | 97.86% | 91.56% | 96.18% | 0.9381 | 0.9975 | 1.80% | 61,418 | 308,591 | 5,660 | 2,442 |
| Graph Neural Network | 98.42% | 96.79% | 93.73% | 0.9524 | 0.9989 | 0.63% | 59,857 | 312,269 | 1,983 | 4,003 |
| Random Forest | 99.32% | 99.76% | 99.32% | 0.9951 | N/A | 0.77% | 63,843 | 311,829 | 2,430 | 18 |
| Multi-Pass Pipeline | **99.74%** | **99.32%** | **99.14%** | **0.9923** | **0.9999** | **0.14%** | 8,382 | 41,488 | 57 | 73 |

**Viva point:** The pipeline gives the best overall balance: very high accuracy and ROC-AUC while keeping false positives extremely low. Random Forest has the highest individual accuracy, but the multi-pass pipeline catches complementary attack patterns from temporal and graph models.

> Note: Random Forest precision, recall, and F1 are weighted multi-class metrics from `models/random_forest/results/evaluation_results.json`. Pipeline counts are from the final pipeline test subset, so its TP/TN/FP/FN totals are smaller than the individual model test sets.

### Q56-Q57: Supervised vs Unsupervised / Accuracy, Precision, Recall, F1

| Metric | Formula | RINADS Pipeline |
|--------|---------|-----------------|
| **Accuracy** | (TP+TN)/Total | 99.74% |
| **Precision** | TP/(TP+FP) | 99.32% |
| **Recall** | TP/(TP+FN) | 99.14% |
| **F1** | 2×P×R/(P+R) | 0.9923 |

### Q58-Q60: Confusion Matrix, ROC-AUC, FPR

- ROC-AUC = 0.9999 (how well model separates attack from normal)
- FPR = 0.14% (only 57 false alarms out of 41,545 normal flows)

### Q61-Q68: Overfitting, Train/Val/Test, Loss, Epochs, Ensemble

See `docs/viva/10_ml_fundamentals.md` for full details (Q56-Q68).

---

## Section 12: Project Status

| Week | Component                      | Status  |
| ---- | ------------------------------ | ------- |
| 1    | Environment + Data Pipeline    | DONE    |
| 3    | Isolation Forest (Pass 1)      | DONE    |
| 4    | Random Forest (Pass 4)         | DONE    |
| 5-6  | LSTM with Attention (Pass 2)   | DONE    |
| 7-8  | Graph Neural Network (Pass 3)  | DONE    |
| 9    | Multi-Pass Pipeline            | DONE    |
| 10   | FastAPI Backend                | DONE    |
| 12-14| React Dashboard                | DONE    |
| 15   | Attack Simulation (Test Data)  | DONE    |
| 16   | Live Capture & Real Attacks    | DONE    |

---

## Section 13: Live Network Capture & Real Attack Demo

### Q69: What is the difference between simulation and live capture in your project?

**Answer:** We have **two demo modes**:

| Mode | Data Source | Purpose |
|------|------------|---------|
| **Simulation** (`simulate_attacks.py`) | Real CIC-IDS2017 **test data** from disk | Prove pipeline accuracy on known-labeled data |
| **Live Capture** (`live_capture.py`) | **Real-time packets** captured from the network | Prove pipeline works on live, never-before-seen traffic |

Simulation proves accuracy against ground truth. Live capture proves the system works in **production-like conditions** — which is the ultimate goal of any IDS.

### Q70: How does the live capture system work? Explain the architecture.

**Answer:** The system has 4 stages:

```
Raw Packets (Scapy) → Flow Aggregation → 78 Feature Extraction → RINADS API
```

1. **Packet Sniffing** — Scapy's `sniff()` captures raw packets on the WiFi interface using Npcap. Runs in a background thread.

2. **Flow Aggregation** — Each packet is grouped into a **bidirectional flow** using the 5-tuple: `(src_ip, dst_ip, src_port, dst_port, protocol)`. We track forward and backward packets separately.

3. **Feature Extraction** — When a flow is exported (after 5s idle timeout or 30s active timeout), we compute all **78 CIC-IDS2017 features**: packet lengths, inter-arrival times, TCP flags, header sizes, active/idle periods, etc.

4. **Normalization + API** — Features are normalized using the **same MinMaxScaler** values from training (`feature_stats.json`), then sent to `POST /detect/batch`.

This mirrors exactly how CICFlowMeter works in the original CIC-IDS2017 pipeline, but implemented in pure Python with Scapy.

### Q71: What is Scapy and why did you use it?

**Answer:** Scapy is a **Python packet manipulation library** that can sniff, forge, and decode network packets at the raw level. We used it because:

1. **Native Python** — No external Java dependencies (unlike CICFlowMeter)
2. **Full control** — We can access every field of every packet (IP headers, TCP flags, window sizes)
3. **Cross-platform** — Works on Windows (with Npcap), Linux, and macOS
4. **Well-documented** — Industry-standard tool used in penetration testing and network research

On Windows, Scapy requires **Npcap** (the Windows packet capture driver) to access raw network traffic. This is because Windows doesn't allow normal programs to see raw packets — Npcap provides a kernel-level driver that enables this.

### Q72: What is Npcap and why is it required?

**Answer:** Npcap is a **packet capture driver** for Windows. It provides a kernel-level interface that allows user-space programs (like our Python script) to capture raw network packets.

Why it's needed:
- **Windows security model** — Normal programs can only see their own network connections. To see ALL packets on the interface (including others' traffic on the same network), you need a kernel driver.
- **Promiscuous mode** — Npcap can put the network interface into promiscuous mode, capturing all packets passing through, not just those addressed to our machine.
- **Admin privileges** — Capturing raw packets requires Administrator rights because you're essentially reading everyone's network traffic.

We install Npcap with **WinPcap API-compatible mode** so that Scapy can use the standard `pcap` API.

### Q73: How do you aggregate packets into flows?

**Answer:** We use a **5-tuple keying** approach:

```python
flow_key = (src_ip, dst_ip, src_port, dst_port, protocol)
```

**Bidirectional flows:** A flow between A→B and B→A is the **same flow**. We normalize the key by sorting — `min(forward, reverse)` — so both directions map to the same flow object.

**Forward vs Backward:** The first packet seen defines the "forward" direction. All subsequent packets are classified as forward (same direction) or backward (reverse direction) by comparing source IP/port.

**Export triggers:**
- **Idle timeout (5s)** — If no packets arrive for 5 seconds, the flow is "complete"
- **Active timeout (30s)** — Force-export long-lived flows (e.g., streaming) to prevent memory buildup
- **Minimum 2 packets** — Single-packet "flows" are noise (ARP, probes)

### Q74: How do you compute the 78 CIC-IDS2017 features from raw packets?

**Answer:** The features fall into 8 categories, all computed from the packet timestamps and sizes:

| Category | Features | Computation |
|----------|----------|-------------|
| **Packet counts** | Total Fwd/Bwd Packets (2) | Count packets per direction |
| **Packet lengths** | Min/Max/Mean/Std for Fwd, Bwd, All (12) | Statistics on `len(pkt)` |
| **Flow rates** | Bytes/s, Packets/s, Fwd/Bwd rates (4) | Totals / duration |
| **Inter-Arrival Times** | Flow/Fwd/Bwd IAT stats (14) | Time gaps between consecutive packets |
| **TCP Flags** | FIN/SYN/RST/PSH/ACK/URG/CWE/ECE (8) + PSH/URG per direction (4) | Extracted from TCP header `flags` field |
| **Header/Segment** | Header lengths, segment sizes, window sizes (8) | From IP + TCP headers |
| **Behavioral** | Down/Up ratio, Active/Idle times (9) | Computed from packet timing patterns |
| **Other** | Port, duration, bulk stats, subflow stats (17) | Direct from headers or same as totals |

The most critical features for detection (from Random Forest feature importance) are **Destination Port**, **Init_Win_bytes_backward** (TCP window size), and **Fwd Packet Length Max**.

### Q75: How do you normalize live features? Why is this critical?

**Answer:** We apply the **exact same MinMaxScaler** that was used during training:

```
X_normalized = (X_raw - X_min_train) / (X_max_train - X_min_train)
```

The min/max values are stored in `data/processed/feature_stats.json` — saved during the data preprocessing phase.

**Why critical?** If we used a different normalization:
- The models were trained on values in [0, 1] with specific distributions
- Feeding un-normalized or differently-normalized values would cause **catastrophic accuracy loss**
- Example: `Flow Duration` ranges from 0 to 120,000,000 μs. Un-normalized, the model sees 120M instead of 1.0 — completely breaking predictions.

**Edge case handling:**
- Live traffic may produce values **outside** the training range (e.g., a very long flow). We **clip** to [0, 1].
- NaN/Infinity values (from division by zero) are replaced with 0.0.

### Q76: What attack scripts did you build and how do they work?

**Answer:** We built 4 Python attack scripts using Scapy:

| Script | Attack Type | How It Works | CIC-IDS2017 Equivalent |
|--------|-------------|-------------|----------------------|
| `syn_flood.py` | **DDoS** | Sends 500 TCP SYN packets from random source ports to a target — overwhelms the target's connection table | DDoS flows in the dataset |
| `port_scan.py` | **PortScan** | Sends SYN probes to ports 1-1024 — maps open services for reconnaissance | PortScan flows |
| `ssh_brute.py` | **SSH-Patator** | Rapid SYN + TCP connections to port 22 — simulates automated password guessing | SSH-Patator flows |
| `normal_traffic.py` | **BENIGN** | HTTP/DNS requests — creates normal baseline for contrast | BENIGN flows |

All attack scripts (except normal_traffic) require **Administrator privileges** because they use Scapy's `send()` to craft raw packets.

### Q77: Why use self-attack (laptop attacks itself) instead of a separate attacker device?

**Answer:** Self-attack mode is the **simplest and most reliable** demo setup:

1. **One device needed** — No coordination between multiple devices
2. **Same network interface** — The sniffer sees all traffic (both generated attacks and responses)
3. **No dependency on target** — The target doesn't need SSH or HTTP running; raw SYN packets are enough to generate detectable flow patterns
4. **Isolated network** — Phone hotspot ensures we never attack any external infrastructure

The pipeline detects flows based on **traffic patterns**, not whether a service actually responds. A SYN flood to port 80 generates the same high-volume, small-packet flow pattern regardless of whether a web server is running.

### Q78: What is the lab network setup for the demo?

**Answer:**

```
      Phone Hotspot ("RINADS_Lab")
      ┌─────────────────────┐
      │  192.168.x.1        │
      └──────────┬──────────┘
                 │ WiFi
      ┌──────────┴──────────┐
      │  Your Laptop         │
      │  192.168.x.y         │
      │                      │
      │  Terminal 1: API      │
      │  Terminal 2: Dashboard│
      │  Terminal 3: Sniffer  │
      │  Terminal 4: Attacks  │
      └─────────────────────┘
```

**Why phone hotspot?**
- **Isolated network** — No real users or infrastructure to affect
- **Private IP range** — 192.168.x.x addresses, not routable on the internet
- **Legal safety** — All traffic stays on our own network
- **Portable** — Works anywhere, no special equipment needed

### Q79: Walk through a complete demo scenario.

**Answer:** A full demo takes ~3-5 minutes:

| Step | Action | What Professor Sees |
|------|--------|---------------------|
| 1 | Start API server | "Loading models... 4 models loaded" |
| 2 | Start dashboard | Dashboard opens with stats |
| 3 | Start sniffer (Admin terminal) | "Sniffing on Wi-Fi..." |
| 4 | Run `normal_traffic.py` | Flows classified as NORMAL (green) |
| 5 | Run `port_scan.py 192.168.x.x` | **PortScan DETECTED** (red alerts) |
| 6 | Run `syn_flood.py 192.168.x.x` | **DDoS DETECTED** (red alerts) |
| 7 | Run `ssh_brute.py 192.168.x.x` | **SSH-Patator DETECTED** (red alerts) |
| 8 | Check dashboard Live Capture tab | Stats: X flows, Y attacks, Z% detection rate |

The sniffer terminal shows colorized per-model scores for each flow batch — professors can see each model's individual contribution to the final verdict.

### Q80: What happens if the live capture doesn't work during the demo?

**Answer:** We have a **fallback system**. The `simulate_attacks.py` script uses real CIC-IDS2017 test data (not live traffic) to demonstrate the exact same pipeline:

- Sends 250 real network flows (5 scenarios: Normal, DDoS, PortScan, SSH, Mixed)
- Shows the same per-model scores and detection results
- Proves the pipeline works on real data, just not "live" captured data

This ensures we can always demonstrate the ML pipeline even if Npcap has driver issues or the network setup fails.

### Q81: How do you handle the feature alignment problem?

**Answer:** The **feature alignment problem** is the biggest technical challenge: our models were trained on CIC-IDS2017 features generated by CICFlowMeter (a Java tool), but our live system computes features using custom Python code.

Our mitigation strategy:
1. **Exact feature ordering** — We compute all 78 features in the exact same order as `feature_columns` in `feature_stats.json`
2. **Same normalization** — We use the same min/max values from training
3. **CIC-IDS2017 documentation** — We followed the exact formulas documented in the CIC-IDS2017 paper for each feature
4. **Value clipping** — Out-of-range values are clipped to [0, 1] to prevent extreme inputs
5. **Bulk features** — Fwd/Bwd Avg Bytes/Bulk, Packets/Bulk, and Bulk Rate are always 0 in most flows (including the training data), so we set them to 0

### Q82: What is the flow export timing and how does it affect detection?

**Answer:** Flows are exported when either:
- **Idle timeout (5 seconds)** — No new packets for 5 seconds → flow is complete
- **Active timeout (30 seconds)** — Flow has been active for 30+ seconds → force export

This creates a **detection latency of 5-30 seconds** — there's a delay between an attack starting and the first detection alert. This is normal and expected in flow-based IDS systems. Real commercial IDS like Suricata and Snort have similar flow reconstruction delays.

**Trade-off:** Shorter timeouts = faster detection but noisier (incomplete flows). Longer timeouts = more accurate features but delayed alerts.

### Q83: What are the limitations of your live capture approach?

**Answer:**
1. **Feature mismatch** — Our features may not be 100% identical to CICFlowMeter's output. Small differences can reduce accuracy on live traffic compared to test data.
2. **Encrypted traffic** — HTTPS/TLS traffic is encrypted. We can still analyze flow-level features (sizes, timing, ports) but cannot inspect payload content.
3. **High-speed networks** — Python/Scapy is slower than C-based sniffers. On very fast networks (10+ Gbps), packets may be dropped.
4. **Not a production IDS** — This is a proof-of-concept. Production systems use kernel-level capture (DPDK, eBPF) and C/Rust for performance.
5. **Self-attack limitations** — Self-generated attacks are clean and predictable. Real-world attacks have more variation.

Despite these limitations, the system successfully demonstrates that our multi-pass ML pipeline can detect attacks in real-time on live traffic — which is the core claim of the project.

---

**Total VIVA Questions: 83 (Sections 1-13)**

---

*Last updated: March 1, 2026*
