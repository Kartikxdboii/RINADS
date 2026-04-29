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

Network intrusion detection remains a critical challenge in modern cybersecurity, with traditional signature-based systems failing to detect novel and sophisticated attack patterns while anomaly-based approaches suffer from unacceptably high false positive rates, often exceeding 30–40%. This project presents **RINADS (Recursive Intelligence Network Anomaly Detection System)**, a novel multi-pass machine learning pipeline that addresses these limitations by combining four specialized models — Isolation Forest, LSTM with Attention, Graph Attention Network (GAT), and Random Forest — to analyze network traffic from statistical, temporal, graph-structural, and behavioral perspectives, respectively.

The system is trained on the CIC-IDS2017 benchmark dataset comprising approximately 2.83 million labeled network flows across 15 classes (1 benign + 14 attack types) with 78 extracted features per flow. Each model in the pipeline contributes a normalized anomaly score weighted by its individual performance: Isolation Forest (10%), LSTM with Attention (25%), GNN/GAT (30%), and Random Forest (35%). The weighted scores are aggregated, and a threshold of 0.5 determines the final binary verdict (attack or normal), while the Random Forest additionally provides multi-class attack type classification.

Experimental evaluation on 50,000 test flows demonstrates that the combined pipeline achieves **99.74% accuracy**, **99.32% precision**, **99.14% recall**, an **F1 score of 0.9923**, a **ROC-AUC of 0.9999**, and a **false positive rate of only 0.14%** — significantly surpassing every individual model. Cross-dataset generalization testing on the unseen CSE-CIC-IDS2018 dataset reveals 77.5% accuracy with 96.09% precision, confirming robust transferability for familiar attack patterns while identifying the need for periodic retraining against novel attack vectors.

The project delivers a full-stack implementation comprising the ML pipeline, a FastAPI REST backend with 12 endpoints, a React 19 interactive dashboard with 7 views, a real-time live packet capture engine using Scapy, and attack simulation scripts for demonstration purposes. The LSTM and GNN models were trained on Microsoft Azure ML Studio using GPU compute instances (NC6 with Tesla K80).

**Keywords:** Intrusion Detection System, Machine Learning, Multi-Pass Detection, Isolation Forest, LSTM, Graph Attention Network, Random Forest, Ensemble Learning, CIC-IDS2017, Network Security, Anomaly Detection, Deep Learning

---
---

## GRAPHICAL ABSTRACT

```
┌─────────────────────────────────────────────────────────────────────┐
│                     RINADS — System Overview                        │
└─────────────────────────────────────────────────────────────────────┘

     Raw Network Traffic                    CIC-IDS2017 Dataset
     (Live Capture / PCAP)                  (2.83M flows, 78 features)
              │                                      │
              ▼                                      ▼
     ┌────────────────┐                   ┌─────────────────────┐
     │ Scapy Sniffer  │                   │  Data Pipeline      │
     │ 5-tuple Flow   │                   │  Clean → Encode →   │
     │ Aggregation    │                   │  Normalize → Split  │
     └───────┬────────┘                   │  (70/15/15)         │
             │                            └──────────┬──────────┘
             ▼                                       ▼
     ┌─────────────────────────────────────────────────────────┐
     │          MULTI-PASS RECURSIVE DETECTION ENGINE           │
     │                                                          │
     │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
     │  │ PASS 1   │  │ PASS 2   │  │ PASS 3   │  │ PASS 4  │ │
     │  │ Isolation│  │ LSTM +   │  │ GNN      │  │ Random  │ │
     │  │ Forest   │  │ Attention│  │ (GAT)    │  │ Forest  │ │
     │  │ (10%)    │  │ (25%)    │  │ (30%)    │  │ (35%)   │ │
     │  │ 81.6%    │  │ 97.9%    │  │ 98.4%    │  │ 99.3%   │ │
     │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬────┘ │
     │       └──────────────┴──────────────┴─────────────┘      │
     │                      Weighted Scoring                     │
     │               Score ≥ 0.5 → ATTACK DETECTED               │
     │            ★ 99.74% Accuracy | 0.14% FPR | 0.9999 AUC    │
     └──────────────────────────┬──────────────────────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              ▼                                   ▼
     ┌────────────────┐                  ┌────────────────┐
     │ FastAPI Backend │                  │ React Dashboard│
     │ 12 REST APIs   │  ◄───────────►  │ 7 Interactive  │
     │ Port 8000      │    HTTP/JSON     │ Views          │
     └────────────────┘                  │ Port 5173      │
                                         └────────────────┘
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
| θ | Threshold for binary classification (0.5) |
| σ | Sigmoid activation function |
| h_t | Hidden state at time step t (LSTM) |
| c_t | Cell state at time step t (LSTM) |
| α_ij | Attention coefficient from node i to node j (GAT) |
| A | Adjacency matrix (GNN) |
| TP | True Positive count |
| TN | True Negative count |
| FP | False Positive count |
| FN | False Negative count |

---
---

## TABLE OF CONTENTS

- List of Figures — i
- List of Tables — ii
- Abstract — iii
- Graphical Abstract — iv
- Abbreviations — v
- Symbols — vi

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
- 3.4 Design Flow — Alternative Designs
- 3.5 Design Selection
- 3.6 Implementation Plan / Methodology

**Chapter 4. Results Analysis and Validation**
- 4.1 Implementation of Solution
- 4.2 Data Pipeline Implementation
- 4.3 Model Training Results
  - 4.3.1 Isolation Forest (Pass 1)
  - 4.3.2 LSTM with Attention (Pass 2)
  - 4.3.3 GNN — Graph Attention Network (Pass 3)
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
- Appendix A — User Manual
- Appendix B — API Documentation
- Appendix C — Source Code Listings

---
---

## LIST OF FIGURES

| Figure No. | Title |
|:---|:---|
| Figure 1.1 | Growth in Global Cyberattack Volume (2018–2025) |
| Figure 1.2 | RINADS Project Gantt Chart |
| Figure 2.1 | Evolution of Intrusion Detection Systems |
| Figure 2.2 | Comparison of IDS Approaches: Signature-based vs Anomaly-based |
| Figure 3.1 | RINADS High-Level System Architecture |
| Figure 3.2 | Multi-Pass Detection Pipeline Architecture |
| Figure 3.3 | Data Pipeline Flow: Load → Clean → Encode → Normalize → Split |
| Figure 3.4 | Alternative Design 1 — Single-Model IDS Architecture |
| Figure 3.5 | Alternative Design 2 — Multi-Pass Ensemble Architecture (Selected) |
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
| Figure 4.10 | Pipeline Results — 4-Panel Visualization |
| Figure 4.11 | ROC Curves — All Models vs Combined Pipeline |
| Figure 4.12 | Pipeline Confusion Matrix (50,000 Test Flows) |
| Figure 4.13 | Model Accuracy Comparison Bar Chart |
| Figure 4.14 | Model Weight Distribution Pie Chart |
| Figure 4.15 | Cross-Dataset Results — CIC-IDS2017 vs CSE-CIC-IDS2018 |
| Figure 4.16 | FastAPI Swagger UI Documentation Screenshot |
| Figure 4.17 | React Dashboard — Overview Page |
| Figure 4.18 | React Dashboard — Pipeline Visualization |
| Figure 4.19 | React Dashboard — Live Detection Feed |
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
