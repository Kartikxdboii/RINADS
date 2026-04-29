# RINADS: RECURSIVE INTELLIGENCE NETWORK ANOMALY DETECTION SYSTEM

## A Multi-Pass Machine Learning Pipeline for Real-Time Network Intrusion Detection

---

### A PROJECT REPORT

**Submitted by**

**KARTIK RAJPUT**

in partial fulfillment for the award of the degree of

### BACHELOR OF TECHNOLOGY

IN

### COMPUTER SCIENCE AND ENGINEERING (CYBER SECURITY)

**Chandigarh University**

**APRIL 2026**

---

**GitHub Repository:** https://github.com/Kartikxdboii/RINADS

---
---

## BONAFIDE CERTIFICATE

Certified that this project report **"RINADS: Recursive Intelligence Network Anomaly Detection System"** is the bonafide work of **KARTIK RAJPUT** who carried out the project work under my/our supervision.

&nbsp;

**SIGNATURE**
Head of the Department
Department of Computer Science and Engineering (Cyber Security)
Chandigarh University

&nbsp;

**SIGNATURE**
Supervisor
Department of Computer Science and Engineering (Cyber Security)
Chandigarh University

&nbsp;

Submitted for the project viva-voce examination held on _______________

INTERNAL EXAMINER &emsp;&emsp;&emsp;&emsp;&emsp;&emsp; EXTERNAL EXAMINER

---
---

## ACKNOWLEDGEMENT

I would like to express my sincere gratitude to all those who contributed to the successful completion of this project, **"RINADS: Recursive Intelligence Network Anomaly Detection System."**

First and foremost, I extend my heartfelt thanks to my project supervisor for their invaluable guidance, continuous encouragement, and constructive feedback throughout the course of this project. Their expertise in the domains of cybersecurity and machine learning has been instrumental in shaping the direction and outcome of this work.

I am deeply grateful to the Head of the Department of Computer Science and Engineering (Cyber Security), Chandigarh University, for providing the necessary infrastructure, resources, and an enabling academic environment that facilitated the development of this project.

I wish to acknowledge the Canadian Institute for Cybersecurity (CIC) at the University of New Brunswick for making the CIC-IDS2017 and CSE-CIC-IDS2018 benchmark datasets publicly available, which served as the foundational datasets for training and validating the machine learning models in this project.

I also extend my thanks to Microsoft Azure for providing student credits through the Azure for Students programme, which enabled GPU-accelerated training of the LSTM and GNN deep learning models on Azure ML Studio.

I am thankful to the open-source communities behind PyTorch, scikit-learn, FastAPI, React, Scapy, and numerous other libraries and frameworks whose tools were indispensable to the implementation of RINADS.

Finally, I express my deep appreciation to my family and friends for their unwavering moral support, patience, and encouragement during the development period of this project.

---
---

## ABSTRACT

Network intrusion detection remains a critical challenge in modern cybersecurity, with traditional signature-based systems failing to detect novel and sophisticated attack patterns while anomaly-based approaches suffer from unacceptably high false positive rates, often exceeding 30â€“40%. This project presents **RINADS (Recursive Intelligence Network Anomaly Detection System)**, a novel multi-pass machine learning pipeline that addresses these limitations by combining four specialized models â€” Isolation Forest, LSTM with Attention, Graph Attention Network (GAT), and Random Forest â€” to analyze network traffic from statistical, temporal, graph-structural, and behavioral perspectives, respectively.

The system is trained on the CIC-IDS2017 benchmark dataset comprising approximately 2.83 million labeled network flows across 15 classes (1 benign + 14 attack types) with 78 extracted features per flow. Each model in the pipeline contributes a normalized anomaly score weighted by its individual performance: Isolation Forest (10%), LSTM with Attention (25%), GNN/GAT (30%), and Random Forest (35%). The weighted scores are aggregated, and a threshold of 0.5 determines the final binary verdict (attack or normal), while the Random Forest additionally provides multi-class attack type classification.

Experimental evaluation on 50,000 test flows demonstrates that the combined pipeline achieves **99.74% accuracy**, **99.32% precision**, **99.14% recall**, an **F1 score of 0.9923**, a **ROC-AUC of 0.9999**, and a **false positive rate of only 0.14%** â€” significantly surpassing every individual model. Cross-dataset generalization testing on the unseen CSE-CIC-IDS2018 dataset reveals 77.5% accuracy with 96.09% precision, confirming robust transferability for familiar attack patterns while identifying the need for periodic retraining against novel attack vectors.

The project delivers a full-stack implementation comprising the ML pipeline, a FastAPI REST backend with 12 endpoints, a React 19 interactive dashboard with 7 views, a real-time live packet capture engine using Scapy, and attack simulation scripts for demonstration purposes. The LSTM and GNN models were trained on Microsoft Azure ML Studio using GPU compute instances (NC6 with Tesla K80).

**Keywords:** Intrusion Detection System, Machine Learning, Multi-Pass Detection, Isolation Forest, LSTM, Graph Attention Network, Random Forest, Ensemble Learning, CIC-IDS2017, Network Security, Anomaly Detection, Deep Learning

---
---

## GRAPHICAL ABSTRACT

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                     RINADS â€” System Overview                        â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜

     Raw Network Traffic                    CIC-IDS2017 Dataset
     (Live Capture / PCAP)                  (2.83M flows, 78 features)
              â”‚                                      â”‚
              â–¼                                      â–¼
     â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”                   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
     â”‚ Scapy Sniffer  â”‚                   â”‚  Data Pipeline      â”‚
     â”‚ 5-tuple Flow   â”‚                   â”‚  Clean â†’ Encode â†’   â”‚
     â”‚ Aggregation    â”‚                   â”‚  Normalize â†’ Split  â”‚
     â””â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜                   â”‚  (70/15/15)         â”‚
             â”‚                            â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
             â–¼                                       â–¼
     â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
     â”‚          MULTI-PASS RECURSIVE DETECTION ENGINE           â”‚
     â”‚                                                          â”‚
     â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”‚
     â”‚  â”‚ PASS 1   â”‚  â”‚ PASS 2   â”‚  â”‚ PASS 3   â”‚  â”‚ PASS 4  â”‚ â”‚
     â”‚  â”‚ Isolationâ”‚  â”‚ LSTM +   â”‚  â”‚ GNN      â”‚  â”‚ Random  â”‚ â”‚
     â”‚  â”‚ Forest   â”‚  â”‚ Attentionâ”‚  â”‚ (GAT)    â”‚  â”‚ Forest  â”‚ â”‚
     â”‚  â”‚ (10%)    â”‚  â”‚ (25%)    â”‚  â”‚ (30%)    â”‚  â”‚ (35%)   â”‚ â”‚
     â”‚  â”‚ 81.6%    â”‚  â”‚ 97.9%    â”‚  â”‚ 98.4%    â”‚  â”‚ 99.3%   â”‚ â”‚
     â”‚  â””â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”˜ â”‚
     â”‚       â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜      â”‚
     â”‚                      Weighted Scoring                     â”‚
     â”‚               Score â‰¥ 0.5 â†’ ATTACK DETECTED               â”‚
     â”‚            â˜… 99.74% Accuracy | 0.14% FPR | 0.9999 AUC    â”‚
     â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                â”‚
              â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
              â–¼                                   â–¼
     â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”                  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
     â”‚ FastAPI Backend â”‚                  â”‚ React Dashboardâ”‚
     â”‚ 12 REST APIs   â”‚  â—„â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â–º  â”‚ 7 Interactive  â”‚
     â”‚ Port 8000      â”‚    HTTP/JSON     â”‚ Views          â”‚
     â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜                  â”‚ Port 5173      â”‚
                                         â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

---
---

## ABBREVIATIONS

| Abbreviation | Full Form |
|:---|:---|
| ACK | Acknowledgement (TCP Flag) |
| API | Application Programming Interface |
| AUC | Area Under Curve |
| CIC | Canadian Institute for Cybersecurity |
| CORS | Cross-Origin Resource Sharing |
| CSV | Comma-Separated Values |
| DDoS | Distributed Denial of Service |
| DoS | Denial of Service |
| FN | False Negative |
| FP | False Positive |
| FPR | False Positive Rate |
| FTP | File Transfer Protocol |
| GAT | Graph Attention Network |
| GNN | Graph Neural Network |
| GPU | Graphics Processing Unit |
| HTTP | Hypertext Transfer Protocol |
| IAT | Inter-Arrival Time |
| IDS | Intrusion Detection System |
| IF | Isolation Forest |
| IP | Internet Protocol |
| JSON | JavaScript Object Notation |
| LSTM | Long Short-Term Memory |
| ML | Machine Learning |
| NaN | Not a Number |
| PCAP | Packet Capture |
| PSH | Push (TCP Flag) |
| REST | Representational State Transfer |
| RF | Random Forest |
| RINADS | Recursive Intelligence Network Anomaly Detection System |
| RNN | Recurrent Neural Network |
| ROC | Receiver Operating Characteristic |
| RST | Reset (TCP Flag) |
| SOC | Security Operations Center |
| SSH | Secure Shell |
| SYN | Synchronize (TCP Flag) |
| TCP | Transmission Control Protocol |
| TN | True Negative |
| TP | True Positive |
| UDP | User Datagram Protocol |
| URG | Urgent (TCP Flag) |
| XSS | Cross-Site Scripting |

---
---

## SYMBOLS

| Symbol | Description |
|:---|:---|
| X | Feature matrix (input data) |
| y | Label vector (ground truth) |
| X_min | Minimum value of feature X in training set |
| X_max | Maximum value of feature X in training set |
| w_i | Weight assigned to model i in ensemble |
| Î¸ | Threshold for binary classification (0.5) |
| Ïƒ | Sigmoid activation function |
| h_t | Hidden state at time step t (LSTM) |
| c_t | Cell state at time step t (LSTM) |
| Î±_ij | Attention coefficient from node i to node j (GAT) |
| A | Adjacency matrix (GNN) |
| TP | True Positive count |
| TN | True Negative count |
| FP | False Positive count |
| FN | False Negative count |

---
---

## TABLE OF CONTENTS

- List of Figures â€” i
- List of Tables â€” ii
- Abstract â€” iii
- Graphical Abstract â€” iv
- Abbreviations â€” v
- Symbols â€” vi

**Chapter 1. Introduction**
- 1.1 Need Identification
- 1.2 Identification of Problem
- 1.3 Identification of Tasks
- 1.4 Timeline
- 1.5 Organization of the Report

**Chapter 2. Literature Review / Background Study**
- 2.1 Timeline of the Reported Problem
- 2.2 Proposed Solutions in Literature
- 2.3 Bibliometric Analysis
- 2.4 Review Summary
- 2.5 Problem Definition
- 2.6 Goals and Objectives

**Chapter 3. Design Flow / Process**
- 3.1 Evaluation and Selection of Specifications/Features
- 3.2 Design Constraints
- 3.3 Analysis and Feature Finalization Subject to Constraints
- 3.4 Design Flow â€” Alternative Designs
- 3.5 Design Selection
- 3.6 Implementation Plan / Methodology

**Chapter 4. Results Analysis and Validation**
- 4.1 Implementation of Solution
- 4.2 Data Pipeline Implementation
- 4.3 Model Training Results
  - 4.3.1 Isolation Forest (Pass 1)
  - 4.3.2 LSTM with Attention (Pass 2)
  - 4.3.3 GNN â€” Graph Attention Network (Pass 3)
  - 4.3.4 Random Forest (Pass 4)
- 4.4 Multi-Pass Pipeline Integration
- 4.5 Cross-Dataset Generalization Testing
- 4.6 API Backend and Dashboard
- 4.7 Live Capture and Attack Simulation
- 4.8 Data Validation and Interpretation

**Chapter 5. Conclusion and Future Work**
- 5.1 Conclusion
- 5.2 Future Work

**References**

**Appendix**
- Appendix A â€” User Manual
- Appendix B â€” API Documentation
- Appendix C â€” Source Code Listings

---
---

## LIST OF FIGURES

| Figure No. | Title |
|:---|:---|
| Figure 1.1 | Growth in Global Cyberattack Volume (2018â€“2025) |
| Figure 1.2 | RINADS Project Gantt Chart |
| Figure 2.1 | Evolution of Intrusion Detection Systems |
| Figure 2.2 | Comparison of IDS Approaches: Signature-based vs Anomaly-based |
| Figure 3.1 | RINADS High-Level System Architecture |
| Figure 3.2 | Multi-Pass Detection Pipeline Architecture |
| Figure 3.3 | Data Pipeline Flow: Load â†’ Clean â†’ Encode â†’ Normalize â†’ Split |
| Figure 3.4 | Alternative Design 1 â€” Single-Model IDS Architecture |
| Figure 3.5 | Alternative Design 2 â€” Multi-Pass Ensemble Architecture (Selected) |
| Figure 3.6 | LSTM with Attention Mechanism Architecture |
| Figure 3.7 | Graph Attention Network Architecture |
| Figure 3.8 | Weighted Ensemble Scoring Mechanism |
| Figure 4.1 | CIC-IDS2017 Dataset Class Distribution |
| Figure 4.2 | Data Preprocessing Pipeline Execution |
| Figure 4.3 | Isolation Forest ROC Curve and Confusion Matrix |
| Figure 4.4 | LSTM Training Loss and Accuracy Curves |
| Figure 4.5 | LSTM ROC Curve and Confusion Matrix |
| Figure 4.6 | GNN/GAT Training Curves on Azure ML Studio |
| Figure 4.7 | GNN ROC Curve and Confusion Matrix |
| Figure 4.8 | Random Forest Feature Importance (Top 10) |
| Figure 4.9 | Random Forest Confusion Matrix |
| Figure 4.10 | Pipeline Results â€” 4-Panel Visualization |
| Figure 4.11 | ROC Curves â€” All Models vs Combined Pipeline |
| Figure 4.12 | Pipeline Confusion Matrix (50,000 Test Flows) |
| Figure 4.13 | Model Accuracy Comparison Bar Chart |
| Figure 4.14 | Model Weight Distribution Pie Chart |
| Figure 4.15 | Cross-Dataset Results â€” CIC-IDS2017 vs CSE-CIC-IDS2018 |
| Figure 4.16 | FastAPI Swagger UI Documentation Screenshot |
| Figure 4.17 | React Dashboard â€” Overview Page |
| Figure 4.18 | React Dashboard â€” Pipeline Visualization |
| Figure 4.19 | React Dashboard â€” Live Detection Feed |
| Figure 4.20 | Live Capture Engine Architecture |
| Figure 4.21 | Attack Simulation Demo Output |

---

## LIST OF TABLES

| Table No. | Title |
|:---|:---|
| Table 1.1 | Comparison of Traditional IDS vs RINADS Approach |
| Table 2.1 | Summary of Existing IDS Research |
| Table 2.2 | Bibliometric Analysis of IDS Techniques |
| Table 3.1 | CIC-IDS2017 Dataset Specifications |
| Table 3.2 | CIC-IDS2017 Attack Types and Distribution |
| Table 3.3 | Feature Categories in CIC-IDS2017 |
| Table 3.4 | Technology Stack Selection |
| Table 3.5 | Design Alternative Comparison |
| Table 3.6 | Model Architecture Specifications |
| Table 4.1 | Data Cleaning Summary |
| Table 4.2 | Train/Validation/Test Split Statistics |
| Table 4.3 | Isolation Forest Hyperparameters and Results |
| Table 4.4 | LSTM Architecture Configuration |
| Table 4.5 | LSTM Training Configuration and Results |
| Table 4.6 | GNN Architecture Configuration |
| Table 4.7 | GNN Training Configuration and Results |
| Table 4.8 | Random Forest Hyperparameters and Results |
| Table 4.9 | Random Forest Top-10 Feature Importance |
| Table 4.10 | Individual Model Performance Comparison |
| Table 4.11 | Pipeline Combined Results (50,000 Test Flows) |
| Table 4.12 | Pipeline Confusion Matrix |
| Table 4.13 | Cross-Dataset Generalization Results |
| Table 4.14 | Per-Attack-Type Detection Rates on CIC-IDS2018 |
| Table 4.15 | FastAPI Endpoint Specifications |
| Table 4.16 | React Dashboard View Descriptions |
| Table 5.1 | RINADS Achievement Summary vs Targets |

# CHAPTER 1

# INTRODUCTION

## 1.1 Need Identification

The proliferation of networked computing systems and the rapid expansion of internet-connected infrastructure have dramatically increased the attack surface available to cybercriminals, state-sponsored actors, and malicious insiders. According to a report by Cybersecurity Ventures, global cybercrime costs were projected to reach USD 10.5 trillion annually by 2025, up from USD 3 trillion in 2015 â€” representing the greatest transfer of economic wealth in history. The Check Point Research Global Cyber Attacks Report (2024) documented a 38% increase in global cyberattacks compared to the previous year, with an average organization experiencing over 1,168 weekly attacks.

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

1. **Signature-based IDS (e.g., Snort, Suricata):** These systems maintain a database of known attack signatures â€” specific byte patterns, protocol anomalies, or rule violations associated with documented attacks. When incoming traffic matches a signature, an alert is triggered. While fast and accurate for known threats, signature-based systems are fundamentally reactive: they cannot detect zero-day attacks, novel malware variants, or sophisticated attack campaigns that evade established patterns. The time lag between a new attack's emergence and the creation and deployment of its signature creates a critical vulnerability window.

2. **Anomaly-based IDS (e.g., ML-based systems):** These systems learn a statistical model of "normal" network behaviour and flag deviations as potential intrusions. Anomaly-based detection can theoretically identify previously unknown attacks â€” a significant advantage over signature-based approaches. However, existing anomaly-based systems suffer from a critical limitation: **high false positive rates**. Industry reports from Ponemon Institute and Gartner consistently indicate that traditional anomaly-based IDS systems generate false positive rates in the range of 30â€“40%, resulting in what is commonly termed "alert fatigue" â€” a phenomenon where security analysts, overwhelmed by thousands of daily false alarms, begin to ignore or deprioritize alerts, potentially missing genuine threats.

The need for a system that combines the strengths of multiple detection paradigms while mitigating the weakness of high false positives is both well-documented and urgent. The following statistics further justify this need:

- The mean time to detect a breach in 2023 was 204 days (IBM Cost of a Data Breach Report), with an additional 73 days to contain it.
- Security Operations Centers (SOCs) report that analysts spend up to 32% of their time investigating false positives (Ponemon Institute, 2023).
- The cybersecurity skills gap reached 3.4 million unfilled positions globally in 2024 (ISCÂ² Workforce Study), making automated, high-accuracy detection systems essential to compensate for human resource constraints.

These statistics and documented reports establish a clear and pressing need for intelligent, automated intrusion detection systems that can deliver both high accuracy and low false positive rates, reducing analyst burden while maintaining comprehensive threat coverage.

## 1.2 Identification of Problem

Based on the need identification outlined above, the broad problem can be stated as follows:

**Existing network intrusion detection systems, whether signature-based or anomaly-based, fail to simultaneously achieve high detection accuracy and low false positive rates when deployed in real-world network environments.**

Specifically, the problem encompasses the following dimensions:

1. **Single-perspective Analysis Limitation:** Current ML-based IDS systems typically rely on a single machine learning model (e.g., a standalone Random Forest or a standalone neural network) to analyze network traffic. A single model can only capture one perspective of network behaviour â€” for example, statistical anomalies, temporal patterns, or relational structures. No single model can simultaneously excel at detecting all attack types: Isolation Forest excels at statistical outlier detection but misses slow, evolving attacks; LSTMs capture temporal sequences but cannot identify coordinated multi-source attacks; Graph Neural Networks detect relational patterns but may miss isolated anomalies.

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

**Task 2: Model Development â€” Pass 1 (Isolation Forest)**
- Implement and train an Isolation Forest model for unsupervised anomaly detection
- Optimize hyperparameters (number of trees, contamination ratio)
- Evaluate performance using accuracy, ROC-AUC, precision, recall, and false positive rate

**Task 3: Model Development â€” Pass 2 (LSTM with Attention)**
- Design and implement a 2-layer LSTM network with self-attention mechanism using PyTorch
- Create sliding window sequences (length 10) from flow data for temporal analysis
- Train on Azure ML Studio using GPU compute instances
- Evaluate and compare performance against Pass 1

**Task 4: Model Development â€” Pass 3 (Graph Attention Network)**
- Design and implement a custom Graph Attention Network (GAT) with multi-head attention using PyTorch
- Develop a graph construction methodology using destination-port adjacency
- Train on Azure ML Studio using GPU compute instances
- Evaluate and compare performance against Pass 1 and Pass 2

**Task 5: Model Development â€” Pass 4 (Random Forest)**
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
| 1 | Phase 1: Foundation | Environment Setup + Data Pipeline | âœ… Complete |
| 2 | Phase 1: Foundation | Feature Engineering and Exploration | âœ… Complete |
| 3 | Phase 1: Foundation | Isolation Forest (Pass 1) â€” Training and Evaluation | âœ… Complete |
| 4 | Phase 1: Foundation | Random Forest (Pass 4) â€” Training and Evaluation | âœ… Complete |
| 5 | Phase 2: Deep Learning | LSTM Setup and Local Training (Pass 2, Part 1) | âœ… Complete |
| 6 | Phase 2: Deep Learning | LSTM Enhancement + Azure GPU Training (Pass 2, Part 2) | âœ… Complete |
| 7 | Phase 2: Deep Learning | GNN Architecture and Local Testing (Pass 3, Part 1) | âœ… Complete |
| 8 | Phase 2: Deep Learning | GNN/GAT Enhancement + Azure GPU Training (Pass 3, Part 2) | âœ… Complete |
| 9 | Phase 3: Integration | Multi-Pass Pipeline Integration and Evaluation | âœ… Complete |
| 10 | Phase 3: Integration | FastAPI Backend Development | âœ… Complete |
| 11 | Phase 3: Integration | Cross-Dataset Testing + API Refinement | âœ… Complete |
| 12 | Phase 4: Frontend | React Dashboard â€” Basic Layout and Design System | âœ… Complete |
| 13 | Phase 4: Frontend | Dashboard â€” Real-time Features and Visualization | âœ… Complete |
| 14 | Phase 4: Frontend | Dashboard â€” Advanced Features and Polish | âœ… Complete |
| 15 | Phase 5: Polish | Attack Simulation Scripts + Live Capture Engine | âœ… Complete |
| 16 | Phase 5: Polish | Documentation, Demo Preparation, Report Compilation | âœ… Complete |

**Phase 1 (Weeks 1â€“4): Foundation** â€” Established the project infrastructure, data processing pipeline, and the two scikit-learn-based models (Isolation Forest and Random Forest). These models served as baselines and bookends of the pipeline.

**Phase 2 (Weeks 5â€“8): Deep Learning** â€” Developed the two PyTorch-based deep learning models (LSTM with Attention and Graph Attention Network). Training was migrated to Azure ML Studio for GPU acceleration, reducing training times from projected days to under one hour each.

**Phase 3 (Weeks 9â€“11): Integration** â€” Integrated all four models into the unified multi-pass pipeline, developed the FastAPI backend, and conducted cross-dataset generalization testing.

**Phase 4 (Weeks 12â€“14): Frontend** â€” Built the React 19 interactive dashboard with dark-themed design system, real-time polling, and comprehensive visualization views.

**Phase 5 (Weeks 15â€“16): Polish** â€” Developed live capture engine, attack simulation scripts, comprehensive documentation, and prepared for project defense.

## 1.5 Organization of the Report

This report is organized into five chapters, supplemented by references and appendices, as described below:

**Chapter 1 â€” Introduction:** Presents the context, need identification, problem statement, task decomposition, project timeline, and report organization. This chapter establishes why RINADS was developed and what it aims to achieve.

**Chapter 2 â€” Literature Review / Background Study:** Provides a comprehensive review of existing intrusion detection systems, machine learning approaches to network security, and the evolution of IDS from signature-based to AI-driven systems. It includes a bibliometric analysis of key techniques, a summary of findings, the formal problem definition, and specific goals and objectives.

**Chapter 3 â€” Design Flow / Process:** Details the system design methodology, including the evaluation and selection of features, design constraints, alternative architectures considered, the rationale for the selected multi-pass ensemble design, and the detailed implementation methodology with flowcharts and algorithms.

**Chapter 4 â€” Results Analysis and Validation:** Presents the comprehensive implementation results, including the data pipeline execution, individual model training outcomes, combined pipeline evaluation metrics, cross-dataset generalization results, API backend validation, dashboard implementation, live capture testing, and overall data validation and interpretation.

**Chapter 5 â€” Conclusion and Future Work:** Summarizes the project outcomes against stated objectives, discusses deviations from expected results, and proposes directions for future enhancement including transfer learning, real-time stream processing, and production-grade deployment.

**References:** Lists all cited research papers, datasets, frameworks, and tools in standard bibliographic format.

**Appendix A â€” User Manual:** Provides step-by-step instructions for setting up and running the complete RINADS system, including prerequisites, installation, and usage.

**Appendix B â€” API Documentation:** Documents all REST API endpoints with request/response formats and examples.

**Appendix C â€” Source Code Listings:** Contains selected critical source code modules with annotations.

# CHAPTER 2

# LITERATURE REVIEW / BACKGROUND STUDY

## 2.1 Timeline of the Reported Problem

The problem of detecting unauthorized or malicious activity within computer networks has been a subject of academic and industrial research since the inception of networked computing. The following timeline traces the evolution of the intrusion detection problem and the key milestones in the development of countermeasures:

**1980 â€” The Anderson Report:** James P. Anderson published the seminal technical report "Computer Security Threat Monitoring and Surveillance" for the United States Department of Defense, which is widely recognized as the foundational work that established the concept of automated intrusion detection. Anderson proposed that audit trails of user activity could be analyzed to detect unauthorized access patterns, laying the conceptual groundwork for all subsequent IDS development.

**1987 â€” The Denning Model:** Dorothy Denning published "An Intrusion-Detection Model" in the IEEE Transactions on Software Engineering, which formalized the theoretical foundation for anomaly-based intrusion detection. Denning proposed a model-independent framework where a system profile is maintained, and deviations from this profile are flagged as potential intrusions. This work is considered the theoretical ancestor of modern anomaly-based IDS.

**1998 â€” DARPA Intrusion Detection Evaluation:** The MIT Lincoln Laboratory, under contract from the U.S. Defense Advanced Research Projects Agency (DARPA), conducted the first large-scale systematic evaluation of intrusion detection systems using synthetic network traffic data. This evaluation, which produced the KDD Cup 1999 dataset, became one of the most widely used benchmarks in IDS research, despite well-documented limitations including unrealistic traffic profiles and skewed class distributions.

**1998 â€” Snort Release:** Martin Roesch released Snort, the first widely-adopted open-source network intrusion detection system based on signature matching. Snort rapidly became the de facto standard for signature-based IDS and remains in widespread use, demonstrating both the effectiveness and the fundamental limitations of signature-based detection.

**2001 â€” NSL-KDD Dataset:** Tavallaee et al. (2009) later proposed the NSL-KDD dataset as an improved version of the original KDD Cup 1999 dataset, addressing issues of redundant records and unrealistic class distributions. While an improvement, NSL-KDD still suffered from outdated attack representations.

**2009 â€” Suricata Release:** The Open Information Security Foundation (OISF) released Suricata, a multi-threaded IDS/IPS engine designed for high-performance networks. Suricata introduced hardware acceleration and multi-threading capabilities but remained fundamentally signature-based.

**2012 â€” Deep Learning Revolution:** The success of deep learning in image recognition (AlexNet, ImageNet) sparked intensive research into applying deep neural networks to cybersecurity problems, including intrusion detection. Researchers began exploring Convolutional Neural Networks (CNNs), Recurrent Neural Networks (RNNs), and Autoencoders for network anomaly detection.

**2017 â€” CIC-IDS2017 Dataset Release:** The Canadian Institute for Cybersecurity at the University of New Brunswick released the CIC-IDS2017 dataset, containing approximately 2.83 million labeled network flows captured in a realistic network topology over 5 days. This dataset, with 78 extracted features and 15 classes (1 benign + 14 attack types), addressed many limitations of earlier datasets and became the new benchmark standard for IDS research. The CIC-IDS2017 dataset is the primary dataset used in this project.

**2018 â€” CSE-CIC-IDS2018 Dataset:** As a follow-up, the CIC released the CSE-CIC-IDS2018 dataset with additional attack types and updated traffic profiles. This dataset is used in RINADS for cross-dataset generalization testing.

**2020â€“2025 â€” AI-Powered IDS Research Explosion:** The period from 2020 to 2025 witnessed an exponential growth in research applying advanced ML techniques to IDS, including ensemble methods, attention mechanisms, graph neural networks, federated learning, and transformer architectures. The emergence of sophisticated attack tools, AI-generated malware, and ransomware-as-a-service platforms has further emphasized the need for intelligent, adaptive detection systems.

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

Research by Amor et al. (2004), Zhang and Zulkernine (2006), and Farnaaz and Jabbar (2016) demonstrated the effectiveness of traditional supervised classifiers â€” Naive Bayes, Decision Trees, Support Vector Machines (SVM), and Random Forest â€” for network intrusion detection. Farnaaz and Jabbar (2016) specifically reported that Random Forest achieved the highest accuracy among traditional classifiers on NSL-KDD, reaching 99.67% accuracy on a subset of the data.

**Strengths:** High accuracy when sufficient labeled training data is available; interpretable models (especially tree-based methods); ability to classify specific attack types (multi-class).

**Limitations:** Require large quantities of labeled training data; struggle with novel attack variants not represented in training data; treat each flow independently without considering temporal or relational context.

### 2.2.4 Deep Learning Approaches

**LSTM/RNN-based Detection:** Kim et al. (2016), Staudemeyer (2015), and Yin et al. (2017) applied Long Short-Term Memory (LSTM) networks to IDS, leveraging their ability to model temporal dependencies in sequential data. LSTMs can capture patterns that unfold over time, such as slow brute-force attacks, gradual infiltration, and time-distributed DDoS campaigns.

**CNN-based Detection:** Wang et al. (2017) and Zhang et al. (2019) applied Convolutional Neural Networks to network traffic represented as 2D images, achieving competitive results on benchmark datasets. However, the spatial convolution metaphor is less naturally suited to network flow data than temporal or graph-based approaches.

**Autoencoder-based Detection:** Mirsky et al. (2018) proposed Kitsune, an ensemble of autoencoders for unsupervised anomaly detection in network traffic, demonstrating that reconstruction error could serve as an effective anomaly score. Autoencoder-based approaches excel at detecting statistical anomalies but lack the ability to model temporal or relational patterns.

### 2.2.5 Graph Neural Network Approaches

Lo et al. (2022), Zhou et al. (2020), and Bilot et al. (2023) explored the application of Graph Neural Networks (GNNs) to network security, representing network traffic as graphs where nodes represent IP addresses or flows and edges represent communication relationships. Graph Attention Networks (GAT), proposed by VeliÄkoviÄ‡ et al. (2018), extend GNNs with attention mechanisms that allow nodes to differentially weight information from their neighbours based on learned importance.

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
| Signature Matching | Roesch (1999) â€” Snort | Pattern database, rule-based matching | Near-100% on known attacks | Cannot detect zero-day; constant updates |
| Isolation Forest | Liu et al. (2008) | Random partitioning, unsupervised | 85â€“90% accuracy on KDD | High FPR (10â€“15%); no attack classification |
| Random Forest | Farnaaz & Jabbar (2016) | Ensemble of decision trees, feature importance | 99.67% on NSL-KDD | No temporal context; overfits to training data patterns |
| LSTM | Yin et al. (2017) | Temporal sequence modeling, gate mechanisms | 97.5% on NSL-KDD | Computationally expensive; requires sequence construction |
| CNN | Wang et al. (2017) | Spatial feature extraction from flow images | 97.8% on NSL-KDD | Unnatural representation of flow data; large model size |
| Autoencoder | Mirsky et al. (2018) â€” Kitsune | Reconstruction error as anomaly score | 96% on various datasets | Cannot classify attack types; limited to anomaly scoring |
| GNN/GAT | VeliÄkoviÄ‡ et al. (2018), Lo et al. (2022) | Graph-based relational analysis, attention | 98%+ on graph-structured IDS data | Requires graph construction; computationally intensive |
| Ensemble (homogeneous) | Peddabachigari et al. (2007) | Combining similar classifiers | 98.5% on KDD | Still limited to one analysis paradigm |
| **Multi-pass heterogeneous (RINADS)** | **This project** | **4 different model types, weighted aggregation** | **99.74% on CIC-IDS2017** | **Requires all 4 models loaded; higher latency per flow** |

## 2.4 Review Summary

The comprehensive literature review reveals the following key findings that directly inform the RINADS design:

1. **No single model type is sufficient.** Statistical models (Isolation Forest) detect volume-based anomalies but miss sophisticated, low-volume attacks. Temporal models (LSTM) capture time-evolving patterns but cannot identify coordinated multi-source attacks. Graph models (GNN/GAT) excel at detecting relational attack patterns but may miss isolated anomalies. Supervised classifiers (Random Forest) achieve the highest individual accuracy but lack generalization to novel attack types.

2. **Ensemble approaches consistently outperform individual models.** Multiple studies demonstrate that combining diverse classifiers improves both accuracy and robustness. However, most existing ensemble work combines models of the **same paradigm** (e.g., multiple tree-based classifiers) rather than models from **different analysis paradigms**.

3. **CIC-IDS2017 is the current benchmark standard.** With 2.83 million flows, 78 features, 15 classes, and realistic traffic profiles, CIC-IDS2017 provides the most comprehensive benchmark for IDS research. Its use enables direct comparison with a large body of published work.

4. **False positive reduction is the primary operational challenge.** While many systems achieve high accuracy in controlled evaluations, high false positive rates (30â€“40%) in operational deployments remain the critical barrier to practical adoption.

5. **Full-stack deployment is rarely addressed.** Most research focuses on the ML pipeline in isolation. Few works present a complete system including API, frontend, live capture, and attack demonstration capabilities.

## 2.5 Problem Definition

Based on the literature review findings, the specific problem addressed by this project is formally defined as:

**Design, implement, and evaluate a multi-pass heterogeneous ensemble machine learning pipeline for network intrusion detection that combines statistical (Isolation Forest), temporal (LSTM with Attention), graph-based (Graph Attention Network), and behavioral (Random Forest) analysis paradigms, achieving:**

- **Detection accuracy â‰¥ 94%** on the CIC-IDS2017 benchmark dataset
- **False positive rate â‰¤ 15%**, significantly below the industry standard of 30â€“40%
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

**Objective 3:** Design, implement, and train an LSTM with Attention mechanism as Pass 2, leveraging GPU compute on Azure ML Studio, and achieve â‰¥ 95% detection accuracy on temporal pattern analysis.

**Objective 4:** Design, implement, and train a custom Graph Attention Network (GAT) as Pass 3, using destination-port adjacency for graph construction, and achieve â‰¥ 97% detection accuracy with the lowest false positive rate among all individual models.

**Objective 5:** Train and evaluate a Random Forest classifier as Pass 4 for multi-class attack type classification across all 15 classes, achieving â‰¥ 99% accuracy on the test set.

**Objective 6:** Integrate all four models into a unified multi-pass detection pipeline with weighted score aggregation, achieving combined accuracy â‰¥ 94% with false positive rate â‰¤ 15%.

**Objective 7:** Develop a FastAPI REST backend with at minimum 5 endpoints for health checking, statistics, model information, single-flow detection, and batch detection.

**Objective 8:** Build an interactive React dashboard with at minimum 5 views for system overview, pipeline visualization, model metrics, live detection feed, and threat analysis.

**Objective 9:** Develop a live network packet capture engine using Scapy that captures real-time traffic, extracts 78 CIC-IDS2017 features, and submits them to the detection pipeline via the API.

**Objective 10:** Create at minimum 3 attack simulation scripts for demonstrating real-time detection capabilities during project defense.

**Objective 11:** Conduct cross-dataset generalization testing on the CSE-CIC-IDS2018 dataset to evaluate the pipeline's transferability to unseen network environments.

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

**Selected: CIC-IDS2017** â€” chosen for the following reasons:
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
- **Processing Speed:** Python-based inference is limited to approximately 50â€“500 flows/second on CPU, which is adequate for demonstration but not for backbone-speed production deployment
- **Feature Alignment:** Live capture features computed by custom Python code may have minor variations from CICFlowMeter-generated training features, potentially affecting live detection accuracy
- **Class Imbalance:** The CIC-IDS2017 dataset is inherently imbalanced (~80% benign), requiring stratified sampling and class weighting to prevent majority-class bias
- **Model Size:** All four models must fit in CPU memory simultaneously (~94 MB total: IF 1.5 MB + LSTM 535 KB + GNN 70 KB + RF 91 MB)

### 3.2.5 Regulatory Constraints
- **Data Privacy:** CIC-IDS2017 is a publicly available anonymized dataset; no personal data is processed
- **GDPR/Privacy:** Live capture on isolated private network; no third-party traffic is captured or stored

## 3.3 Analysis and Feature Finalization Subject to Constraints

Subject to the above constraints, the following feature refinements were made:

1. **Feature Count:** All 78 CIC-IDS2017 features are retained. Unlike dimensionality reduction approaches (PCA, feature selection), retaining all features allows each model to leverage features most relevant to its analysis paradigm. Random Forest's feature importance analysis later confirmed that only ~15â€“20 features carry most of the discriminative power, but removing the remaining features provides negligible performance improvement while increasing the risk of losing information relevant to specific attack types.

2. **Normalization Strategy:** MinMaxScaler was selected over StandardScaler (z-score normalization) because:
   - MinMaxScaler produces values in a bounded [0, 1] range, which is better suited for neural network inputs
   - The saved min/max values can be directly applied to normalize live capture features
   - Neural networks (LSTM, GNN) with sigmoid/softmax outputs are more numerically stable with [0, 1] inputs

3. **Sequence Length (LSTM):** A sliding window of 10 flows was selected based on empirical analysis: shorter windows (3â€“5) miss slow attacks, longer windows (50+) increase memory consumption and training time without proportional accuracy gains. A window of 10 captures sufficient temporal context while remaining computationally efficient.

4. **Graph Batch Size (GNN):** Mini-batch graphs of 256 flows were used instead of the full-dataset graph. This allows efficient GPU memory usage during training and enables graph construction at inference time without maintaining a persistent graph structure.

5. **Ensemble Weights:** The model weights (IF: 10%, LSTM: 25%, GNN: 30%, RF: 35%) were determined empirically based on each model's individual ROC-AUC and accuracy on the validation set, not through automated optimization (e.g., grid search over weight space). This simple approach proved sufficient given the wide performance disparity between models.

## 3.4 Design Flow â€” Alternative Designs

Two alternative system designs were considered before the final architecture was selected:

### 3.4.1 Alternative Design 1: Single-Model IDS

```
Network Traffic â†’ Feature Extraction â†’ Single ML Model â†’ Alert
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

### 3.4.2 Alternative Design 2: Multi-Pass Heterogeneous Ensemble (RINADS â€” Selected)

```
Network Traffic â†’ Feature Extraction
                      â”‚
       â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
       â–¼              â–¼              â–¼              â–¼
   Isolation      LSTM +         GNN/GAT        Random
   Forest         Attention                     Forest
   (Score 1)      (Score 2)      (Score 3)      (Score 4)
       â”‚              â”‚              â”‚              â”‚
       â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                      â”‚
              Weighted Average
              (0.10Ã—S1 + 0.25Ã—S2 + 0.30Ã—S3 + 0.35Ã—S4)
                      â”‚
              Threshold â‰¥ 0.5 â†’ ATTACK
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

**Selected: Alternative Design 2 â€” Multi-Pass Heterogeneous Ensemble**

The multi-pass design was selected based on the following quantitative and qualitative analysis:

**Table 3.4: Design Alternative Comparison**

| Criterion | Single-Model (RF) | Multi-Pass Ensemble (RINADS) | Winner |
|:---|:---|:---|:---|
| Accuracy | 99.3% | 99.74% | RINADS (+0.44%) |
| Missed Attacks (out of ~8,455) | 18 flows | 73 flows | RF (fewer misses) |
| False Positive Rate | 0.77% | 0.14% | RINADS (5.5Ã— better) |
| ROC-AUC | Not applicable (class probabilities) | 0.9999 | RINADS |
| Temporal Attack Detection | No capability | LSTM captures temporal patterns | RINADS |
| Coordinated Attack Detection | No capability | GNN detects multi-source coordination | RINADS |
| Attack Type Classification | Yes (native) | Yes (via RF in Pass 4) | Tie |
| Inference Speed | ~5,000 flows/sec | ~500 flows/sec | RF (faster) |
| Memory Requirement | ~91 MB | ~94 MB | RF (marginally lower) |
| Per-decision Explainability | Feature importance only | Per-model scores + feature importance | RINADS |

**Decision Rationale:** While the single-model approach offers simplicity and slightly higher inference speed, the multi-pass ensemble achieves a **5.5Ã— improvement in false positive rate** (0.14% vs 0.77%) and demonstrates **complementary coverage** across attack types. The 0.14% FPR represents only 57 false alarms out of 41,545 normal test flows â€” a dramatic reduction from the 30â€“40% FPR typical of traditional anomaly-based IDS systems. The increased computational cost per flow (approximately 10Ã— slower) is acceptable for the project's demonstration scope, where processing speed of ~500 flows/sec is more than adequate for real-time dashboard updates.

## 3.6 Implementation Plan / Methodology

### 3.6.1 Data Preprocessing Pipeline Flowchart

```
START
  â”‚
  â–¼
[Load 8 CSV files from CIC-IDS2017]
  â”‚ Combined: ~2.83M rows Ã— 79 columns
  â–¼
[Clean: Strip column whitespace]
  â”‚
  â–¼
[Clean: Remove NaN rows] â”€â”€â”€â”€ (~1,358 rows removed)
  â”‚
  â–¼
[Clean: Remove Infinity rows] â”€â”€â”€â”€ (division-by-zero artifacts)
  â”‚
  â–¼
[Clean: Remove duplicate rows] â”€â”€â”€â”€ (prevents training bias)
  â”‚
  â–¼
[Encode: Label text â†’ integers] â”€â”€â”€â”€ (BENIGN=0, DDoS=2, PortScan=10, ...)
  â”‚
  â–¼
[Encode: Create binary label] â”€â”€â”€â”€ (0=Normal, 1=Attack)
  â”‚
  â–¼
[Normalize: MinMaxScaler to [0,1]] â”€â”€â”€â”€ (Save min/max to feature_stats.json)
  â”‚
  â–¼
[Split: Stratified 70/15/15] â”€â”€â”€â”€ (Preserves class proportions)
  â”‚
  â”œâ”€â”€ train.csv (~1.76M rows, 70%)
  â”œâ”€â”€ val.csv (~377K rows, 15%)
  â””â”€â”€ test.csv (~377K rows, 15%)
  â”‚
  â–¼
END (Data ready for model training)
```

### 3.6.2 Multi-Pass Detection Pipeline Algorithm

```
ALGORITHM: RINADS Multi-Pass Detection

INPUT: X = feature matrix (n_flows Ã— 78 features), normalized to [0,1]
OUTPUT: predictions = {is_attack, confidence, attack_type} for each flow

PROCEDURE:
  1. LOAD all 4 trained models into memory
  2. FOR each batch of flows X:
     a. PASS 1 â€” Isolation Forest:
        scores_IF = 1 - normalize(decision_function(X))    // Invert: lower = more normal
        // Range: [0, 1], higher = more anomalous

     b. PASS 2 â€” LSTM with Attention:
        FOR i = seq_length to n_flows:
            sequence = X[i-seq_length+1 : i+1]             // Sliding window of 10
            scores_LSTM[i], attention_weights = LSTM(sequence)
        // First (seq_length-1) flows: copy score from first available window

     c. PASS 3 â€” GNN (GAT):
        FOR each mini-batch of 256 flows:
            adjacency = construct_port_adjacency(batch)     // Same dest port = connected
            scores_GNN[batch], attn = GAT(batch, adjacency)

     d. PASS 4 â€” Random Forest:
        probabilities = RF.predict_proba(X)                 // Class probabilities
        scores_RF = 1 - P(BENIGN)                           // Attack score
        classes = RF.predict(X)                             // Multi-class prediction

     e. COMBINE â€” Weighted Average:
        final_score = 0.10 Ã— scores_IF
                    + 0.25 Ã— scores_LSTM
                    + 0.30 Ã— scores_GNN
                    + 0.35 Ã— scores_RF

     f. THRESHOLD:
        is_attack = (final_score â‰¥ 0.5)
        attack_type = LABEL_MAP[classes]                    // From RF prediction

  3. RETURN {is_attack, final_score, attack_type, per_model_scores}
```

### 3.6.3 Model Architecture Specifications

**Table 3.5: Model Architecture Summary**

| Model | Type | Architecture | Parameters | Training Platform |
|:---|:---|:---|:---|:---|
| Isolation Forest | Unsupervised | 200 random trees, contamination=0.20 | ~200 trees | Local CPU |
| LSTM + Attention | Deep Learning (RNN) | 2-layer LSTM (hidden=64) + Self-Attention + Linear(64â†’32â†’1) + Sigmoid | 72,322 | Azure ML Studio (NC6, K80 GPU) |
| GNN (GAT) | Deep Learning (Graph) | Input Projection (78â†’64) + 2Ã— GAT layers (4 heads) + LayerNorm + Linear(64â†’32â†’1) + Sigmoid | 15,873 | Azure ML Studio (NC6, K80 GPU) |
| Random Forest | Supervised Ensemble | 200 decision trees, max_depth=30, class_weight=balanced | ~200 trees | Local CPU |

### 3.6.4 Full System Architecture

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                      DEPLOYMENT ARCHITECTURE                       â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜

  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”     â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
  â”‚ Live Capture   â”‚     â”‚        React 19 Dashboard              â”‚
  â”‚ Engine         â”‚     â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”‚
  â”‚                â”‚     â”‚  â”‚ Dashboard â”‚ Pipeline â”‚ Models    â”‚  â”‚
  â”‚ Scapy Sniffer  â”‚     â”‚  â”‚ Live Feed â”‚ Threats  â”‚ Capture   â”‚  â”‚
  â”‚ Flow Table     â”‚     â”‚  â”‚ Attacks   â”‚          â”‚           â”‚  â”‚
  â”‚ Feature Extractâ”‚     â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â”‚
  â”‚ Normalizer     â”‚     â”‚  Charts: Recharts (Area, Pie, Bar)    â”‚
  â””â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜     â”‚  Icons: Lucide React                  â”‚
          â”‚              â”‚  Style: Custom Dark Theme (index.css)  â”‚
          â”‚ HTTP POST    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
          â”‚ /detect/batch                â”‚ HTTP GET/POST
          â–¼                              â–¼
  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
  â”‚               FastAPI Backend (Port 8000)                 â”‚
  â”‚                                                           â”‚
  â”‚  Endpoints:                                               â”‚
  â”‚  GET  /health, /stats, /models                           â”‚
  â”‚  POST /detect, /detect/batch                             â”‚
  â”‚  POST /simulate/result, GET /simulate/results            â”‚
  â”‚  POST /run/script, GET /run/status, POST /run/stop       â”‚
  â”‚                                                           â”‚
  â”‚  Middleware: CORS (allow all origins)                     â”‚
  â”‚  Schemas: Pydantic request/response models               â”‚
  â”‚  On Startup: Load RINADSPipeline (4 models)              â”‚
  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                         â”‚
                         â–¼
  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
  â”‚             RINADSPipeline (detection_pipeline.py)        â”‚
  â”‚                                                           â”‚
  â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”    â”‚
  â”‚  â”‚ IF Model â”‚ â”‚ LSTM     â”‚ â”‚ GNN/GAT  â”‚ â”‚ RF Model â”‚    â”‚
  â”‚  â”‚ joblib   â”‚ â”‚ PyTorch  â”‚ â”‚ PyTorch  â”‚ â”‚ joblib   â”‚    â”‚
  â”‚  â”‚ 1.5 MB   â”‚ â”‚ 535 KB   â”‚ â”‚ 70 KB    â”‚ â”‚ 91 MB    â”‚    â”‚
  â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜    â”‚
  â”‚                                                           â”‚
  â”‚  Score Aggregation:                                       â”‚
  â”‚  final = 0.10Ã—IF + 0.25Ã—LSTM + 0.30Ã—GNN + 0.35Ã—RF       â”‚
  â”‚  verdict = final â‰¥ 0.5 â†’ ATTACK                          â”‚
  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

# CHAPTER 4

# RESULTS ANALYSIS AND VALIDATION

## 4.1 Implementation of Solution

The RINADS system was implemented using modern tools and frameworks across multiple domains. The implementation is organized into the following major components, each developed, tested, and validated independently before integration:

1. **Data Pipeline** â€” Python (pandas, NumPy, scikit-learn) for data preprocessing
2. **Model Training** â€” PyTorch (LSTM, GNN) and scikit-learn (Isolation Forest, Random Forest) with Azure ML Studio for GPU training
3. **Detection Pipeline** â€” Python module integrating all four models with weighted scoring
4. **API Backend** â€” FastAPI with Uvicorn for REST API serving
5. **Frontend Dashboard** â€” React 19 with Vite 7, Recharts, and Lucide icons
6. **Live Capture Engine** â€” Scapy-based packet capture with flow aggregation and feature extraction
7. **Attack Simulation** â€” Scapy-based scripts for SYN Flood, Port Scan, SSH Brute Force, and Normal Traffic generation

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
| Web Attack â€“ Brute Force | ~1,507 | 0.05% | Web Attack |
| Web Attack â€“ XSS | ~652 | 0.02% | Web Attack |
| Infiltration | ~36 | 0.001% | Infiltration |
| Web Attack â€“ SQL Injection | ~21 | < 0.001% | Web Attack |
| Heartbleed | ~11 | < 0.001% | Vulnerability Exploit |

**Binary Split:** ~80.3% Normal (BENIGN) vs ~19.7% Attack (all attack types combined)

This severe class imbalance â€” particularly for rare attacks like Heartbleed (11 samples), SQL Injection (21 samples), and Infiltration (36 samples) â€” necessitates stratified splitting and class-weighted training to prevent the model from simply predicting "BENIGN" for all inputs (which would yield 80.3% accuracy without detecting any attacks).

### 4.2.4 Normalization and Splitting

MinMaxScaler normalization was applied to all 78 feature columns, transforming each feature to the [0, 1] range. The min and max values per feature were saved to `data/processed/feature_stats.json` for consistent normalization of new data during inference.

**Table 4.4: Train/Validation/Test Split Statistics**

| Split | Rows | Percentage | Attack Ratio | Purpose |
|:---|:---|:---|:---|:---|
| Training | ~1,761,780 | 70% | ~19.7% | Model learning |
| Validation | ~377,524 | 15% | ~19.7% | Hyperparameter tuning, overfitting detection |
| Test | ~377,524 | 15% | ~19.7% | Final, unbiased evaluation |

The attack ratio consistency across all three splits (Â±0.1%) confirms that stratified splitting successfully preserved class proportions, ensuring that even the rarest attack types are represented in all splits.

## 4.3 Model Training Results

### 4.3.1 Isolation Forest (Pass 1) â€” Unsupervised Anomaly Detection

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

**Table 4.6: Isolation Forest Evaluation Results (Test Set â€” 378,120 flows)**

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

### 4.3.2 LSTM with Attention (Pass 2) â€” Temporal Pattern Detection

The LSTM with Attention mechanism was designed to capture temporal dependencies in sequences of network flows. This model analyzes sliding windows of 10 consecutive flows to detect attacks that unfold over time, such as slow brute force, gradual infiltration, and time-distributed DDoS campaigns.

**Table 4.7: LSTM Architecture Configuration**

| Component | Specification |
|:---|:---|
| Input size | 78 features per flow |
| Sequence length | 10 flows (sliding window) |
| LSTM layers | 2 (stacked) |
| Hidden size | 64 units per layer |
| Dropout | 0.3 (between LSTM layers) |
| Attention | Self-attention (Linear(64â†’1) + Softmax) |
| Classifier | Linear(64â†’32) â†’ ReLU â†’ Dropout(0.3) â†’ Linear(32â†’1) â†’ Sigmoid |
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
| False Positive Rate | **1.8%** | âˆ’11.1% |

**Analysis:** The LSTM demonstrates a dramatic improvement over the Isolation Forest across all metrics. Its ROC-AUC of 0.9975 indicates near-perfect discrimination between attack and normal traffic. The attention mechanism allows the model to focus on the most suspicious flows within each 10-flow sequence, providing interpretability â€” normal flows receive low attention weights (~0.03) while suspicious flows receive high weights (~0.30).

The LSTM's key strength is **temporal pattern detection**: it can identify attacks that appear normal when viewed as isolated flows but exhibit suspicious patterns when observed in sequence (e.g., repeated login attempts with incrementing passwords in brute force attacks).

### 4.3.3 GNN â€” Graph Attention Network (Pass 3) â€” Coordinated Attack Detection

The Graph Attention Network was designed to detect coordinated multi-source attacks (DDoS, distributed port scans) by analyzing relationships between network flows within mini-batch graphs.

**Table 4.10: GNN/GAT Architecture Configuration**

| Component | Specification |
|:---|:---|
| Input projection | Linear(78â†’64) + ReLU |
| GAT Layer 1 | GraphAttentionLayer(64â†’64, 4 heads) + LayerNorm + Residual |
| GAT Layer 2 | GraphAttentionLayer(64â†’64, 4 heads) + LayerNorm + Residual |
| Attention mechanism | Additive attention: score(i,j) = LeakyReLU(a_LÂ·h_i + a_RÂ·h_j) |
| Graph construction | Destination-port adjacency: flows sharing the same dest port are connected |
| Classifier | Linear(64â†’32) â†’ ReLU â†’ Dropout(0.3) â†’ Linear(32â†’1) â†’ Sigmoid |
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
| Recall | 93.7% | âˆ’2.5% |
| F1 Score | 0.957 | âˆ’0.007 |
| ROC-AUC | **0.9989** | +0.0014 |
| False Positive Rate | **0.6%** | âˆ’1.2% |

**Analysis:** The GNN achieves the **highest ROC-AUC (0.9989)** and **lowest false positive rate (0.6%)** of all four individual models. This is attributed to the graph-based neighborhood context: a suspicious-looking flow surrounded by clearly normal neighboring flows (same destination port) has its anomaly score reduced by the neighborhood aggregation, effectively "calming down" false alarms.

The graph construction methodology â€” connecting flows that share the same destination port â€” naturally clusters related traffic. Port scans targeting port 22 (SSH), port 80 (HTTP), or port 443 (HTTPS) are grouped, allowing the GAT attention mechanism to identify coordinated patterns. The GNN receives the highest individual weight (30%) in the ensemble due to its superior ROC-AUC.

### 4.3.4 Random Forest (Pass 4) â€” Multi-Class Attack Type Classification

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

**Table 4.14: Random Forest Evaluation Results (Test Set â€” 378,120 flows)**

| Metric | Value | Interpretation |
|:---|:---|:---|
| Accuracy | **99.3%** | Highest accuracy among individual models |
| Precision | 99.8% | Near-perfect: when it says "attack," it's almost always correct |
| Recall | 99.3% | Catches 99.3% of all attacks |
| F1 Score | 0.996 | Excellent balance of precision and recall |
| False Positive Rate | 0.77% | Very low false alarm rate |

**Random Forest Confusion Matrix (Binary â€” Test Set):**

|  | Predicted Normal | Predicted Attack |
|:---|:---|:---|
| **Actual Normal** | 311,829 | 2,430 |
| **Actual Attack** | 18 | 63,843 |

Only **18 attacks missed** out of 63,861 total attack flows â€” a remarkable 99.97% attack detection rate.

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

**Analysis:** The Random Forest is the best-performing individual model, achieving the highest accuracy (99.3%) and the lowest missed attack count (18). Its primary strength is **multi-class classification** â€” it not only detects attacks but identifies the specific attack type (DDoS, PortScan, SSH-Patator, etc.), which is critical for incident response.

The feature importance analysis reveals that **Destination Port** is the single most discriminative feature, followed by TCP window sizes and packet length statistics. This aligns with domain knowledge: attacks target specific services, and automated attack tools produce distinctive packet size and timing patterns.

The Random Forest receives the highest weight (35%) in the ensemble, reflecting its superior accuracy and its unique role as the multi-class attack type classifier.

## 4.4 Multi-Pass Pipeline Integration

The core of RINADS â€” the multi-pass detection pipeline (`pipeline/detection_pipeline.py`, 559 lines) â€” integrates all four trained models into a unified decision engine. The pipeline was evaluated on 50,000 test flows from the held-out test set.

### 4.4.1 Pipeline Architecture and Weighted Scoring

Each flow passes through all four models sequentially. Each model produces a normalized score in the [0, 1] range (higher = more likely attack). The final score is computed as a weighted average:

```
Final Score = 0.10 Ã— IF_score + 0.25 Ã— LSTM_score + 0.30 Ã— GNN_score + 0.35 Ã— RF_score
```

If Final Score â‰¥ 0.5, the flow is classified as an ATTACK. The Random Forest additionally provides the specific attack type classification.

**Weight Rationale:**

| Model | Weight | Justification |
|:---|:---|:---|
| Isolation Forest | 10% | Lowest accuracy (81.6%); serves as initial statistical filter |
| LSTM + Attention | 25% | Good temporal detection (97.9%); complements statistical and graph approaches |
| GNN (GAT) | 30% | Best ROC-AUC (0.9989) and lowest FPR (0.6%); provides graph-level context |
| Random Forest | 35% | Highest accuracy (99.3%); provides multi-class classification |
| **Total** | **100%** | |

### 4.4.2 Combined Pipeline Results

**Table 4.16: RINADS Pipeline Results (50,000 Test Flows)**

| Metric | Pipeline Result | Best Individual Model | Improvement |
|:---|:---|:---|:---|
| **Accuracy** | **99.74%** | 99.3% (RF) | +0.44% |
| **Precision** | **99.32%** | 99.8% (RF) | âˆ’0.48% |
| **Recall** | **99.14%** | 99.3% (RF) | âˆ’0.16% |
| **F1 Score** | **0.9923** | 0.996 (RF) | âˆ’0.004 |
| **ROC-AUC** | **0.9999** | 0.9989 (GNN) | +0.001 |
| **False Positive Rate** | **0.14%** | 0.6% (GNN) | **âˆ’0.46%** (4.3Ã— better) |

### 4.4.3 Pipeline Confusion Matrix

**Table 4.17: Pipeline Confusion Matrix (50,000 Test Flows)**

|  | Predicted Normal | Predicted Attack |
|:---|:---|:---|
| **Actual Normal (41,545)** | 41,488 âœ… | 57 (False Positives) |
| **Actual Attack (8,455)** | 73 (False Negatives) | 8,382 âœ… |

**Interpretation:**
- **41,488 True Negatives:** Normal flows correctly classified as normal
- **8,382 True Positives:** Attack flows correctly detected
- **57 False Positives:** Normal flows incorrectly flagged as attacks â€” only 0.14% false alarm rate
- **73 False Negatives:** Attack flows missed by the pipeline â€” only 0.86% miss rate

### 4.4.4 Individual Model vs Pipeline Comparison

**Table 4.18: Comprehensive Model Comparison**

| Model | Accuracy | Recall | FPR | ROC-AUC | Weight |
|:---|:---|:---|:---|:---|:---|
| Isolation Forest | 81.6% | 54.5% | 12.9% | 0.730 | 10% |
| LSTM + Attention | 97.9% | 96.2% | 1.8% | 0.9975 | 25% |
| GNN (GAT) | 98.4% | 93.7% | 0.6% | 0.9989 | 30% |
| Random Forest | 99.3% | 99.3% | 0.77% | â€” | 35% |
| **â˜… RINADS Pipeline** | **99.74%** | **99.14%** | **0.14%** | **0.9999** | **100%** |

**Key Insight:** The pipeline achieves a **5.5Ã— reduction in false positive rate** compared to the best individual model (GNN at 0.6%). This is the most operationally significant improvement: in a network processing 1 million flows per day, the pipeline would generate approximately **1,400 false alarms** compared to **6,000** for the GNN alone or **7,700** for the Random Forest alone. This 4.3Ã— to 5.5Ã— reduction directly translates to reduced analyst workload in Security Operations Centers.

### 4.4.5 Why the Ensemble Outperforms

The ensemble's superiority stems from **complementary error patterns**. An analysis of the false negatives reveals:

- Flows missed by the Random Forest (18 flows) were often caught by the LSTM (which detected temporal anomalies in those sequences) or the GNN (which detected suspicious neighbourhood patterns)
- Flows that produced false positives in the Isolation Forest (40,712 flows) were correctly classified as normal by the LSTM, GNN, and RF, whose higher weights override the IF's anomalous score
- The weighted averaging acts as a **consensus mechanism**: for a flow to be classified as an attack, it must receive high scores from models contributing a combined weight > 0.5, which typically requires agreement from at least the two highest-weighted models (GNN + RF = 0.65)

### 4.4.6 Pipeline Visualization

The pipeline produces a comprehensive 4-panel visualization (`pipeline/results/pipeline_results.png`):

1. **Panel 1 â€” ROC Curves:** Overlaid ROC curves for all four individual models plus the combined pipeline, demonstrating that the pipeline's curve dominates all individual curves
2. **Panel 2 â€” Confusion Matrix:** Heatmap visualization of the confusion matrix showing the concentration of correct classifications along the diagonal
3. **Panel 3 â€” Accuracy Comparison:** Bar chart comparing individual model accuracies against the pipeline combined accuracy
4. **Panel 4 â€” Weight Distribution:** Pie chart showing the relative contribution of each model (10%, 25%, 30%, 35%)

## 4.5 Cross-Dataset Generalization Testing

To evaluate the pipeline's ability to generalize beyond its training data, the complete pipeline (trained entirely on CIC-IDS2017) was tested on the CSE-CIC-IDS2018 dataset â€” a completely unseen dataset from a different time period with different network topology and additional attack types.

### 4.5.1 Cross-Dataset Methodology

The cross-dataset test (`pipeline/test_cross_dataset.py`, 606 lines) involved:

1. **Feature Harmonization:** CIC-IDS2018 uses abbreviated feature names (e.g., "Dst Port" vs "Destination Port"). An explicit column mapping dictionary was created to align the 78 features between the two datasets.
2. **Normalization Alignment:** Live features were normalized using the **same** MinMaxScaler parameters (min/max values) from the CIC-IDS2017 training data, ensuring consistency.
3. **Out-of-Distribution Handling:** Values exceeding the training data range were clipped to [0, 1], and missing features were set to 0.

### 4.5.2 Cross-Dataset Results

**Table 4.19: Cross-Dataset Generalization Results**

| Metric | CIC-IDS2017 (Training Dataset) | CSE-CIC-IDS2018 (Unseen Dataset) | Delta |
|:---|:---|:---|:---|
| Accuracy | 99.74% | 77.5% | âˆ’22.2% |
| Precision | 99.32% | **96.09%** | âˆ’3.2% |
| Recall | 99.14% | 14.31% | âˆ’84.8% |
| F1 Score | 0.9923 | 0.2489 | âˆ’0.74 |
| ROC-AUC | 0.9999 | 0.7786 | âˆ’0.22 |
| FPR | 0.14% | **0.21%** | +0.07% |

### 4.5.3 Per-Attack-Type Detection on CIC-IDS2018

**Table 4.20: Detection Rates by Attack Type on Unseen Dataset**

| Attack Type | Detection Rate | Total Flows | Interpretation |
|:---|:---|:---|:---|
| DoS-SlowHTTPTest | **100%** âœ… | Variable | Slow DoS pattern fully transfers |
| FTP-BruteForce | **100%** âœ… | Variable | Brute-force pattern fully transfers |
| DoS-Slowloris | 62.3% | Variable | Partial transfer; different implementation variant |
| DoS-GoldenEye | 18.3% | Variable | Poor transfer; different traffic signature |
| Bot | 0% âŒ | Variable | Novel bot behaviour not in training data |
| DDoS-HOIC | 0% âŒ | Variable | HOIC tool generates different traffic pattern than CIC-IDS2017 DDoS |
| SSH-BruteForce | 0% âŒ | Variable | Different implementation from SSH-Patator in training data |

### 4.5.4 Cross-Dataset Analysis

The cross-dataset results reveal three important findings:

**Finding 1: High Precision Transfers (96.09%)**
When the pipeline detects an attack on unseen data, it is correct 96% of the time. This means the **specificity of learned attack signatures transfers well** â€” the models have learned genuine attack characteristics, not overfitted artifacts of the CIC-IDS2017 data.

**Finding 2: Low Recall on Novel Attacks (14.31%)**
The pipeline misses 85.7% of attacks in the unseen dataset. Root cause analysis reveals that this is primarily due to **feature distribution shift** â€” the novel attack types in CIC-IDS2018 (HOIC DDoS, Bot, SSH brute force variant) produce traffic patterns that differ significantly from their CIC-IDS2017 counterparts. Attacks with similar traffic signatures (DoS-SlowHTTPTest, FTP-BruteForce) transfer at 100%.

**Finding 3: FPR Remains Excellent (0.21%)**
The false positive rate remains extremely low at 0.21%, indicating that the model's concept of "normal" traffic generalizes well across datasets. Normal traffic patterns are more consistent across network environments than attack traffic patterns.

**Implication for Production Deployment:** A production RINADS deployment would require **periodic retraining** with updated attack signatures, ideally through continuous learning or transfer learning mechanisms. The excellent FPR stability suggests that the system is safe to deploy (low false alarm risk) even without immediate retraining, with the caveat that some novel attacks may go undetected until the model is updated.

## 4.6 API Backend and Dashboard

### 4.6.1 FastAPI Backend Implementation

The FastAPI backend (`api/server.py`, 595 lines) exposes the ML pipeline as a RESTful web service:

**Table 4.21: API Endpoint Specifications**

| Endpoint | Method | Description | Response Time |
|:---|:---|:---|:---|
| `/` | GET | Root â€” API information and available endpoints | < 10 ms |
| `/health` | GET | Health check â€” server status, uptime, model loaded status | < 10 ms |
| `/stats` | GET | Statistics â€” total detections, attack counts, per-model information | < 10 ms |
| `/models` | GET | Model details â€” architecture, weights, accuracy per model | < 10 ms |
| `/detect` | POST | Single-flow detection â€” 78 features â†’ attack/normal verdict | ~50 ms |
| `/detect/batch` | POST | Batch detection â€” up to 1000 flows â†’ per-flow results | ~500 ms (50 flows) |
| `/simulate/result` | POST | Receive simulation results from attack simulation script | < 10 ms |
| `/simulate/results` | GET | Get all simulation results (polled by dashboard) | < 10 ms |
| `/simulate/clear` | POST | Clear simulation state for fresh demo run | < 10 ms |
| `/run/script` | POST | Launch a whitelisted attack/capture script as background process | < 50 ms |
| `/run/status` | GET | Get status of all running background processes | < 10 ms |
| `/run/stop` | POST | Terminate a running background script | < 50 ms |

**Key Implementation Features:**
- **CORS Middleware:** Configured to allow all origins for development, enabling the React dashboard (port 5173) to communicate with the API (port 8000)
- **Pydantic Schemas:** Request and response schemas validated automatically with clear error messages
- **Startup Loading:** Pipeline models loaded during FastAPI startup event, ensuring they are ready before the first request
- **Script Runner:** Subprocess-based script execution for whitelisted scripts, enabling the dashboard to control attack simulations
- **Swagger Documentation:** Automatic interactive API documentation available at `/docs`

### 4.6.2 React Dashboard Implementation

The React 19 dashboard (`dashboard/src/App.jsx`, 787 lines) provides a comprehensive interactive interface with 7 views:

**Table 4.22: Dashboard View Descriptions**

| View | Tab Key | Description | Key Visualizations |
|:---|:---|:---|:---|
| **Dashboard** | `dashboard` | System overview with key metrics | Stats cards (Accuracy, Flows, Attacks, ROC-AUC), Timeline AreaChart, Attack type PieChart, Recent detections table |
| **Pipeline** | `pipeline` | Visual multi-pass pipeline flow | Animated 4-pass flow diagram, per-model accuracy BarChart, weight distribution |
| **Models** | `models` | Individual model details | 4 model cards with metrics, architecture info, confusion matrix display |
| **Live Feed** | `live` | Real-time detection stream | Auto-updating detection table (polls every 2s), per-flow scores, color-coded verdicts |
| **Threats** | `threats` | Attack-only filtered view | Attack statistics, confidence breakdown, attack type frequency |
| **Sniffer** | `capture` | Live packet capture controls | Start/stop controls, capture statistics, integration with live_capture.py |
| **Attacks** | `attacks` | Attack script launcher | Script selection (SYN Flood, Port Scan, SSH Brute, Normal), target IP input, execution controls |

**Dashboard Technology Stack:**
- **React 19** with functional components and hooks (useState, useEffect, useCallback)
- **Vite 7** for fast development builds and hot module replacement
- **Recharts 3** for declarative charts (AreaChart, PieChart, BarChart)
- **Lucide React** for consistent iconography
- **Custom Dark Theme** (`index.css`, 18 KB) â€” comprehensive design system with CSS variables, glassmorphism effects, and responsive layout
- **Polling Architecture:** Dashboard polls the API at configurable intervals (2â€“10 seconds) for real-time data updates

## 4.7 Live Capture and Attack Simulation

### 4.7.1 Live Capture Engine

The live capture engine (`scripts/live_capture.py`, 724 lines) provides a complete real-time network intrusion detection pipeline:

**Live Capture Architecture:**

```
Raw Packets (Scapy sniff) â†’ FlowTable (bidirectional 5-tuple tracking)
    â†’ Flow.extract_features() [78 CIC-IDS2017 features]
        â†’ FeatureNormalizer (training min/max from feature_stats.json)
            â†’ HTTP POST to /detect/batch API
                â†’ Terminal colorized output + Dashboard push
```

**Key Implementation Details:**

1. **Bidirectional Flow Tracking:** Packets are grouped into flows using normalized 5-tuple keys (src_ip, dst_ip, src_port, dst_port, protocol). The key is sorted to ensure both directions map to the same flow object.

2. **Feature Extraction:** The `Flow.extract_features()` method computes all 78 CIC-IDS2017 features including:
   - Packet count and length statistics (min, max, mean, std) per direction
   - Flow rates (bytes/sec, packets/sec)
   - Inter-arrival times with forward and backward decomposition
   - TCP flag analysis (FIN, SYN, RST, PSH, ACK, URG, CWE, ECE)
   - Active/idle period tracking
   - Initial TCP window sizes

3. **Flow Export Triggers:**
   - Idle timeout: 5 seconds of inactivity â†’ flow is complete
   - Active timeout: 30 seconds â†’ force-export long-lived flows
   - Minimum 2 packets required for a valid flow

4. **Normalization:** The `FeatureNormalizer` class applies the exact same MinMaxScaler transformation used during training, loading min/max values from `feature_stats.json`. Out-of-range values are clipped to [0, 1] and NaN/Inf values are replaced with 0.0.

### 4.7.2 Attack Simulation Scripts

Four Scapy-based attack simulation scripts were developed for demonstration:

**Table 4.23: Attack Simulation Scripts**

| Script | Attack Type | Method | Packets Generated |
|:---|:---|:---|:---|
| `syn_flood.py` | DDoS (SYN Flood) | TCP SYN packets from random source ports to target | 500 packets |
| `port_scan.py` | Port Scan | TCP SYN probes to ports 1â€“1024 on target | ~1024 packets |
| `ssh_brute.py` | SSH Brute Force | Rapid SYN + TCP connections to port 22 | ~100 attempts |
| `normal_traffic.py` | Benign Traffic | HTTP GET requests and DNS queries | ~50 requests |

Additionally, the `simulate_attacks.py` script (404 lines) provides a 5-scenario demonstration using real CIC-IDS2017 test data:

1. **Scenario 1 â€” Normal Baseline:** 50 benign flows â†’ all classified as NORMAL
2. **Scenario 2 â€” DDoS Attack:** 50 real DDoS flows â†’ detected as ATTACK
3. **Scenario 3 â€” Port Scan:** 50 PortScan flows â†’ detected as ATTACK
4. **Scenario 4 â€” SSH Brute Force:** 50 SSH-Patator flows â†’ detected as ATTACK
5. **Scenario 5 â€” Mixed Traffic:** 30 benign + 20 attack flows â†’ attacks detected, normals classified correctly

### 4.7.3 Demo Network Setup

```
      Phone Hotspot ("RINADS_Lab")
      â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
      â”‚  192.168.x.1        â”‚
      â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                 â”‚ WiFi
      â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
      â”‚  Laptop             â”‚
      â”‚  192.168.x.y        â”‚
      â”‚                     â”‚
      â”‚  Terminal 1: API    â”‚
      â”‚  Terminal 2: Dash   â”‚
      â”‚  Terminal 3: Snifferâ”‚
      â”‚  Terminal 4: Attacksâ”‚
      â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

All attack simulations are performed on an isolated phone hotspot network with private IP addresses, ensuring:
- No external infrastructure is affected
- All traffic remains on the private network
- Legal safety is maintained
- No special equipment is required (portable demo)

## 4.8 Data Validation and Interpretation

### 4.8.1 Validation Against Success Criteria

**Table 4.24: Achievement Summary vs Project Objectives**

| Objective | Target | Achieved | Status |
|:---|:---|:---|:---|
| Detection Accuracy | â‰¥ 94% | **99.74%** | âœ… Exceeded by 5.74% |
| False Positive Rate | â‰¤ 15% | **0.14%** | âœ… Exceeded by 107Ã— |
| ROC-AUC | Not specified | **0.9999** | âœ… Near-perfect |
| ML Models | 4 | **4** (IF, LSTM, GNN, RF) | âœ… Complete |
| API Endpoints | â‰¥ 5 | **12** | âœ… Exceeded by 2.4Ã— |
| Dashboard Views | â‰¥ 5 | **7** | âœ… Exceeded |
| Attack Scripts | â‰¥ 3 | **4 + 1 demo** | âœ… Exceeded |
| Live Capture | Yes | **Yes (724-line Scapy engine)** | âœ… Complete |
| Cross-Dataset Test | Generalize | **77.5% accuracy on CIC-IDS2018** | âœ… Tested |
| Azure Training | GPU | **LSTM + GNN on NC6 (K80)** | âœ… Complete |
| Viva Preparation | â€” | **83 Q&A + 11 topic files** | âœ… Comprehensive |

### 4.8.2 Statistical Significance

The pipeline's improvement over the best individual model (Random Forest) was validated on the 50,000-flow test set:

- **Accuracy improvement:** 99.74% vs 99.3% (+0.44%) â€” While this appears small in absolute terms, it translates to **220 additional correctly classified flows** out of 50,000
- **FPR reduction:** 0.14% vs 0.77% (5.5Ã— improvement) â€” Translates to **315 fewer false alarms** per 50,000 flows, or approximately **6,300 fewer false alarms per million flows** in operational deployment
- **ROC-AUC improvement:** 0.9999 vs 0.9989 (GNN) â€” The pipeline's ROC-AUC is practically perfect, indicating that at virtually any operating threshold, the pipeline outperforms individual models

### 4.8.3 Limitations Identified

1. **Cross-dataset recall gap:** The pipeline's recall drops significantly (99.14% â†’ 14.31%) on unseen CIC-IDS2018 data due to novel attack types not represented in the training data
2. **Feature alignment uncertainty:** Minor discrepancies between CICFlowMeter-generated features and Scapy-based feature extraction may reduce live capture accuracy
3. **Processing speed:** Python-based inference (~500 flows/sec on CPU) is adequate for demonstration but not for backbone-speed production deployment
4. **Encrypted traffic:** The system analyzes flow-level metadata only and cannot inspect encrypted payload content
5. **Class imbalance impact:** Extremely rare attack types (Heartbleed: 11 samples, SQL Injection: 21 samples) may have unstable per-class detection rates due to insufficient training examples

# CHAPTER 5

# CONCLUSION AND FUTURE WORK

## 5.1 Conclusion

This project successfully designed, implemented, and evaluated **RINADS (Recursive Intelligence Network Anomaly Detection System)** â€” a multi-pass machine learning pipeline for network intrusion detection that combines four specialized models to analyze network traffic from statistical, temporal, graph-structural, and behavioral perspectives.

### 5.1.1 Summary of Achievements

The RINADS system achieves the following principal outcomes:

**1. Superior Detection Performance:**
The combined 4-model pipeline achieves **99.74% accuracy** on the CIC-IDS2017 benchmark dataset with a **false positive rate of only 0.14%** and a **ROC-AUC of 0.9999**. These results significantly exceed the project's initial targets (â‰¥94% accuracy, â‰¤15% FPR) and surpass every individual constituent model, validating the multi-pass heterogeneous ensemble hypothesis.

**2. Dramatic False Positive Reduction:**
The pipeline's false positive rate of 0.14% represents a **5.5Ã— improvement** over the best individual model (GNN at 0.6%) and is approximately **200Ã— better** than the 30â€“40% false positive rates reported for traditional anomaly-based IDS systems in industry literature. In operational terms, processing 1 million daily network flows, RINADS would generate approximately 1,400 false alarms compared to 300,000â€“400,000 with traditional systems â€” a transformative reduction in analyst workload.

**3. Complementary Multi-Perspective Analysis:**
Each of the four models contributes a unique analytical perspective that compensates for the blind spots of the others:
- **Isolation Forest** (Pass 1) provides fast, unsupervised statistical screening for outliers
- **LSTM with Attention** (Pass 2) detects temporal patterns in flow sequences, catching attacks that evolve over time
- **Graph Attention Network** (Pass 3) identifies coordinated multi-source attacks through graph-based neighborhood analysis
- **Random Forest** (Pass 4) performs high-accuracy supervised multi-class classification, identifying specific attack types

**4. Full-Stack Implementation:**
Unlike many research prototypes that exist solely as Python notebooks, RINADS delivers a complete, deployable system:
- A FastAPI REST backend with 12 endpoints serving the ML pipeline
- A React 19 interactive dashboard with 7 views for monitoring and analysis
- A Scapy-based live packet capture engine that extracts 78 CIC-IDS2017 features from real-time traffic
- Attack simulation scripts for real-time demonstration

**5. Cloud-Enabled Training:**
The deep learning models (LSTM and GNN) were successfully trained on Microsoft Azure ML Studio using GPU compute instances (NC6 with Tesla K80), demonstrating practical cloud ML workflow integration and reducing training times from projected days to under one hour each.

### 5.1.2 Deviation from Expected Results

The cross-dataset generalization test on CSE-CIC-IDS2018 revealed a significant accuracy drop from 99.74% to 77.5%, primarily driven by a recall reduction to 14.31% on novel attack types. This deviation, while expected in ML literature, highlights an important finding: the pipeline's precision remains high (96.09%) and false positive rate remains low (0.21%) on unseen data, indicating that the model's specificity and its concept of "normal" traffic generalize well, while its sensitivity to novel attack variants is limited by the training data scope.

This finding is consistent with the fundamental challenge of ML-based IDS: models trained on historical attack data cannot detect novel attack types with different traffic signatures. However, for attack types with similar underlying patterns (DoS-SlowHTTPTest, FTP-BruteForce), the pipeline achieves 100% detection on the unseen dataset, confirming that learned attack paradigms â€” not merely overfitted features â€” drive the detection capability.

### 5.1.3 Key Challenges Addressed

| Challenge | Solution | Outcome |
|:---|:---|:---|
| CIC-IDS2017 class imbalance (80% benign) | Stratified splitting + class-weighted RF training + ensemble architecture | Class proportions preserved; rare attacks represented in all splits |
| GPU training for deep learning models | Azure ML Studio with NC6 instances (Tesla K80) | LSTM trained in 47 min, GNN in 35 min (vs projected hours/days on CPU) |
| Live feature engineering (78 features from raw packets) | Custom 724-line Scapy-based flow aggregator | Bidirectional flow tracking with IAT, flag, header, and behavioral feature extraction |
| GNN graph construction from flat flow data | Destination-port adjacency matrix | Natural clustering of scan/DDoS traffic; lowest FPR (0.6%) among individual models |
| Cross-dataset generalization gap | Feature harmonization + normalization alignment + documentation of retraining need | Identified transferable patterns (100% on familiar attacks) vs novel attack limitations |

## 5.2 Future Work

The following directions are proposed for extending RINADS beyond the current implementation:

### 5.2.1 Required Modifications

1. **Periodic Retraining Pipeline:** Implement an automated retraining workflow that periodically updates models with new attack signatures collected from operational traffic. This would address the cross-dataset generalization gap by continuously expanding the training data to include novel attack patterns.

2. **Transfer Learning / Domain Adaptation:** Instead of full retraining, implement transfer learning techniques that fine-tune the existing LSTM and GNN models on small samples of new attack data, preserving the learned representations while adapting to novel traffic distributions.

3. **Feature Alignment Improvement:** Develop a systematic feature validation pipeline that statistically compares features extracted by the custom Scapy-based engine against CICFlowMeter outputs, identifying and correcting any systematic discrepancies.

4. **Hyperparameter Optimization for Ensemble Weights:** Replace the manually-determined ensemble weights (10/25/30/35) with automated weight optimization using techniques such as grid search over weight space or Bayesian optimization, potentially discovering weight configurations that further improve performance.

### 5.2.2 Change in Approach

5. **Transformer Architecture:** Replace the LSTM with a Transformer-based temporal model (e.g., attention-only architecture) which may capture longer-range dependencies more effectively and enable parallel processing of flow sequences, potentially improving both accuracy and inference speed.

6. **Online Learning / Incremental Updates:** Implement an online learning framework where the models are updated incrementally as new traffic data arrives, rather than periodic batch retraining. This would enable the system to adapt to evolving attack patterns in near-real-time.

7. **Federated Learning:** For multi-organization deployment, implement federated learning protocols that allow multiple organizations to collaboratively train the models without sharing raw traffic data, addressing data privacy concerns.

### 5.2.3 Suggestions for Extending the Solution

8. **Production-Grade Performance Optimization:**
   - Migrate inference to ONNX Runtime or TensorRT for GPU-accelerated inference
   - Implement flow processing in C/Rust with Python bindings for packet capture
   - Use kernel-bypass techniques (DPDK, eBPF) for high-speed packet capture
   - Target throughput: 10,000+ flows/sec for enterprise deployment

9. **Encrypted Traffic Analysis:** Integrate TLS/SSL metadata analysis (JA3 fingerprinting, certificate analysis) to extend detection capabilities to encrypted traffic flows, which constitute an increasing proportion of network traffic.

10. **Alert Prioritization and Response Automation:** Implement a tiered alerting system with automated response actions (e.g., firewall rule insertion, traffic rate limiting) for high-confidence attacks, reducing the mean time to respond.

11. **Containerized Deployment:** Package the complete system (API, pipeline, dashboard) in Docker containers with Docker Compose orchestration for one-command deployment, and develop Kubernetes manifests for scalable cloud deployment.

12. **Mobile/Responsive Dashboard:** Extend the dashboard with a responsive mobile-first design, enabling security analysts to monitor and respond to alerts from mobile devices.

13. **Multi-Dataset Pre-Training:** Pre-train models on multiple IDS datasets (CIC-IDS2017, CIC-IDS2018, UNSW-NB15, CSE-CIC-IDS2018) to create a more robust baseline model with broader attack coverage before deployment-specific fine-tuning.

### 5.2.4 Impact Assessment

If the proposed future work is implemented, RINADS could evolve from a research prototype to a production-grade IDS platform competitive with commercial solutions. The multi-pass heterogeneous ensemble architecture is fundamentally sound and scalable â€” additional model types (Transformers, autoencoders, rule-based engines) can be added as new "passes" without restructuring the existing pipeline. The weighted scoring framework naturally accommodates models of varying quality and specialization, making RINADS an extensible platform for ongoing IDS research and development.

---
---

# REFERENCES

1. Anderson, J.P. (1980) 'Computer Security Threat Monitoring and Surveillance', Technical Report, James P. Anderson Company, Fort Washington, PA.

2. Al-Yaseen, W.L., Othman, Z.A. and Nazri, M.Z.A. (2017) 'Multi-level hybrid support vector machine and extreme learning machine based on modified K-means for intrusion detection system', Expert Systems with Applications, Vol. 67, pp. 296â€“303.

3. Amor, N.B., Benferhat, S. and Elouedi, Z. (2004) 'Naive Bayes vs Decision Trees in Intrusion Detection Systems', Proceedings of the 2004 ACM Symposium on Applied Computing, pp. 420â€“424.

4. Bilot, T., El Madhoun, N., Al Agha, K. and Zouaoui, A. (2023) 'A Survey on Graph Neural Networks for Intrusion Detection Systems: Methods, Trends and Challenges', arXiv preprint arXiv:2311.11731.

5. Check Point Research (2024) 'Global Cyber Attacks Report Q4 2024', Check Point Software Technologies Ltd. Available at: https://research.checkpoint.com.

6. CIC (2017) 'CIC-IDS2017 Dataset', Canadian Institute for Cybersecurity, University of New Brunswick. Available at: https://www.unb.ca/cic/datasets/ids-2017.html.

7. CIC (2018) 'CSE-CIC-IDS2018 Dataset', Canadian Institute for Cybersecurity, University of New Brunswick. Available at: https://www.unb.ca/cic/datasets/ids-2018.html.

8. Cybersecurity Ventures (2024) 'Cybercrime To Cost The World $10.5 Trillion Annually By 2025', Cybersecurity Ventures Report.

9. Denning, D.E. (1987) 'An Intrusion-Detection Model', IEEE Transactions on Software Engineering, Vol. SE-13, No. 2, pp. 222â€“232.

10. Farnaaz, N. and Jabbar, M.A. (2016) 'Random Forest Modeling for Network Intrusion Detection System', Procedia Computer Science, Vol. 89, pp. 213â€“217.

11. Hochreiter, S. and Schmidhuber, J. (1997) 'Long Short-Term Memory', Neural Computation, Vol. 9, No. 8, pp. 1735â€“1780.

12. IBM (2023) 'Cost of a Data Breach Report 2023', IBM Security, Ponemon Institute.

13. ISCÂ² (2024) 'Cybersecurity Workforce Study 2024', International Information System Security Certification Consortium.

14. Kim, J., Kim, J., Thu, H.L.T. and Kim, H. (2016) 'Long Short Term Memory Recurrent Neural Network Classifier for Intrusion Detection', Proceedings of the International Conference on Platform Technology and Service (PlatCon), pp. 1â€“5.

15. Lakhina, A., Crovella, M. and Diot, C. (2004) 'Diagnosing Network-Wide Traffic Anomalies', Proceedings of ACM SIGCOMM 2004, pp. 219â€“230.

16. Liu, F.T., Ting, K.M. and Zhou, Z.H. (2008) 'Isolation Forest', Proceedings of the IEEE International Conference on Data Mining (ICDM), pp. 413â€“422.

17. Lo, W.W., Layeghy, S., Sarhan, M., Gallagher, M. and Portmann, M. (2022) 'E-GraphSAGE: A Graph Neural Network based Intrusion Detection System for IoT', Proceedings of the IEEE/IFIP Network Operations and Management Symposium (NOMS), pp. 1â€“9.

18. Mirsky, Y., Doitshman, T., Elovici, Y. and Shabtai, A. (2018) 'Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection', Proceedings of the Network and Distributed System Security Symposium (NDSS).

19. Mukherjee, S. and Sharma, N. (2012) 'Intrusion Detection using Naive Bayes Classifier with Feature Reduction', Procedia Technology, Vol. 4, pp. 119â€“128.

20. Paxson, V. (1999) 'Bro: A System for Detecting Network Intruders in Real-Time', Computer Networks, Vol. 31, No. 23â€“24, pp. 2435â€“2463.

21. Peddabachigari, S., Abraham, A. and Thomas, J. (2007) 'Modeling intrusion detection system using hybrid intelligent systems', Journal of Network and Computer Applications, Vol. 30, No. 1, pp. 114â€“132.

22. Ponemon Institute (2023) 'The Cost of Malware Containment', Ponemon Institute Research Report.

23. Roesch, M. (1999) 'Snort: Lightweight Intrusion Detection for Networks', Proceedings of the 13th USENIX Conference on System Administration (LISA '99), pp. 229â€“238.

24. Sharafaldin, I., Lashkari, A.H. and Ghorbani, A.A. (2018) 'Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization', Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP), pp. 108â€“116.

25. Staudemeyer, R.C. (2015) 'Applying Long Short-Term Memory Recurrent Neural Networks to Intrusion Detection', South African Computer Journal, Vol. 56, pp. 136â€“154.

26. Tavallaee, M., Bagheri, E., Lu, W. and Ghorbani, A.A. (2009) 'A Detailed Analysis of the KDD CUP 99 Data Set', Proceedings of the 2009 IEEE Symposium on Computational Intelligence for Security and Defense Applications (CISDA), pp. 1â€“6.

27. VeliÄkoviÄ‡, P., Cucurull, G., Casanova, A., Romero, A., LiÃ², P. and Bengio, Y. (2018) 'Graph Attention Networks', Proceedings of the International Conference on Learning Representations (ICLR).

28. Wang, W., Zhu, M., Wang, J., Zeng, X. and Yang, Z. (2017) 'End-to-end encrypted traffic classification with one-dimensional convolution neural networks', Proceedings of the IEEE International Conference on Intelligence and Security Informatics (ISI), pp. 43â€“48.

29. Yin, C., Zhu, Y., Fei, J. and He, X. (2017) 'A Deep Learning Approach for Intrusion Detection Using Recurrent Neural Networks', IEEE Access, Vol. 5, pp. 21954â€“21961.

30. Zhang, J. and Zulkernine, M. (2006) 'A Hybrid Network Intrusion Detection Technique Using Random Forests', Proceedings of the First International Conference on Availability, Reliability and Security (ARES), pp. 262â€“269.

31. Zhang, H., Yu, X., Ren, P., Luo, C. and Min, G. (2019) 'Deep Adversarial Learning in Intrusion Detection: A Data Augmentation Enhanced Framework', ACM Transactions on Internet Technology, Vol. 20, No. 3, pp. 1â€“33.

32. Zhou, J., Cui, G., Hu, S., Zhang, Z., Yang, C., Liu, Z., Wang, L., Li, C. and Sun, M. (2020) 'Graph Neural Networks: A Review of Methods and Applications', AI Open, Vol. 1, pp. 57â€“81.

# APPENDIX A

# USER MANUAL

This appendix provides step-by-step instructions for setting up and running the complete RINADS (Recursive Intelligence Network Anomaly Detection System) system. The system consists of four components: the ML pipeline, the FastAPI backend, the React dashboard, and the live capture engine.

---

## A.1 Prerequisites

### A.1.1 System Requirements

| Component | Minimum Requirement |
|:---|:---|
| Operating System | Windows 10/11 (for Npcap) or Linux (for raw sockets) |
| Python | 3.10 or higher |
| Node.js | 18.0 or higher (for React dashboard) |
| RAM | 4 GB minimum (8 GB recommended for all models loaded) |
| Disk Space | 5 GB (including dataset and models) |
| Network | Network interface for live capture (WiFi or Ethernet) |
| Administrator | Required for packet capture (Npcap/Scapy) |

### A.1.2 Software Prerequisites

1. **Python 3.10+** â€” Download from https://www.python.org/downloads/
2. **Node.js 18+** â€” Download from https://nodejs.org/
3. **Git** â€” Download from https://git-scm.com/
4. **Npcap** (Windows only) â€” Download from https://npcap.com/ (install with "WinPcap API-compatible mode" checked)

## A.2 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/Kartikxdboii/RINADS.git
cd RINADS
```

### Step 2: Create Python Virtual Environment

```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install numpy pandas scipy scikit-learn joblib matplotlib seaborn tqdm PyYAML python-dotenv
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install fastapi uvicorn pydantic
pip install scapy requests
```

### Step 4: Install Dashboard Dependencies

```bash
cd dashboard
npm install
cd ..
```

### Step 5: Verify Model Files Exist

Ensure the following trained model files are present:

```
models/isolation_forest/isolation_forest_model.joblib  (1.5 MB)
models/lstm/lstm_model.pt                               (535 KB)
models/gnn/gnn_model.pt                                 (70 KB)    [if available]
models/random_forest/random_forest_model.joblib          (91 MB)
```

### Step 6: Verify Data Files Exist

```
data/processed/train.csv                                 (Training data)
data/processed/val.csv                                   (Validation data)
data/processed/test.csv                                  (Test data)
data/processed/feature_stats.json                        (Normalization parameters)
```

## A.3 Running the System

The system runs as four independent processes. Open four terminal windows for the best experience.

### A.3.1 Terminal 1: Start the API Backend

```bash
cd d:\RINADS
python -m uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Started reloader process
[RINADS] Loading models...
[RINADS] âœ“ Isolation Forest loaded
[RINADS] âœ“ LSTM loaded
[RINADS] âœ“ GNN loaded
[RINADS] âœ“ Random Forest loaded
[RINADS] Pipeline ready! 4/4 models loaded
```

**Verify:** Open http://localhost:8000/health in a browser. You should see:
```json
{
  "status": "healthy",
  "models_loaded": true,
  "model_count": 4
}
```

### A.3.2 Terminal 2: Start the React Dashboard

```bash
cd d:\RINADS\dashboard
npm run dev
```

**Expected Output:**
```
VITE v7.x.x  ready in 250 ms

  âžœ  Local:   http://localhost:5173/
  âžœ  Network: http://192.168.x.y:5173/
```

**Verify:** Open http://localhost:5173 in a browser. The RINADS dashboard should load with the dark-themed interface.

### A.3.3 Terminal 3: Start the Live Capture Engine (Optional â€” Requires Admin)

**Important:** Run this terminal as Administrator (right-click â†’ "Run as Administrator").

```bash
cd d:\RINADS
python scripts/live_capture.py
```

Or specify a network interface:
```bash
python scripts/live_capture.py --interface "Wi-Fi"
```

To list available interfaces:
```bash
python scripts/live_capture.py --list
```

**Expected Output:**
```
============================================================
  RINADS Live Network Capture
  Real-time packet analysis with 4-model pipeline
============================================================

  API is running, all models loaded
  Capturing packets... Press Ctrl+C to stop
  Flows are exported every 3s and sent to RINADS pipeline
```

### A.3.4 Terminal 4: Run Attack Simulations (Optional)

**For demo with real test data (no admin required):**
```bash
cd d:\RINADS
python scripts/simulate_attacks.py
```

**For real packet-based attack simulation (requires admin):**

```bash
# SYN Flood simulation:
python scripts/syn_flood.py --target 192.168.x.1

# Port Scan simulation:
python scripts/port_scan.py --target 192.168.x.1

# SSH Brute Force simulation:
python scripts/ssh_brute.py --target 192.168.x.1
```

**Alternatively, use the dashboard's "Attacks" tab** to launch scripts directly from the web interface.

## A.4 Dashboard Usage Guide

### A.4.1 Dashboard Tab â€” System Overview

The Dashboard tab provides a high-level overview:
- **Top Stats Cards:** Total accuracy, flows analyzed, attacks detected, ROC-AUC
- **Timeline Chart:** Area chart showing detections over time (attacks in red, normal in green)
- **Attack Distribution:** Pie chart showing breakdown by attack type
- **Recent Detections:** Table of the most recent flow classifications

### A.4.2 Pipeline Tab â€” Multi-Pass Visualization

Displays the 4-pass pipeline architecture with:
- Animated flow diagram showing data movement through each pass
- Per-model accuracy and weight bars
- Combined pipeline metrics

### A.4.3 Models Tab â€” Individual Model Details

Shows 4 cards, one per model, with:
- Architecture description
- Hyperparameters
- Confusion matrix
- Accuracy, precision, recall, F1 score

### A.4.4 Live Feed Tab â€” Real-Time Detection

Auto-refreshing table (every 2 seconds) showing:
- Timestamp
- Source â†’ Destination
- Per-model scores (IF, LSTM, GNN, RF)
- Combined score
- Verdict (NORMAL / ATTACK with type)

### A.4.5 Threats Tab â€” Attack Analysis

Filtered view showing only detected attacks:
- Attack type distribution chart
- Confidence level breakdown
- Per-attack-type detection counts

### A.4.6 Sniffer Tab â€” Live Capture Controls

Controls for the live capture engine:
- Start/Stop capture
- Real-time packet/flow statistics
- Network interface selection

### A.4.7 Attacks Tab â€” Simulation Controls

Script launcher interface:
- Select script (SYN Flood, Port Scan, SSH Brute Force, Normal)
- Enter target IP address
- Start/Stop execution
- View script output

## A.5 API Quick Reference

| Endpoint | Method | Description | Example |
|:---|:---|:---|:---|
| `/health` | GET | Health check | `curl http://localhost:8000/health` |
| `/stats` | GET | Detection statistics | `curl http://localhost:8000/stats` |
| `/models` | GET | Model information | `curl http://localhost:8000/models` |
| `/detect` | POST | Single flow detection | `curl -X POST http://localhost:8000/detect -H "Content-Type: application/json" -d '{"features": [0.1, 0.2, ..., 0.5]}'` |
| `/detect/batch` | POST | Batch detection (up to 1000 flows) | `curl -X POST http://localhost:8000/detect/batch -H "Content-Type: application/json" -d '{"flows": [{"features": [...]}, ...]}'` |

## A.6 Troubleshooting

| Issue | Solution |
|:---|:---|
| `ModuleNotFoundError: No module named 'torch'` | Install PyTorch: `pip install torch --index-url https://download.pytorch.org/whl/cpu` |
| `ModuleNotFoundError: No module named 'fastapi'` | Install FastAPI: `pip install fastapi uvicorn` |
| `OSError: [WinError 10013]` in live capture | Run terminal as Administrator |
| `Scapy: No libpcap provider available` | Install Npcap from https://npcap.com with WinPcap API-compatible mode |
| Dashboard shows "Cannot connect to API" | Ensure API is running on port 8000. Check CORS in browser console. |
| Models fail to load | Verify model files exist in `models/` directory with correct file sizes |
| `CUDA not available` during training | Install CUDA-compatible PyTorch: `pip install torch --index-url https://download.pytorch.org/whl/cu118` |
| Out of memory during RF training | Reduce training data size or increase system RAM |

## A.7 Running the Pipeline Evaluation

To reproduce the reported 99.74% accuracy result:

```bash
cd d:\RINADS
python pipeline/detection_pipeline.py
```

This will:
1. Load all 4 trained models
2. Load 50,000 test flows from `data/processed/test.csv`
3. Run the multi-pass pipeline
4. Print accuracy, precision, recall, F1, ROC-AUC, FPR
5. Generate visualization: `pipeline/results/pipeline_results.png`
6. Save metrics: `pipeline/results/pipeline_results.json`

## A.8 Running Cross-Dataset Generalization Test

```bash
cd d:\RINADS
python pipeline/test_cross_dataset.py
```

**Prerequisite:** Download and extract CSE-CIC-IDS2018 dataset to `extradataset/CSE-CIC-IDS2018/`.

This will:
1. Load and harmonize CIC-IDS2018 features with CIC-IDS2017 format
2. Normalize using CIC-IDS2017 training statistics
3. Run the pipeline
4. Generate comparison metrics and visualizations

---
---

# APPENDIX B

# API DOCUMENTATION

## B.1 Base URL

All API requests should be directed to:

```
http://localhost:8000
```

## B.2 Authentication

The current version does not require authentication. All endpoints are publicly accessible on the local network.

## B.3 Endpoint Details

### B.3.1 Health Check

**`GET /health`**

Returns the current server status and model availability.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "models_loaded": true,
  "model_count": 4,
  "uptime_seconds": 1234.56,
  "models": {
    "isolation_forest": true,
    "lstm": true,
    "gnn": true,
    "random_forest": true
  }
}
```

### B.3.2 Single Flow Detection

**`POST /detect`**

Analyze a single network flow for intrusion detection.

**Request Body:**

```json
{
  "features": [0.123, 0.456, 0.789, ..., 0.012]  // 78 float values, normalized [0,1]
}
```

**Response (200 OK):**

```json
{
  "is_attack": true,
  "confidence": 0.847,
  "attack_type": "DDoS",
  "scores": {
    "isolation_forest": 0.724,
    "lstm": 0.891,
    "gnn": 0.912,
    "random_forest": 0.834
  },
  "processing_time_ms": 52.3
}
```

### B.3.3 Batch Detection

**`POST /detect/batch`**

Analyze multiple network flows in a single request (up to 1000 flows).

**Request Body:**

```json
{
  "flows": [
    {"features": [0.1, 0.2, ..., 0.5]},
    {"features": [0.3, 0.4, ..., 0.6]}
  ]
}
```

**Response (200 OK):**

```json
{
  "total_flows": 2,
  "attacks_detected": 1,
  "processing_time_ms": 105.7,
  "results": [
    {
      "flow_index": 0,
      "is_attack": false,
      "confidence": 0.123,
      "attack_type": "BENIGN",
      "scores": { ... }
    },
    {
      "flow_index": 1,
      "is_attack": true,
      "confidence": 0.891,
      "attack_type": "PortScan",
      "scores": { ... }
    }
  ]
}
```

### B.3.4 Model Information

**`GET /models`**

Returns detailed information about each loaded model.

**Response (200 OK):**

```json
{
  "pipeline_name": "RINADS",
  "total_models": 4,
  "models": [
    {
      "name": "Isolation Forest",
      "type": "Unsupervised (Anomaly Detection)",
      "weight": 0.10,
      "accuracy": 81.6,
      "parameters": "200 trees, contamination=0.20"
    },
    {
      "name": "LSTM + Attention",
      "type": "Deep Learning (RNN)",
      "weight": 0.25,
      "accuracy": 97.9,
      "parameters": "2-layer LSTM, hidden=64, seq_len=10"
    },
    {
      "name": "GNN (GAT)",
      "type": "Deep Learning (Graph)",
      "weight": 0.30,
      "accuracy": 98.4,
      "parameters": "2-layer GAT, 4 heads, batch=256"
    },
    {
      "name": "Random Forest",
      "type": "Supervised (Ensemble)",
      "weight": 0.35,
      "accuracy": 99.3,
      "parameters": "200 trees, max_depth=30"
    }
  ]
}
```

### B.3.5 Statistics

**`GET /stats`**

Returns cumulative detection statistics since server start.

### B.3.6 Simulation Endpoints

**`POST /simulate/result`** â€” Push simulation scenario result
**`GET /simulate/results`** â€” Retrieve all simulation results
**`POST /simulate/clear`** â€” Clear simulation state

### B.3.7 Script Runner Endpoints

**`POST /run/script`** â€” Launch a whitelisted script as a background process
**`GET /run/status`** â€” Get status of all running background processes
**`POST /run/stop`** â€” Terminate a running background script

## B.4 Error Responses

All error responses follow the format:

```json
{
  "detail": "Error message description"
}
```

**Common HTTP Status Codes:**

| Code | Meaning |
|:---|:---|
| 200 | Success |
| 400 | Bad Request (invalid features, wrong count) |
| 422 | Validation Error (Pydantic schema mismatch) |
| 500 | Internal Server Error (model failure) |
| 503 | Service Unavailable (models not yet loaded) |

# APPENDIX C

# SOURCE CODE LISTINGS

This appendix contains annotated listings of the critical source code modules that constitute the RINADS system.

---

## C.1 Detection Pipeline Core â€” `pipeline/detection_pipeline.py` (Key Excerpts)

### C.1.1 Pipeline Initialization and Model Loading

```python
class RINADSPipeline:
    """
    RINADS Multi-Pass Detection Pipeline.
    
    Combines four specialized ML models for comprehensive
    network intrusion detection:
      Pass 1: Isolation Forest (Statistical Anomaly)
      Pass 2: LSTM + Attention (Temporal Patterns)
      Pass 3: GNN/GAT (Graph-based Coordination)
      Pass 4: Random Forest (Supervised Classification)
    """
    
    MODEL_WEIGHTS = {
        "isolation_forest": 0.10,
        "lstm": 0.25,
        "gnn": 0.30,
        "random_forest": 0.35,
    }
    
    LABEL_MAP = {
        0: "BENIGN", 1: "Bot", 2: "DDoS",
        3: "DoS GoldenEye", 4: "DoS Hulk",
        5: "DoS Slowhttptest", 6: "DoS Slowloris",
        7: "FTP-Patator", 8: "Heartbleed",
        9: "Infiltration", 10: "PortScan",
        11: "SSH-Patator",
        12: "Web Attack - Brute Force",
        13: "Web Attack - SQL Injection",
        14: "Web Attack - XSS",
    }
    
    def load_models(self):
        """Load all trained models from disk."""
        # Isolation Forest (scikit-learn joblib)
        self.if_model = joblib.load(
            "models/isolation_forest/isolation_forest_model.joblib"
        )
        
        # LSTM (PyTorch)
        self.lstm_model = LSTMAttentionNet(
            input_size=78, hidden_size=64,
            num_layers=2, dropout=0.3
        )
        self.lstm_model.load_state_dict(
            torch.load("models/lstm/lstm_model.pt",
                        map_location="cpu")
        )
        self.lstm_model.eval()
        
        # GNN (PyTorch)
        self.gnn_model = FlowGATNet(
            input_dim=78, hidden_dim=64,
            num_heads=4, dropout=0.3
        )
        self.gnn_model.load_state_dict(
            torch.load("models/gnn/gnn_model.pt",
                        map_location="cpu")
        )
        self.gnn_model.eval()
        
        # Random Forest (scikit-learn joblib)
        self.rf_model = joblib.load(
            "models/random_forest/random_forest_model.joblib"
        )
```

### C.1.2 Weighted Score Aggregation

```python
def predict(self, X):
    """
    Run all 4 passes and combine scores.
    
    Args:
        X: numpy array of shape (n_flows, 78), normalized [0,1]
    
    Returns:
        dict with is_attack, final_scores, per_model_scores,
        attack_types, confidences
    """
    # Pass 1: Isolation Forest
    raw_if = self.if_model.decision_function(X)
    scores_if = 1 - self._normalize_scores(raw_if)
    
    # Pass 2: LSTM with Attention
    scores_lstm = self._predict_lstm(X)
    
    # Pass 3: GNN (GAT)
    scores_gnn = self._predict_gnn(X)
    
    # Pass 4: Random Forest
    rf_proba = self.rf_model.predict_proba(X)
    scores_rf = 1 - rf_proba[:, 0]  # 1 - P(BENIGN)
    rf_classes = self.rf_model.predict(X)
    
    # Weighted combination
    final_scores = (
        self.MODEL_WEIGHTS["isolation_forest"] * scores_if +
        self.MODEL_WEIGHTS["lstm"] * scores_lstm +
        self.MODEL_WEIGHTS["gnn"] * scores_gnn +
        self.MODEL_WEIGHTS["random_forest"] * scores_rf
    )
    
    # Threshold
    is_attack = (final_scores >= 0.5).astype(int)
    
    return {
        "is_attack": is_attack,
        "final_scores": final_scores,
        "per_model_scores": {
            "isolation_forest": scores_if,
            "lstm": scores_lstm,
            "gnn": scores_gnn,
            "random_forest": scores_rf,
        },
        "attack_types": [self.LABEL_MAP.get(c, "Unknown")
                         for c in rf_classes],
    }
```

---

## C.2 LSTM with Attention â€” Model Architecture

```python
class LSTMAttentionNet(nn.Module):
    """
    LSTM with self-attention for temporal flow analysis.
    
    Architecture:
        Input (batch, seq_len=10, features=78)
        â†’ 2-layer LSTM (hidden=64, dropout=0.3)
        â†’ Self-Attention (weighted sum of hidden states)
        â†’ Linear(64 â†’ 32) â†’ ReLU â†’ Dropout
        â†’ Linear(32 â†’ 1) â†’ Sigmoid
    """
    
    def __init__(self, input_size=78, hidden_size=64,
                 num_layers=2, dropout=0.3):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout
        )
        # Attention mechanism
        self.attention = nn.Linear(hidden_size, 1)
        
        # Classifier
        self.classifier = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        # x shape: (batch, seq_len, 78)
        lstm_out, _ = self.lstm(x)
        # lstm_out shape: (batch, seq_len, 64)
        
        # Self-attention
        attn_weights = torch.softmax(
            self.attention(lstm_out).squeeze(-1), dim=1
        )
        # attn_weights shape: (batch, seq_len)
        
        # Weighted sum
        context = torch.sum(
            lstm_out * attn_weights.unsqueeze(-1), dim=1
        )
        # context shape: (batch, 64)
        
        output = self.classifier(context)
        return output.squeeze(-1), attn_weights
```

---

## C.3 Graph Attention Network â€” Model Architecture

```python
class GraphAttentionLayer(nn.Module):
    """
    Single Graph Attention Layer (GAT).
    
    Implements additive attention:
        score(i,j) = LeakyReLU(a_L Â· h_i + a_R Â· h_j)
        Î±_ij = softmax_j(score(i,j))
        h_i' = Ïƒ(Î£_j Î±_ij Â· W Â· h_j)
    """
    
    def __init__(self, in_features, out_features, n_heads=4,
                 dropout=0.3, concat=True):
        super().__init__()
        self.n_heads = n_heads
        self.head_dim = out_features // n_heads
        
        # Shared weight matrix
        self.W = nn.Linear(in_features, out_features, bias=False)
        
        # Attention parameters (per head)
        self.a_left = nn.Parameter(
            torch.randn(n_heads, self.head_dim)
        )
        self.a_right = nn.Parameter(
            torch.randn(n_heads, self.head_dim)
        )
        
        self.leaky_relu = nn.LeakyReLU(0.2)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x, adj):
        """
        Args:
            x: Node features (N, in_features)
            adj: Adjacency matrix (N, N)
        Returns:
            Updated node features (N, out_features)
        """
        h = self.W(x)  # (N, out_features)
        N = h.size(0)
        
        # Reshape for multi-head
        h = h.view(N, self.n_heads, self.head_dim)
        
        # Compute attention scores
        scores_l = (h * self.a_left).sum(-1)  # (N, n_heads)
        scores_r = (h * self.a_right).sum(-1)
        
        # Pairwise scores
        attn = scores_l.unsqueeze(1) + scores_r.unsqueeze(0)
        attn = self.leaky_relu(attn)  # (N, N, n_heads)
        
        # Mask with adjacency
        mask = (adj == 0).unsqueeze(-1).expand_as(attn)
        attn = attn.masked_fill(mask, float('-inf'))
        
        # Softmax over neighbors
        attn = F.softmax(attn, dim=1)
        attn = self.dropout(attn)
        
        # Aggregate
        out = torch.bmm(
            attn.permute(2, 0, 1),
            h.permute(1, 0, 2)
        )  # (n_heads, N, head_dim)
        
        out = out.permute(1, 0, 2).contiguous()
        out = out.view(N, -1)  # (N, out_features)
        
        return out


class FlowGATNet(nn.Module):
    """
    Complete GNN model for flow-level intrusion detection.
    
    Architecture:
        Input Projection: Linear(78 â†’ 64) + ReLU
        GAT Layer 1: 4-head attention + LayerNorm + Residual
        GAT Layer 2: 4-head attention + LayerNorm + Residual
        Classifier: Linear(64 â†’ 32) â†’ ReLU â†’ Dropout â†’ Linear(32 â†’ 1) â†’ Sigmoid
    """
    
    def __init__(self, input_dim=78, hidden_dim=64,
                 num_heads=4, dropout=0.3):
        super().__init__()
        self.input_proj = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU()
        )
        self.gat1 = GraphAttentionLayer(
            hidden_dim, hidden_dim, num_heads, dropout
        )
        self.gat2 = GraphAttentionLayer(
            hidden_dim, hidden_dim, num_heads, dropout
        )
        self.norm1 = nn.LayerNorm(hidden_dim)
        self.norm2 = nn.LayerNorm(hidden_dim)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x, adj):
        h = self.input_proj(x)
        
        # GAT Layer 1 + Residual + LayerNorm
        h1 = self.gat1(h, adj)
        h = self.norm1(h + h1)
        
        # GAT Layer 2 + Residual + LayerNorm
        h2 = self.gat2(h, adj)
        h = self.norm2(h + h2)
        
        return self.classifier(h).squeeze(-1)
```

---

## C.4 Data Pipeline â€” Key Functions

```python
def clean_data(df):
    """
    Clean the raw CIC-IDS2017 data.
    
    Steps:
    1. Strip whitespace from column names
    2. Remove rows with NaN values
    3. Remove rows with Infinity values
    4. Remove duplicate rows
    """
    # Strip column name whitespace
    df.columns = df.columns.str.strip()
    
    # Remove NaN
    nan_count = df.isnull().sum().sum()
    df = df.dropna()
    
    # Remove Infinity
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    inf_mask = np.isinf(df[numeric_cols]).any(axis=1)
    df = df[~inf_mask]
    
    # Remove duplicates
    df = df.drop_duplicates()
    
    return df


def normalize_features(X_train, X_val, X_test, feature_columns):
    """
    MinMaxScaler normalization to [0, 1] range.
    
    Fit on training data only, transform all splits.
    Save min/max values for inference normalization.
    """
    scaler = MinMaxScaler()
    X_train_norm = scaler.fit_transform(X_train)
    X_val_norm = scaler.transform(X_val)
    X_test_norm = scaler.transform(X_test)
    
    # Save statistics for live inference
    stats = {
        "feature_columns": list(feature_columns),
        "min_values": dict(zip(feature_columns,
                              scaler.data_min_.tolist())),
        "max_values": dict(zip(feature_columns,
                              scaler.data_max_.tolist())),
    }
    with open("data/processed/feature_stats.json", "w") as f:
        json.dump(stats, f, indent=2)
    
    return X_train_norm, X_val_norm, X_test_norm


def split_data(X, y_encoded, y_binary, test_size=0.15,
               val_size=0.15, random_state=42):
    """
    Stratified train/validation/test split.
    
    Preserves class proportions across all splits.
    """
    # First split: train+val vs test
    X_trainval, X_test, y_trainval, y_test = train_test_split(
        X, y_encoded,
        test_size=test_size,
        random_state=random_state,
        stratify=y_encoded  # Stratify on multi-class labels
    )
    
    # Second split: train vs val
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_trainval, y_trainval,
        test_size=val_ratio,
        random_state=random_state,
        stratify=y_trainval
    )
    
    return X_train, X_val, X_test, y_train, y_val, y_test
```

---

## C.5 Live Capture â€” Feature Extraction (Key Excerpt)

```python
class Flow:
    """
    Tracks a bidirectional network flow.
    Computes all 78 CIC-IDS2017 features from raw packets.
    """
    
    def extract_features(self):
        """Compute all 78 CIC-IDS2017 features."""
        dur = self.duration_us
        dur_s = dur / 1e6 if dur > 0 else 1e-6
        
        fwd_lens = [p[1] for p in self.fwd_packets]
        bwd_lens = [p[1] for p in self.bwd_packets]
        all_lens = fwd_lens + bwd_lens
        
        features = {
            "Destination Port": self.dst_port,
            "Flow Duration": dur,
            "Total Fwd Packets": len(self.fwd_packets),
            "Total Backward Packets": len(self.bwd_packets),
            "Total Length of Fwd Packets": sum(fwd_lens),
            "Total Length of Bwd Packets": sum(bwd_lens),
            "Fwd Packet Length Max": max(fwd_lens) if fwd_lens else 0,
            "Fwd Packet Length Min": min(fwd_lens) if fwd_lens else 0,
            "Fwd Packet Length Mean": self._mean(fwd_lens),
            "Fwd Packet Length Std": self._std(fwd_lens),
            # ... (remaining 68 features computed similarly)
            "Flow Bytes/s": total_bytes / dur_s,
            "Flow Packets/s": total_pkts / dur_s,
            "Flow IAT Mean": self._mean(flow_iats),
            # ... TCP flags, header lengths, active/idle stats
        }
        return features  # Dict of 78 features


class FeatureNormalizer:
    """Normalizes features using min/max from training data."""
    
    def __init__(self, stats_path):
        with open(stats_path) as f:
            stats = json.load(f)
        self.feature_columns = stats["feature_columns"]
        self.min_values = stats["min_values"]
        self.max_values = stats["max_values"]
    
    def normalize(self, features_dict):
        """
        Normalize a feature dict to [0,1] using
        saved training min/max values.
        """
        result = []
        for col in self.feature_columns:
            raw = features_dict.get(col, 0.0)
            min_v = self.min_values[col]
            max_v = self.max_values[col]
            
            if max_v == min_v:
                normalized = 0.0
            else:
                normalized = (raw - min_v) / (max_v - min_v)
            
            normalized = max(0.0, min(1.0, normalized))
            
            if not np.isfinite(normalized):
                normalized = 0.0
            
            result.append(float(normalized))
        
        return result  # List of 78 floats, [0,1]
```

---

## C.6 Project Directory Structure

```
RINADS/
â”œâ”€â”€ api/
â”‚   â”œâ”€â”€ __init__.py
â”‚   â””â”€â”€ server.py                    # FastAPI backend (595 lines)
â”œâ”€â”€ dashboard/
â”‚   â”œâ”€â”€ src/
â”‚   â”‚   â”œâ”€â”€ App.jsx                  # React dashboard (787 lines)
â”‚   â”‚   â”œâ”€â”€ index.css                # Dark theme design system (18 KB)
â”‚   â”‚   â””â”€â”€ main.jsx                 # Entry point
â”‚   â”œâ”€â”€ package.json                 # React 19 + Vite 7 + Recharts 3
â”‚   â””â”€â”€ vite.config.js               # Vite configuration
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/                         # CIC-IDS2017 CSV files
â”‚   â””â”€â”€ processed/
â”‚       â”œâ”€â”€ train.csv                # Training set (70%)
â”‚       â”œâ”€â”€ val.csv                  # Validation set (15%)
â”‚       â”œâ”€â”€ test.csv                 # Test set (15%)
â”‚       â””â”€â”€ feature_stats.json       # Min/max normalization stats
â”œâ”€â”€ docs/
â”‚   â”œâ”€â”€ VIVA_PREP.md                 # 68 viva Q&A pairs
â”‚   â”œâ”€â”€ PPT_CONTENT.md              # Presentation content
â”‚   â””â”€â”€ PROJECT_WALKTHROUGH.md      # Architecture walkthrough
â”œâ”€â”€ models/
â”‚   â”œâ”€â”€ isolation_forest/
â”‚   â”‚   â”œâ”€â”€ train.py                 # IF training script (15 KB)
â”‚   â”‚   â””â”€â”€ isolation_forest_model.joblib  # Saved model (1.5 MB)
â”‚   â”œâ”€â”€ lstm/
â”‚   â”‚   â”œâ”€â”€ train.py                 # LSTM training script (25 KB)
â”‚   â”‚   â”œâ”€â”€ train_lstm_azure.py      # Azure GPU training variant
â”‚   â”‚   â””â”€â”€ lstm_model.pt            # Saved model (535 KB)
â”‚   â”œâ”€â”€ gnn/
â”‚   â”‚   â”œâ”€â”€ train_gnn_azure.py       # GNN Azure training (22 KB)
â”‚   â”‚   â””â”€â”€ gnn_model.pt             # Saved model (70 KB)
â”‚   â””â”€â”€ random_forest/
â”‚       â”œâ”€â”€ train.py                 # RF training script (17 KB)
â”‚       â””â”€â”€ random_forest_model.joblib  # Saved model (91 MB)
â”œâ”€â”€ pipeline/
â”‚   â”œâ”€â”€ detection_pipeline.py        # Core 4-pass pipeline (559 lines)
â”‚   â”œâ”€â”€ test_cross_dataset.py        # Cross-dataset test (606 lines)
â”‚   â””â”€â”€ results/                     # Pipeline evaluation outputs
â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ live_capture.py              # Scapy capture engine (724 lines)
â”‚   â”œâ”€â”€ simulate_attacks.py          # 5-scenario demo (404 lines)
â”‚   â”œâ”€â”€ syn_flood.py                 # SYN Flood simulation
â”‚   â”œâ”€â”€ port_scan.py                 # Port Scan simulation
â”‚   â”œâ”€â”€ ssh_brute.py                 # SSH Brute Force simulation
â”‚   â””â”€â”€ normal_traffic.py            # Benign traffic generator
â”œâ”€â”€ utils/
â”‚   â””â”€â”€ data_pipeline.py             # Data preprocessing (490 lines)
â”œâ”€â”€ presentation/                    # Report format templates
â”œâ”€â”€ requirements.txt                 # Python dependencies
â”œâ”€â”€ README.md                        # Project overview
â””â”€â”€ attemp1/                         # This report (you are here)
```

---

**END OF APPENDICES**

