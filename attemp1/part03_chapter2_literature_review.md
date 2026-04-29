# CHAPTER 2

# LITERATURE REVIEW / BACKGROUND STUDY

## 2.1 Timeline of the Reported Problem

The problem of detecting unauthorized or malicious activity within computer networks has been a subject of academic and industrial research since the inception of networked computing. The following timeline traces the evolution of the intrusion detection problem and the key milestones in the development of countermeasures:

**1980 — The Anderson Report:** James P. Anderson published the seminal technical report "Computer Security Threat Monitoring and Surveillance" for the United States Department of Defense, which is widely recognized as the foundational work that established the concept of automated intrusion detection. Anderson proposed that audit trails of user activity could be analyzed to detect unauthorized access patterns, laying the conceptual groundwork for all subsequent IDS development.

**1987 — The Denning Model:** Dorothy Denning published "An Intrusion-Detection Model" in the IEEE Transactions on Software Engineering, which formalized the theoretical foundation for anomaly-based intrusion detection. Denning proposed a model-independent framework where a system profile is maintained, and deviations from this profile are flagged as potential intrusions. This work is considered the theoretical ancestor of modern anomaly-based IDS.

**1998 — DARPA Intrusion Detection Evaluation:** The MIT Lincoln Laboratory, under contract from the U.S. Defense Advanced Research Projects Agency (DARPA), conducted the first large-scale systematic evaluation of intrusion detection systems using synthetic network traffic data. This evaluation, which produced the KDD Cup 1999 dataset, became one of the most widely used benchmarks in IDS research, despite well-documented limitations including unrealistic traffic profiles and skewed class distributions.

**1998 — Snort Release:** Martin Roesch released Snort, the first widely-adopted open-source network intrusion detection system based on signature matching. Snort rapidly became the de facto standard for signature-based IDS and remains in widespread use, demonstrating both the effectiveness and the fundamental limitations of signature-based detection.

**2001 — NSL-KDD Dataset:** Tavallaee et al. (2009) later proposed the NSL-KDD dataset as an improved version of the original KDD Cup 1999 dataset, addressing issues of redundant records and unrealistic class distributions. While an improvement, NSL-KDD still suffered from outdated attack representations.

**2009 — Suricata Release:** The Open Information Security Foundation (OISF) released Suricata, a multi-threaded IDS/IPS engine designed for high-performance networks. Suricata introduced hardware acceleration and multi-threading capabilities but remained fundamentally signature-based.

**2012 — Deep Learning Revolution:** The success of deep learning in image recognition (AlexNet, ImageNet) sparked intensive research into applying deep neural networks to cybersecurity problems, including intrusion detection. Researchers began exploring Convolutional Neural Networks (CNNs), Recurrent Neural Networks (RNNs), and Autoencoders for network anomaly detection.

**2017 — CIC-IDS2017 Dataset Release:** The Canadian Institute for Cybersecurity at the University of New Brunswick released the CIC-IDS2017 dataset, containing approximately 2.83 million labeled network flows captured in a realistic network topology over 5 days. This dataset, with 78 extracted features and 15 classes (1 benign + 14 attack types), addressed many limitations of earlier datasets and became the new benchmark standard for IDS research. The CIC-IDS2017 dataset is the primary dataset used in this project.

**2018 — CSE-CIC-IDS2018 Dataset:** As a follow-up, the CIC released the CSE-CIC-IDS2018 dataset with additional attack types and updated traffic profiles. This dataset is used in RINADS for cross-dataset generalization testing.

**2020–2025 — AI-Powered IDS Research Explosion:** The period from 2020 to 2025 witnessed an exponential growth in research applying advanced ML techniques to IDS, including ensemble methods, attention mechanisms, graph neural networks, federated learning, and transformer architectures. The emergence of sophisticated attack tools, AI-generated malware, and ransomware-as-a-service platforms has further emphasized the need for intelligent, adaptive detection systems.

## 2.2 Proposed Solutions in Literature

The existing body of IDS research proposes several categories of solutions, each with distinct strengths and limitations:

### 2.2.1 Signature-Based Systems

Signature-based IDS (Snort, Suricata, Zeek/Bro) match network traffic against a database of known attack patterns. Research by Roesch (1999) and Paxson (1999) established the foundations for pattern-matching engines that remain the backbone of commercial IDS deployments.

**Strengths:** Near-zero false positive rates for known attacks; fast, deterministic matching; well-understood operational model.

**Limitations:** Cannot detect zero-day attacks; requires constant signature database updates; vulnerable to evasion through obfuscation, fragmentation, and polymorphism.

### 2.2.2 Statistical Anomaly Detection

Liu et al. (2008) proposed the Isolation Forest algorithm specifically for anomaly detection, based on the insight that anomalies are "few and different" and therefore easier to isolate through random partitioning. Isolation Forest has been widely adopted in network IDS research due to its computational efficiency, unsupervised nature, and ability to handle high-dimensional data.

Lakhina et al. (2004) applied Principal Component Analysis (PCA) to network traffic anomaly detection, demonstrating that volume anomalies (DDoS) could be detected by analyzing the principal components of traffic flow matrices. While effective for volumetric attacks, PCA-based approaches struggle with low-volume, sophisticated intrusions.

### 2.2.3 Supervised Classification

Research by Amor et al. (2004), Zhang and Zulkernine (2006), and Farnaaz and Jabbar (2016) demonstrated the effectiveness of traditional supervised classifiers — Naive Bayes, Decision Trees, Support Vector Machines (SVM), and Random Forest — for network intrusion detection. Farnaaz and Jabbar (2016) specifically reported that Random Forest achieved the highest accuracy among traditional classifiers on NSL-KDD, reaching 99.67% accuracy on a subset of the data.

**Strengths:** High accuracy when sufficient labeled training data is available; interpretable models (especially tree-based methods); ability to classify specific attack types (multi-class).

**Limitations:** Require large quantities of labeled training data; struggle with novel attack variants not represented in training data; treat each flow independently without considering temporal or relational context.

### 2.2.4 Deep Learning Approaches

**LSTM/RNN-based Detection:** Kim et al. (2016), Staudemeyer (2015), and Yin et al. (2017) applied Long Short-Term Memory (LSTM) networks to IDS, leveraging their ability to model temporal dependencies in sequential data. LSTMs can capture patterns that unfold over time, such as slow brute-force attacks, gradual infiltration, and time-distributed DDoS campaigns.

**CNN-based Detection:** Wang et al. (2017) and Zhang et al. (2019) applied Convolutional Neural Networks to network traffic represented as 2D images, achieving competitive results on benchmark datasets. However, the spatial convolution metaphor is less naturally suited to network flow data than temporal or graph-based approaches.

**Autoencoder-based Detection:** Mirsky et al. (2018) proposed Kitsune, an ensemble of autoencoders for unsupervised anomaly detection in network traffic, demonstrating that reconstruction error could serve as an effective anomaly score. Autoencoder-based approaches excel at detecting statistical anomalies but lack the ability to model temporal or relational patterns.

### 2.2.5 Graph Neural Network Approaches

Lo et al. (2022), Zhou et al. (2020), and Bilot et al. (2023) explored the application of Graph Neural Networks (GNNs) to network security, representing network traffic as graphs where nodes represent IP addresses or flows and edges represent communication relationships. Graph Attention Networks (GAT), proposed by Veličković et al. (2018), extend GNNs with attention mechanisms that allow nodes to differentially weight information from their neighbours based on learned importance.

**Strengths:** Can detect coordinated attacks (DDoS, distributed scanning) by analyzing relational patterns; naturally represent network topology; attention mechanisms provide interpretability.

**Limitations:** Computationally expensive; require careful graph construction; limited work specifically on flow-level IDS with GAT.

### 2.2.6 Ensemble and Hybrid Approaches

Researchers including Peddabachigari et al. (2007), Mukherjee and Sharma (2012), and Al-Yaseen et al. (2017) explored combining multiple classifiers through voting, stacking, or cascading architectures. These ensemble approaches consistently demonstrated that combining diverse models improves both accuracy and robustness over individual models.

However, the majority of existing ensemble IDS research combines models of the **same type** (e.g., multiple tree-based classifiers in a Random Forest or gradient boosting ensemble) rather than combining **fundamentally different analysis paradigms** (statistical, temporal, graph-based, and behavioral). This distinction is central to the RINADS contribution.

## 2.3 Bibliometric Analysis

The following table presents a structured bibliometric analysis of key IDS techniques, evaluating their features, effectiveness, and drawbacks:

**Table 2.1: Bibliometric Analysis of IDS Techniques**

| Technique | Representative Work | Key Features | Reported Effectiveness | Drawbacks |
|:---|:---|:---|:---|:---|
| Signature Matching | Roesch (1999) — Snort | Pattern database, rule-based matching | Near-100% on known attacks | Cannot detect zero-day; constant updates |
| Isolation Forest | Liu et al. (2008) | Random partitioning, unsupervised | 85–90% accuracy on KDD | High FPR (10–15%); no attack classification |
| Random Forest | Farnaaz & Jabbar (2016) | Ensemble of decision trees, feature importance | 99.67% on NSL-KDD | No temporal context; overfits to training data patterns |
| LSTM | Yin et al. (2017) | Temporal sequence modeling, gate mechanisms | 97.5% on NSL-KDD | Computationally expensive; requires sequence construction |
| CNN | Wang et al. (2017) | Spatial feature extraction from flow images | 97.8% on NSL-KDD | Unnatural representation of flow data; large model size |
| Autoencoder | Mirsky et al. (2018) — Kitsune | Reconstruction error as anomaly score | 96% on various datasets | Cannot classify attack types; limited to anomaly scoring |
| GNN/GAT | Veličković et al. (2018), Lo et al. (2022) | Graph-based relational analysis, attention | 98%+ on graph-structured IDS data | Requires graph construction; computationally intensive |
| Ensemble (homogeneous) | Peddabachigari et al. (2007) | Combining similar classifiers | 98.5% on KDD | Still limited to one analysis paradigm |
| **Multi-pass heterogeneous (RINADS)** | **This project** | **4 different model types, weighted aggregation** | **99.74% on CIC-IDS2017** | **Requires all 4 models loaded; higher latency per flow** |

## 2.4 Review Summary

The comprehensive literature review reveals the following key findings that directly inform the RINADS design:

1. **No single model type is sufficient.** Statistical models (Isolation Forest) detect volume-based anomalies but miss sophisticated, low-volume attacks. Temporal models (LSTM) capture time-evolving patterns but cannot identify coordinated multi-source attacks. Graph models (GNN/GAT) excel at detecting relational attack patterns but may miss isolated anomalies. Supervised classifiers (Random Forest) achieve the highest individual accuracy but lack generalization to novel attack types.

2. **Ensemble approaches consistently outperform individual models.** Multiple studies demonstrate that combining diverse classifiers improves both accuracy and robustness. However, most existing ensemble work combines models of the **same paradigm** (e.g., multiple tree-based classifiers) rather than models from **different analysis paradigms**.

3. **CIC-IDS2017 is the current benchmark standard.** With 2.83 million flows, 78 features, 15 classes, and realistic traffic profiles, CIC-IDS2017 provides the most comprehensive benchmark for IDS research. Its use enables direct comparison with a large body of published work.

4. **False positive reduction is the primary operational challenge.** While many systems achieve high accuracy in controlled evaluations, high false positive rates (30–40%) in operational deployments remain the critical barrier to practical adoption.

5. **Full-stack deployment is rarely addressed.** Most research focuses on the ML pipeline in isolation. Few works present a complete system including API, frontend, live capture, and attack demonstration capabilities.

## 2.5 Problem Definition

Based on the literature review findings, the specific problem addressed by this project is formally defined as:

**Design, implement, and evaluate a multi-pass heterogeneous ensemble machine learning pipeline for network intrusion detection that combines statistical (Isolation Forest), temporal (LSTM with Attention), graph-based (Graph Attention Network), and behavioral (Random Forest) analysis paradigms, achieving:**

- **Detection accuracy ≥ 94%** on the CIC-IDS2017 benchmark dataset
- **False positive rate ≤ 15%**, significantly below the industry standard of 30–40%
- **Multi-class attack type classification** for 14 distinct attack categories
- **Real-time inference capability** through a REST API backend and interactive dashboard
- **Quantifiable improvement** of the combined ensemble over any individual constituent model

**How it is to be done:**
- Each model is trained independently on the CIC-IDS2017 dataset and produces a normalized score in the range [0, 1]
- The four scores are combined via weighted averaging (weights proportional to individual model performance)
- A threshold of 0.5 on the combined score determines the binary attack/normal verdict
- The Random Forest additionally provides multi-class attack type classification
- The pipeline is served through a FastAPI REST backend, consumed by a React dashboard, and can process live traffic captured via Scapy

**What is NOT to be done:**
- The project does not aim to create novel ML architectures; it uses established, well-understood model types
- The project does not target production-grade performance at backbone network speeds (10+ Gbps)
- The project does not implement encrypted traffic content analysis (payload inspection)
- The project does not develop a commercial-grade enterprise IDS platform

## 2.6 Goals and Objectives

The following goals and objectives define the measurable milestones against which the project outcomes are evaluated:

**Objective 1:** Implement a 5-step data preprocessing pipeline that loads, cleans, encodes, normalizes, and performs stratified splitting of the CIC-IDS2017 dataset into training (70%), validation (15%), and test (15%) sets.

**Objective 2:** Train and evaluate an Isolation Forest model as Pass 1 of the detection pipeline, targeting a false positive rate below 15% for the initial anomaly screening stage.

**Objective 3:** Design, implement, and train an LSTM with Attention mechanism as Pass 2, leveraging GPU compute on Azure ML Studio, and achieve ≥ 95% detection accuracy on temporal pattern analysis.

**Objective 4:** Design, implement, and train a custom Graph Attention Network (GAT) as Pass 3, using destination-port adjacency for graph construction, and achieve ≥ 97% detection accuracy with the lowest false positive rate among all individual models.

**Objective 5:** Train and evaluate a Random Forest classifier as Pass 4 for multi-class attack type classification across all 15 classes, achieving ≥ 99% accuracy on the test set.

**Objective 6:** Integrate all four models into a unified multi-pass detection pipeline with weighted score aggregation, achieving combined accuracy ≥ 94% with false positive rate ≤ 15%.

**Objective 7:** Develop a FastAPI REST backend with at minimum 5 endpoints for health checking, statistics, model information, single-flow detection, and batch detection.

**Objective 8:** Build an interactive React dashboard with at minimum 5 views for system overview, pipeline visualization, model metrics, live detection feed, and threat analysis.

**Objective 9:** Develop a live network packet capture engine using Scapy that captures real-time traffic, extracts 78 CIC-IDS2017 features, and submits them to the detection pipeline via the API.

**Objective 10:** Create at minimum 3 attack simulation scripts for demonstrating real-time detection capabilities during project defense.

**Objective 11:** Conduct cross-dataset generalization testing on the CSE-CIC-IDS2018 dataset to evaluate the pipeline's transferability to unseen network environments.
