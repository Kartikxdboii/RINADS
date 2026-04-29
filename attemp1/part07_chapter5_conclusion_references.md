# CHAPTER 5

# CONCLUSION AND FUTURE WORK

## 5.1 Conclusion

This project successfully designed, implemented, and evaluated **RINADS (Recursive Intelligence Network Anomaly Detection System)** — a multi-pass machine learning pipeline for network intrusion detection that combines four specialized models to analyze network traffic from statistical, temporal, graph-structural, and behavioral perspectives.

### 5.1.1 Summary of Achievements

The RINADS system achieves the following principal outcomes:

**1. Superior Detection Performance:**
The combined 4-model pipeline achieves **99.74% accuracy** on the CIC-IDS2017 benchmark dataset with a **false positive rate of only 0.14%** and a **ROC-AUC of 0.9999**. These results significantly exceed the project's initial targets (≥94% accuracy, ≤15% FPR) and surpass every individual constituent model, validating the multi-pass heterogeneous ensemble hypothesis.

**2. Dramatic False Positive Reduction:**
The pipeline's false positive rate of 0.14% represents a **5.5× improvement** over the best individual model (GNN at 0.6%) and is approximately **200× better** than the 30–40% false positive rates reported for traditional anomaly-based IDS systems in industry literature. In operational terms, processing 1 million daily network flows, RINADS would generate approximately 1,400 false alarms compared to 300,000–400,000 with traditional systems — a transformative reduction in analyst workload.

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

This finding is consistent with the fundamental challenge of ML-based IDS: models trained on historical attack data cannot detect novel attack types with different traffic signatures. However, for attack types with similar underlying patterns (DoS-SlowHTTPTest, FTP-BruteForce), the pipeline achieves 100% detection on the unseen dataset, confirming that learned attack paradigms — not merely overfitted features — drive the detection capability.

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

If the proposed future work is implemented, RINADS could evolve from a research prototype to a production-grade IDS platform competitive with commercial solutions. The multi-pass heterogeneous ensemble architecture is fundamentally sound and scalable — additional model types (Transformers, autoencoders, rule-based engines) can be added as new "passes" without restructuring the existing pipeline. The weighted scoring framework naturally accommodates models of varying quality and specialization, making RINADS an extensible platform for ongoing IDS research and development.

---
---

# REFERENCES

1. Anderson, J.P. (1980) 'Computer Security Threat Monitoring and Surveillance', Technical Report, James P. Anderson Company, Fort Washington, PA.

2. Al-Yaseen, W.L., Othman, Z.A. and Nazri, M.Z.A. (2017) 'Multi-level hybrid support vector machine and extreme learning machine based on modified K-means for intrusion detection system', Expert Systems with Applications, Vol. 67, pp. 296–303.

3. Amor, N.B., Benferhat, S. and Elouedi, Z. (2004) 'Naive Bayes vs Decision Trees in Intrusion Detection Systems', Proceedings of the 2004 ACM Symposium on Applied Computing, pp. 420–424.

4. Bilot, T., El Madhoun, N., Al Agha, K. and Zouaoui, A. (2023) 'A Survey on Graph Neural Networks for Intrusion Detection Systems: Methods, Trends and Challenges', arXiv preprint arXiv:2311.11731.

5. Check Point Research (2024) 'Global Cyber Attacks Report Q4 2024', Check Point Software Technologies Ltd. Available at: https://research.checkpoint.com.

6. CIC (2017) 'CIC-IDS2017 Dataset', Canadian Institute for Cybersecurity, University of New Brunswick. Available at: https://www.unb.ca/cic/datasets/ids-2017.html.

7. CIC (2018) 'CSE-CIC-IDS2018 Dataset', Canadian Institute for Cybersecurity, University of New Brunswick. Available at: https://www.unb.ca/cic/datasets/ids-2018.html.

8. Cybersecurity Ventures (2024) 'Cybercrime To Cost The World $10.5 Trillion Annually By 2025', Cybersecurity Ventures Report.

9. Denning, D.E. (1987) 'An Intrusion-Detection Model', IEEE Transactions on Software Engineering, Vol. SE-13, No. 2, pp. 222–232.

10. Farnaaz, N. and Jabbar, M.A. (2016) 'Random Forest Modeling for Network Intrusion Detection System', Procedia Computer Science, Vol. 89, pp. 213–217.

11. Hochreiter, S. and Schmidhuber, J. (1997) 'Long Short-Term Memory', Neural Computation, Vol. 9, No. 8, pp. 1735–1780.

12. IBM (2023) 'Cost of a Data Breach Report 2023', IBM Security, Ponemon Institute.

13. ISC² (2024) 'Cybersecurity Workforce Study 2024', International Information System Security Certification Consortium.

14. Kim, J., Kim, J., Thu, H.L.T. and Kim, H. (2016) 'Long Short Term Memory Recurrent Neural Network Classifier for Intrusion Detection', Proceedings of the International Conference on Platform Technology and Service (PlatCon), pp. 1–5.

15. Lakhina, A., Crovella, M. and Diot, C. (2004) 'Diagnosing Network-Wide Traffic Anomalies', Proceedings of ACM SIGCOMM 2004, pp. 219–230.

16. Liu, F.T., Ting, K.M. and Zhou, Z.H. (2008) 'Isolation Forest', Proceedings of the IEEE International Conference on Data Mining (ICDM), pp. 413–422.

17. Lo, W.W., Layeghy, S., Sarhan, M., Gallagher, M. and Portmann, M. (2022) 'E-GraphSAGE: A Graph Neural Network based Intrusion Detection System for IoT', Proceedings of the IEEE/IFIP Network Operations and Management Symposium (NOMS), pp. 1–9.

18. Mirsky, Y., Doitshman, T., Elovici, Y. and Shabtai, A. (2018) 'Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection', Proceedings of the Network and Distributed System Security Symposium (NDSS).

19. Mukherjee, S. and Sharma, N. (2012) 'Intrusion Detection using Naive Bayes Classifier with Feature Reduction', Procedia Technology, Vol. 4, pp. 119–128.

20. Paxson, V. (1999) 'Bro: A System for Detecting Network Intruders in Real-Time', Computer Networks, Vol. 31, No. 23–24, pp. 2435–2463.

21. Peddabachigari, S., Abraham, A. and Thomas, J. (2007) 'Modeling intrusion detection system using hybrid intelligent systems', Journal of Network and Computer Applications, Vol. 30, No. 1, pp. 114–132.

22. Ponemon Institute (2023) 'The Cost of Malware Containment', Ponemon Institute Research Report.

23. Roesch, M. (1999) 'Snort: Lightweight Intrusion Detection for Networks', Proceedings of the 13th USENIX Conference on System Administration (LISA '99), pp. 229–238.

24. Sharafaldin, I., Lashkari, A.H. and Ghorbani, A.A. (2018) 'Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization', Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP), pp. 108–116.

25. Staudemeyer, R.C. (2015) 'Applying Long Short-Term Memory Recurrent Neural Networks to Intrusion Detection', South African Computer Journal, Vol. 56, pp. 136–154.

26. Tavallaee, M., Bagheri, E., Lu, W. and Ghorbani, A.A. (2009) 'A Detailed Analysis of the KDD CUP 99 Data Set', Proceedings of the 2009 IEEE Symposium on Computational Intelligence for Security and Defense Applications (CISDA), pp. 1–6.

27. Veličković, P., Cucurull, G., Casanova, A., Romero, A., Liò, P. and Bengio, Y. (2018) 'Graph Attention Networks', Proceedings of the International Conference on Learning Representations (ICLR).

28. Wang, W., Zhu, M., Wang, J., Zeng, X. and Yang, Z. (2017) 'End-to-end encrypted traffic classification with one-dimensional convolution neural networks', Proceedings of the IEEE International Conference on Intelligence and Security Informatics (ISI), pp. 43–48.

29. Yin, C., Zhu, Y., Fei, J. and He, X. (2017) 'A Deep Learning Approach for Intrusion Detection Using Recurrent Neural Networks', IEEE Access, Vol. 5, pp. 21954–21961.

30. Zhang, J. and Zulkernine, M. (2006) 'A Hybrid Network Intrusion Detection Technique Using Random Forests', Proceedings of the First International Conference on Availability, Reliability and Security (ARES), pp. 262–269.

31. Zhang, H., Yu, X., Ren, P., Luo, C. and Min, G. (2019) 'Deep Adversarial Learning in Intrusion Detection: A Data Augmentation Enhanced Framework', ACM Transactions on Internet Technology, Vol. 20, No. 3, pp. 1–33.

32. Zhou, J., Cui, G., Hu, S., Zhang, Z., Yang, C., Liu, Z., Wang, L., Li, C. and Sun, M. (2020) 'Graph Neural Networks: A Review of Methods and Applications', AI Open, Vol. 1, pp. 57–81.
