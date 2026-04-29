# CHAPTER 1

# INTRODUCTION

## 1.1 Need Identification

The proliferation of networked computing systems and the rapid expansion of internet-connected infrastructure have dramatically increased the attack surface available to cybercriminals, state-sponsored actors, and malicious insiders. According to a report by Cybersecurity Ventures, global cybercrime costs were projected to reach USD 10.5 trillion annually by 2025, up from USD 3 trillion in 2015 — representing the greatest transfer of economic wealth in history. The Check Point Research Global Cyber Attacks Report (2024) documented a 38% increase in global cyberattacks compared to the previous year, with an average organization experiencing over 1,168 weekly attacks.

**Table 1.1: Growth in Global Cyber Threat Landscape**

| Year | Estimated Annual Cost (USD) | Weekly Attacks per Organization | Notable Trend |
|:---|:---|:---|:---|
| 2018 | $3 trillion | ~450 | Rise of crypto-jacking |
| 2020 | $6 trillion | ~700 | Pandemic-driven remote work exploits |
| 2022 | $8 trillion | ~950 | Ransomware-as-a-Service proliferation |
| 2024 | $9.5 trillion | ~1,168 | AI-powered attack automation |
| 2025 | $10.5 trillion (projected) | ~1,300+ | Supply chain and zero-day focus |

In response to these escalating threats, Intrusion Detection Systems (IDS) have become an essential component of any organization's cybersecurity posture. An IDS monitors network traffic and system activities for malicious behaviour or policy violations, serving as an automated security analyst that examines every packet or flow traversing the network.

Traditional IDS deployments fall into two broad categories:

1. **Signature-based IDS (e.g., Snort, Suricata):** These systems maintain a database of known attack signatures — specific byte patterns, protocol anomalies, or rule violations associated with documented attacks. When incoming traffic matches a signature, an alert is triggered. While fast and accurate for known threats, signature-based systems are fundamentally reactive: they cannot detect zero-day attacks, novel malware variants, or sophisticated attack campaigns that evade established patterns. The time lag between a new attack's emergence and the creation and deployment of its signature creates a critical vulnerability window.

2. **Anomaly-based IDS (e.g., ML-based systems):** These systems learn a statistical model of "normal" network behaviour and flag deviations as potential intrusions. Anomaly-based detection can theoretically identify previously unknown attacks — a significant advantage over signature-based approaches. However, existing anomaly-based systems suffer from a critical limitation: **high false positive rates**. Industry reports from Ponemon Institute and Gartner consistently indicate that traditional anomaly-based IDS systems generate false positive rates in the range of 30–40%, resulting in what is commonly termed "alert fatigue" — a phenomenon where security analysts, overwhelmed by thousands of daily false alarms, begin to ignore or deprioritize alerts, potentially missing genuine threats.

The need for a system that combines the strengths of multiple detection paradigms while mitigating the weakness of high false positives is both well-documented and urgent. The following statistics further justify this need:

- The mean time to detect a breach in 2023 was 204 days (IBM Cost of a Data Breach Report), with an additional 73 days to contain it.
- Security Operations Centers (SOCs) report that analysts spend up to 32% of their time investigating false positives (Ponemon Institute, 2023).
- The cybersecurity skills gap reached 3.4 million unfilled positions globally in 2024 (ISC² Workforce Study), making automated, high-accuracy detection systems essential to compensate for human resource constraints.

These statistics and documented reports establish a clear and pressing need for intelligent, automated intrusion detection systems that can deliver both high accuracy and low false positive rates, reducing analyst burden while maintaining comprehensive threat coverage.

## 1.2 Identification of Problem

Based on the need identification outlined above, the broad problem can be stated as follows:

**Existing network intrusion detection systems, whether signature-based or anomaly-based, fail to simultaneously achieve high detection accuracy and low false positive rates when deployed in real-world network environments.**

Specifically, the problem encompasses the following dimensions:

1. **Single-perspective Analysis Limitation:** Current ML-based IDS systems typically rely on a single machine learning model (e.g., a standalone Random Forest or a standalone neural network) to analyze network traffic. A single model can only capture one perspective of network behaviour — for example, statistical anomalies, temporal patterns, or relational structures. No single model can simultaneously excel at detecting all attack types: Isolation Forest excels at statistical outlier detection but misses slow, evolving attacks; LSTMs capture temporal sequences but cannot identify coordinated multi-source attacks; Graph Neural Networks detect relational patterns but may miss isolated anomalies.

2. **High False Positive Rates:** Anomaly-based systems that rely on a single decision boundary inevitably produce a trade-off between detection rate and false alarm rate. Increasing sensitivity to catch more attacks simultaneously increases the number of normal flows misclassified as attacks, generating unsustainable alert volumes for security teams.

3. **Lack of Attack Type Classification:** Many existing systems produce only binary (normal/attack) verdicts without identifying the specific type of attack. This limits the usefulness of alerts for incident response, as the appropriate response action differs significantly between a DDoS attack, a brute-force attempt, and a web application exploit.

4. **Static Model Deployment:** Most deployed IDS solutions use models trained on a fixed dataset and do not incorporate mechanisms for real-time inference on live network traffic, creating a gap between research prototypes and operational deployments.

5. **Limited Generalization:** Models trained on one dataset often fail to generalize to traffic from different network environments, time periods, or attack variants, limiting their practical deployment value.

The problem statement explicitly excludes the development of a complete enterprise-grade commercial IDS platform, real-time processing at backbone network speeds (10+ Gbps), or the creation of novel machine learning architectures. Instead, it focuses on demonstrating that a multi-model ensemble approach can significantly outperform single-model systems in both accuracy and false positive reduction.

## 1.3 Identification of Tasks

To address the identified problem, the project is decomposed into the following distinct tasks, each contributing to a specific aspect of the solution:

**Task 1: Data Acquisition and Preprocessing**
- Acquire and explore the CIC-IDS2017 benchmark dataset (~2.83 million network flows, 78 features, 15 classes)
- Implement a robust data cleaning pipeline to handle missing values (NaN), infinite values, duplicate entries, and inconsistent column naming
- Encode categorical labels into numerical representations suitable for machine learning
- Normalize all features to the [0, 1] range using MinMaxScaler
- Perform stratified splitting into training (70%), validation (15%), and test (15%) sets

**Task 2: Model Development — Pass 1 (Isolation Forest)**
- Implement and train an Isolation Forest model for unsupervised anomaly detection
- Optimize hyperparameters (number of trees, contamination ratio)
- Evaluate performance using accuracy, ROC-AUC, precision, recall, and false positive rate

**Task 3: Model Development — Pass 2 (LSTM with Attention)**
- Design and implement a 2-layer LSTM network with self-attention mechanism using PyTorch
- Create sliding window sequences (length 10) from flow data for temporal analysis
- Train on Azure ML Studio using GPU compute instances
- Evaluate and compare performance against Pass 1

**Task 4: Model Development — Pass 3 (Graph Attention Network)**
- Design and implement a custom Graph Attention Network (GAT) with multi-head attention using PyTorch
- Develop a graph construction methodology using destination-port adjacency
- Train on Azure ML Studio using GPU compute instances
- Evaluate and compare performance against Pass 1 and Pass 2

**Task 5: Model Development — Pass 4 (Random Forest)**
- Implement and train a supervised Random Forest classifier for multi-class attack type classification
- Optimize hyperparameters (number of trees, maximum depth, class weighting)
- Analyze feature importance to identify the most discriminative network flow features
- Evaluate performance with focus on per-class detection rates

**Task 6: Multi-Pass Pipeline Integration**
- Integrate all four models into a unified sequential pipeline
- Implement weighted score aggregation based on individual model performance
- Define the detection threshold and decision logic
- Evaluate the combined pipeline performance on the test set

**Task 7: Cross-Dataset Generalization Testing**
- Test the trained pipeline on the completely unseen CSE-CIC-IDS2018 dataset
- Implement feature harmonization between the two datasets
- Analyze generalization performance and identify strengths/weaknesses

**Task 8: Backend API Development**
- Develop a FastAPI-based REST backend to serve the ML pipeline
- Implement endpoints for single-flow detection, batch detection, model information, health checking, and simulation support
- Integrate CORS middleware for frontend communication

**Task 9: Frontend Dashboard Development**
- Develop a React 19 interactive dashboard with multiple views
- Implement real-time data polling and visualization using Recharts
- Build views for pipeline visualization, model metrics, live detection feed, and threat analysis

**Task 10: Live Capture and Attack Simulation**
- Develop a Scapy-based live network packet capture engine
- Implement flow aggregation, 78-feature extraction, and normalization for live traffic
- Create attack simulation scripts (SYN Flood, Port Scan, SSH Brute Force, Normal Traffic)
- Integrate live detection with the API and dashboard

**Task 11: Documentation and Defense Preparation**
- Prepare comprehensive project documentation (README, architecture docs, viva preparation guide)
- Prepare attack simulation demonstrations for faculty evaluation
- Compile the final project report

## 1.4 Timeline

The project was executed over a 16-week period from January to April 2026, following a phased development approach. The timeline is organized into five major phases:

**Table 1.2: Project Timeline (Gantt Chart Representation)**

| Week | Phase | Component | Status |
|:---|:---|:---|:---|
| 1 | Phase 1: Foundation | Environment Setup + Data Pipeline | ✅ Complete |
| 2 | Phase 1: Foundation | Feature Engineering and Exploration | ✅ Complete |
| 3 | Phase 1: Foundation | Isolation Forest (Pass 1) — Training and Evaluation | ✅ Complete |
| 4 | Phase 1: Foundation | Random Forest (Pass 4) — Training and Evaluation | ✅ Complete |
| 5 | Phase 2: Deep Learning | LSTM Setup and Local Training (Pass 2, Part 1) | ✅ Complete |
| 6 | Phase 2: Deep Learning | LSTM Enhancement + Azure GPU Training (Pass 2, Part 2) | ✅ Complete |
| 7 | Phase 2: Deep Learning | GNN Architecture and Local Testing (Pass 3, Part 1) | ✅ Complete |
| 8 | Phase 2: Deep Learning | GNN/GAT Enhancement + Azure GPU Training (Pass 3, Part 2) | ✅ Complete |
| 9 | Phase 3: Integration | Multi-Pass Pipeline Integration and Evaluation | ✅ Complete |
| 10 | Phase 3: Integration | FastAPI Backend Development | ✅ Complete |
| 11 | Phase 3: Integration | Cross-Dataset Testing + API Refinement | ✅ Complete |
| 12 | Phase 4: Frontend | React Dashboard — Basic Layout and Design System | ✅ Complete |
| 13 | Phase 4: Frontend | Dashboard — Real-time Features and Visualization | ✅ Complete |
| 14 | Phase 4: Frontend | Dashboard — Advanced Features and Polish | ✅ Complete |
| 15 | Phase 5: Polish | Attack Simulation Scripts + Live Capture Engine | ✅ Complete |
| 16 | Phase 5: Polish | Documentation, Demo Preparation, Report Compilation | ✅ Complete |

**Phase 1 (Weeks 1–4): Foundation** — Established the project infrastructure, data processing pipeline, and the two scikit-learn-based models (Isolation Forest and Random Forest). These models served as baselines and bookends of the pipeline.

**Phase 2 (Weeks 5–8): Deep Learning** — Developed the two PyTorch-based deep learning models (LSTM with Attention and Graph Attention Network). Training was migrated to Azure ML Studio for GPU acceleration, reducing training times from projected days to under one hour each.

**Phase 3 (Weeks 9–11): Integration** — Integrated all four models into the unified multi-pass pipeline, developed the FastAPI backend, and conducted cross-dataset generalization testing.

**Phase 4 (Weeks 12–14): Frontend** — Built the React 19 interactive dashboard with dark-themed design system, real-time polling, and comprehensive visualization views.

**Phase 5 (Weeks 15–16): Polish** — Developed live capture engine, attack simulation scripts, comprehensive documentation, and prepared for project defense.

## 1.5 Organization of the Report

This report is organized into five chapters, supplemented by references and appendices, as described below:

**Chapter 1 — Introduction:** Presents the context, need identification, problem statement, task decomposition, project timeline, and report organization. This chapter establishes why RINADS was developed and what it aims to achieve.

**Chapter 2 — Literature Review / Background Study:** Provides a comprehensive review of existing intrusion detection systems, machine learning approaches to network security, and the evolution of IDS from signature-based to AI-driven systems. It includes a bibliometric analysis of key techniques, a summary of findings, the formal problem definition, and specific goals and objectives.

**Chapter 3 — Design Flow / Process:** Details the system design methodology, including the evaluation and selection of features, design constraints, alternative architectures considered, the rationale for the selected multi-pass ensemble design, and the detailed implementation methodology with flowcharts and algorithms.

**Chapter 4 — Results Analysis and Validation:** Presents the comprehensive implementation results, including the data pipeline execution, individual model training outcomes, combined pipeline evaluation metrics, cross-dataset generalization results, API backend validation, dashboard implementation, live capture testing, and overall data validation and interpretation.

**Chapter 5 — Conclusion and Future Work:** Summarizes the project outcomes against stated objectives, discusses deviations from expected results, and proposes directions for future enhancement including transfer learning, real-time stream processing, and production-grade deployment.

**References:** Lists all cited research papers, datasets, frameworks, and tools in standard bibliographic format.

**Appendix A — User Manual:** Provides step-by-step instructions for setting up and running the complete RINADS system, including prerequisites, installation, and usage.

**Appendix B — API Documentation:** Documents all REST API endpoints with request/response formats and examples.

**Appendix C — Source Code Listings:** Contains selected critical source code modules with annotations.
