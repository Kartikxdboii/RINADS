# RINADS — Recursive Intelligence Network Anomaly Detection System

## A Multi-Pass Machine Learning Approach for Real-Time Intrusion Detection

---

**A Project Report**

Submitted in partial fulfillment of the requirements for the degree of

**Master of Science in Cybersecurity**

by

**Kartik Rajput**

Under the guidance of

**[Supervisor Name]**

---

**Department of Computer Science and Engineering**

**Chandigarh University**

**Punjab, India**

**February 2026**

---

## GitHub Repository
https://github.com/Kartikxdboii/RINADS

---

# CERTIFICATE

This is to certify that the project report entitled **"RINADS — Recursive Intelligence Network Anomaly Detection System"** submitted by **Kartik Rajput** to Chandigarh University in partial fulfillment of the requirements for the award of the degree of Master of Science in Cybersecurity is a bonafide record of work carried out by him under my supervision and guidance.

The project embodies original work and has not been submitted elsewhere for any degree or diploma.

---

**Supervisor Signature**  
[Supervisor Name]  
Department of Computer Science and Engineering  
Chandigarh University

Date: _______________

---

# DECLARATION

I hereby declare that the project work entitled **"RINADS — Recursive Intelligence Network Anomaly Detection System"** submitted to Chandigarh University is a record of an original work done by me under the guidance of **[Supervisor Name]**, Department of Computer Science and Engineering, Chandigarh University, and this project work has not been submitted elsewhere for any degree or diploma.

---

**Student Signature**  
Kartik Rajput  
MSc Cybersecurity  
Chandigarh University

Date: _______________

---

# ACKNOWLEDGEMENTS

I would like to express my sincere gratitude to all those who have contributed to the successful completion of this project.

First and foremost, I am deeply grateful to my supervisor, **[Supervisor Name]**, for their invaluable guidance, continuous support, and insightful feedback throughout this research. Their expertise in machine learning and cybersecurity has been instrumental in shaping this work.

I extend my thanks to the faculty members of the Department of Computer Science and Engineering at Chandigarh University for providing me with the necessary resources and academic environment to pursue this research.

I am thankful to the Canadian Institute for Cybersecurity (CIC) at the University of New Brunswick for making the CIC-IDS2017 and CSE-CIC-IDS2018 datasets publicly available, which formed the foundation of this research.

I acknowledge Microsoft Azure for providing cloud computing resources through the Azure for Students program, which enabled the training of deep learning models on GPU infrastructure.

Special thanks to my peers and colleagues who provided valuable discussions and feedback during the development phase.

Finally, I am grateful to my family for their unwavering support and encouragement throughout my academic journey.

---

**Kartik Rajput**

---

# ABSTRACT

Network intrusion detection systems (IDS) are critical components of modern cybersecurity infrastructure. Traditional IDS approaches rely on either signature-based detection (which cannot detect novel attacks) or single-model anomaly detection (which suffers from high false positive rates of 30-40%). This project presents **RINADS (Recursive Intelligence Network Anomaly Detection System)**, a novel multi-pass machine learning pipeline that combines four specialized models to achieve superior detection accuracy while minimizing false alarms.

The system employs a four-stage detection architecture: (1) **Isolation Forest** for fast statistical anomaly screening, (2) **LSTM with Attention** for temporal pattern analysis, (3) **Graph Neural Network (GAT)** for coordinated attack detection, and (4) **Random Forest** for behavioral validation and attack classification. Each model analyzes network flows from a unique perspective, and their predictions are combined using confidence-weighted aggregation.

Trained and evaluated on the CIC-IDS2017 dataset (2.83 million network flows, 15 attack classes), RINADS achieves **99.74% accuracy**, **99.14% recall**, and a **0.9999 ROC-AUC score**, with a false positive rate of only **0.14%** — a 99.5% reduction compared to industry standards. Cross-dataset validation on CSE-CIC-IDS2018 demonstrates the model's generalization capability with 77.5% accuracy and 96.1% precision.

The system is deployed as a production-ready application with a FastAPI backend (12 REST endpoints), React dashboard (7 interactive views), and real-time packet capture engine using Scapy. Live network demonstrations successfully detect DDoS, port scans, and SSH brute force attacks in real-time.

This research demonstrates that ensemble learning with complementary model architectures significantly outperforms single-model approaches for network intrusion detection, providing a practical solution for Security Operations Centers seeking to reduce alert fatigue while maintaining high detection rates.

**Keywords:** Intrusion Detection System, Machine Learning, Ensemble Learning, Deep Learning, LSTM, Graph Neural Networks, Anomaly Detection, Network Security, CIC-IDS2017

---

# TABLE OF CONTENTS

## CHAPTER 1: INTRODUCTION
1.1 Background and Motivation  
1.2 Problem Statement  
1.3 Objectives  
1.4 Scope and Limitations  
1.5 Organization of the Report  

## CHAPTER 2: LITERATURE REVIEW
2.1 Network Intrusion Detection Systems  
2.2 Machine Learning in Cybersecurity  
2.3 Ensemble Learning Approaches  
2.4 Deep Learning for IDS  
2.5 Graph Neural Networks in Security  
2.6 Existing IDS Solutions  
2.7 Research Gap  

## CHAPTER 3: SYSTEM DESIGN AND ARCHITECTURE
3.1 System Overview  
3.2 Architecture Design  
3.3 Technology Stack  
3.4 Data Flow  
3.5 Component Interaction  

## CHAPTER 4: DATASET AND PREPROCESSING
4.1 CIC-IDS2017 Dataset  
4.2 Attack Types and Distribution  
4.3 Feature Engineering  
4.4 Data Cleaning  
4.5 Normalization  
4.6 Train-Validation-Test Split  

## CHAPTER 5: MODEL DEVELOPMENT
5.1 Pass 1: Isolation Forest  
5.2 Pass 2: LSTM with Attention  
5.3 Pass 3: Graph Neural Network (GAT)  
5.4 Pass 4: Random Forest  
5.5 Multi-Pass Pipeline Integration  
5.6 Weighted Aggregation Strategy  

## CHAPTER 6: IMPLEMENTATION
6.1 Development Environment  
6.2 Backend API (FastAPI)  
6.3 Frontend Dashboard (React)  
6.4 Live Packet Capture Engine  
6.5 Attack Simulation Scripts  
6.6 Cloud Training (Azure ML)  

## CHAPTER 7: RESULTS AND EVALUATION
7.1 Individual Model Performance  
7.2 Pipeline Performance  
7.3 Confusion Matrix Analysis  
7.4 ROC-AUC Analysis  
7.5 Feature Importance  
7.6 Cross-Dataset Validation  
7.7 Live Capture Results  

## CHAPTER 8: DISCUSSION
8.1 Performance Analysis  
8.2 Comparison with Existing Solutions  
8.3 Strengths and Advantages  
8.4 Limitations  
8.5 Real-World Applicability  

## CHAPTER 9: CONCLUSION AND FUTURE WORK
9.1 Summary of Contributions  
9.2 Key Findings  
9.3 Future Enhancements  
9.4 Conclusion  

## REFERENCES

## APPENDICES
Appendix A: Code Snippets  
Appendix B: API Documentation  
Appendix C: Dataset Statistics  
Appendix D: Confusion Matrices  
Appendix E: User Manual  

---

**Total Pages: 65-70**

