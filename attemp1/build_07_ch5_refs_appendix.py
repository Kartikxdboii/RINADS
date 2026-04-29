"""Build: Chapter 5 + References + Appendices"""
from docx_utils import *

def build(doc):
    # ── CHAPTER 5 ──
    add_page_break(doc)
    add_para(doc, "CHAPTER 5", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "CONCLUSION AND FUTURE WORK", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    add_heading_styled(doc, "5.1 Conclusion", level=2)
    add_para(doc, "This project successfully designed, implemented, and evaluated RINADS (Recursive Intelligence Network Anomaly Detection System) — a multi-pass machine learning pipeline for network intrusion detection that combines four specialized models to analyze network traffic from statistical, temporal, graph-structural, and behavioral perspectives.")

    add_heading_styled(doc, "5.1.1 Summary of Achievements", level=3)
    add_bold_para(doc, "1. Superior Detection Performance: ", "The combined 4-model pipeline achieves 99.74% accuracy on the CIC-IDS2017 benchmark dataset with a false positive rate of only 0.14% and a ROC-AUC of 0.9999. These results significantly exceed the project's initial targets (≥94% accuracy, ≤15% FPR) and surpass every individual constituent model.")
    add_bold_para(doc, "2. Dramatic False Positive Reduction: ", "The pipeline's FPR of 0.14% represents a 5.5× improvement over the best individual model (GNN at 0.6%) and is approximately 200× better than the 30-40% FPR reported for traditional anomaly-based IDS systems. Processing 1 million daily flows, RINADS generates ~1,400 false alarms vs 300,000-400,000 with traditional systems.")
    add_bold_para(doc, "3. Complementary Multi-Perspective Analysis: ", "Each model contributes a unique analytical perspective: IF for statistical screening, LSTM for temporal patterns, GNN for coordinated attacks, RF for supervised multi-class classification.")
    add_bold_para(doc, "4. Full-Stack Implementation: ", "Unlike research prototypes, RINADS delivers a complete deployable system: FastAPI REST backend (12 endpoints), React 19 dashboard (7 views), Scapy live capture engine, and attack simulation scripts.")
    add_bold_para(doc, "5. Cloud-Enabled Training: ", "Deep learning models trained on Azure ML Studio using GPU compute instances (NC6 with Tesla K80), reducing training from projected days to under one hour each.")

    add_heading_styled(doc, "5.1.2 Deviation from Expected Results", level=3)
    add_para(doc, "The cross-dataset generalization test on CSE-CIC-IDS2018 revealed a significant accuracy drop from 99.74% to 77.5%, primarily driven by a recall reduction to 14.31% on novel attack types. However, precision remains high (96.09%) and FPR remains low (0.21%), indicating that the model's specificity and concept of 'normal' traffic generalize well, while sensitivity to novel attack variants is limited by training data scope.")
    add_para(doc, "For attack types with similar underlying patterns (DoS-SlowHTTPTest, FTP-BruteForce), the pipeline achieves 100% detection on unseen data, confirming that learned attack paradigms — not merely overfitted features — drive detection capability.")

    add_heading_styled(doc, "5.1.3 Key Challenges Addressed", level=3)
    add_table(doc, ["Challenge","Solution","Outcome"],
        [["Class imbalance (80% benign)","Stratified split + balanced RF","Class proportions preserved"],
         ["GPU training for DL models","Azure ML Studio NC6 (K80)","LSTM: 47 min, GNN: 35 min"],
         ["Live 78-feature extraction","724-line Scapy flow aggregator","Bidirectional tracking + IAT/flags"],
         ["GNN graph from flat data","Dest-port adjacency matrix","Lowest individual FPR (0.6%)"],
         ["Cross-dataset gap","Feature harmonization + docs","100% on familiar attack patterns"]],
        caption="Table 5.1: Key Challenges and Solutions")

    add_heading_styled(doc, "5.2 Future Work", level=2)
    add_heading_styled(doc, "5.2.1 Required Modifications", level=3)
    add_para(doc, "1. Periodic Retraining Pipeline: Automated retraining with new attack signatures to address the cross-dataset gap.")
    add_para(doc, "2. Transfer Learning: Fine-tune existing LSTM and GNN on small samples of new attack data, preserving learned representations.")
    add_para(doc, "3. Feature Alignment Validation: Systematic comparison of Scapy-based features against CICFlowMeter outputs.")
    add_para(doc, "4. Automated Weight Optimization: Replace manual weights with grid search or Bayesian optimization.")

    add_heading_styled(doc, "5.2.2 Suggestions for Extension", level=3)
    add_para(doc, "5. Transformer Architecture: Replace LSTM with attention-only Transformer for longer-range dependencies and parallel processing.")
    add_para(doc, "6. Online Learning: Incremental model updates as new traffic arrives for near-real-time adaptation.")
    add_para(doc, "7. Federated Learning: Multi-organization collaborative training without sharing raw traffic data.")
    add_para(doc, "8. Production Optimization: ONNX Runtime/TensorRT for GPU inference; C/Rust packet capture; DPDK/eBPF for high-speed capture; target 10,000+ flows/sec.")
    add_para(doc, "9. Encrypted Traffic Analysis: JA3 fingerprinting and certificate analysis for HTTPS traffic.")
    add_para(doc, "10. Containerized Deployment: Docker + Docker Compose + Kubernetes for scalable cloud deployment.")

    # ── REFERENCES ──
    add_page_break(doc)
    add_para(doc, "REFERENCES", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    refs = [
        "1. Anderson, J.P. (1980) 'Computer Security Threat Monitoring and Surveillance', Technical Report, James P. Anderson Company.",
        "2. Al-Yaseen, W.L., Othman, Z.A. and Nazri, M.Z.A. (2017) 'Multi-level hybrid SVM and ELM based on modified K-means for IDS', Expert Systems with Applications, Vol. 67, pp. 296-303.",
        "3. Amor, N.B., Benferhat, S. and Elouedi, Z. (2004) 'Naive Bayes vs Decision Trees in IDS', Proceedings of ACM SAC, pp. 420-424.",
        "4. Bilot, T. et al. (2023) 'A Survey on GNNs for IDS: Methods, Trends and Challenges', arXiv:2311.11731.",
        "5. Check Point Research (2024) 'Global Cyber Attacks Report Q4 2024'.",
        "6. CIC (2017) 'CIC-IDS2017 Dataset', University of New Brunswick. https://www.unb.ca/cic/datasets/ids-2017.html",
        "7. CIC (2018) 'CSE-CIC-IDS2018 Dataset', University of New Brunswick.",
        "8. Cybersecurity Ventures (2024) 'Cybercrime To Cost $10.5 Trillion Annually By 2025'.",
        "9. Denning, D.E. (1987) 'An Intrusion-Detection Model', IEEE Trans. Software Engineering, Vol. SE-13, No. 2, pp. 222-232.",
        "10. Farnaaz, N. and Jabbar, M.A. (2016) 'Random Forest Modeling for Network IDS', Procedia Computer Science, Vol. 89, pp. 213-217.",
        "11. Hochreiter, S. and Schmidhuber, J. (1997) 'Long Short-Term Memory', Neural Computation, Vol. 9, No. 8, pp. 1735-1780.",
        "12. IBM (2023) 'Cost of a Data Breach Report 2023', IBM Security, Ponemon Institute.",
        "13. ISC² (2024) 'Cybersecurity Workforce Study 2024'.",
        "14. Kim, J. et al. (2016) 'LSTM RNN Classifier for Intrusion Detection', PlatCon, pp. 1-5.",
        "15. Lakhina, A., Crovella, M. and Diot, C. (2004) 'Diagnosing Network-Wide Traffic Anomalies', ACM SIGCOMM, pp. 219-230.",
        "16. Liu, F.T., Ting, K.M. and Zhou, Z.H. (2008) 'Isolation Forest', IEEE ICDM, pp. 413-422.",
        "17. Lo, W.W. et al. (2022) 'E-GraphSAGE: A GNN based IDS for IoT', IEEE/IFIP NOMS, pp. 1-9.",
        "18. Mirsky, Y. et al. (2018) 'Kitsune: An Ensemble of Autoencoders for Online Network IDS', NDSS.",
        "19. Peddabachigari, S. et al. (2007) 'Modeling IDS using hybrid intelligent systems', J. Network and Computer Applications, Vol. 30, No. 1.",
        "20. Roesch, M. (1999) 'Snort: Lightweight Intrusion Detection for Networks', USENIX LISA '99, pp. 229-238.",
        "21. Sharafaldin, I. et al. (2018) 'Toward Generating a New IDS Dataset', ICISSP, pp. 108-116.",
        "22. Staudemeyer, R.C. (2015) 'Applying LSTM RNNs to Intrusion Detection', South African Computer Journal, Vol. 56.",
        "23. Tavallaee, M. et al. (2009) 'A Detailed Analysis of the KDD CUP 99 Data Set', IEEE CISDA, pp. 1-6.",
        "24. Veličković, P. et al. (2018) 'Graph Attention Networks', ICLR.",
        "25. Wang, W. et al. (2017) 'End-to-end encrypted traffic classification with 1D-CNN', IEEE ISI, pp. 43-48.",
        "26. Yin, C. et al. (2017) 'A Deep Learning Approach for IDS Using RNNs', IEEE Access, Vol. 5, pp. 21954-21961.",
        "27. Zhang, J. and Zulkernine, M. (2006) 'A Hybrid Network IDS Using Random Forests', ARES, pp. 262-269.",
        "28. Zhou, J. et al. (2020) 'Graph Neural Networks: A Review', AI Open, Vol. 1, pp. 57-81.",
    ]
    for ref in refs:
        add_para(doc, ref, size=11, space_after=4)

    # ── APPENDIX A — USER MANUAL ──
    add_page_break(doc)
    add_para(doc, "APPENDIX A", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "USER MANUAL", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    add_heading_styled(doc, "A.1 Prerequisites", level=2)
    add_table(doc, ["Component","Requirement"],
        [["OS","Windows 10/11 or Linux"],["Python","3.10+"],["Node.js","18+"],
         ["RAM","4 GB min (8 GB recommended)"],["Disk","5 GB"],["Admin","Required for packet capture"]],
        caption="Table A.1: System Requirements")

    add_heading_styled(doc, "A.2 Installation", level=2)
    add_para(doc, "Step 1: Clone the repository", bold=True)
    add_para(doc, "git clone https://github.com/Kartikxdboii/RINADS.git && cd RINADS", size=11)
    add_para(doc, "Step 2: Create virtual environment", bold=True)
    add_para(doc, "python -m venv venv && venv\\Scripts\\activate", size=11)
    add_para(doc, "Step 3: Install Python dependencies", bold=True)
    add_para(doc, "pip install numpy pandas scipy scikit-learn joblib matplotlib seaborn tqdm PyYAML python-dotenv torch fastapi uvicorn pydantic scapy requests", size=10)
    add_para(doc, "Step 4: Install dashboard dependencies", bold=True)
    add_para(doc, "cd dashboard && npm install && cd ..", size=11)

    add_heading_styled(doc, "A.3 Running the System", level=2)
    add_para(doc, "Terminal 1 — Start API Backend:", bold=True)
    add_para(doc, "python -m uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload", size=11)
    add_para(doc, "Terminal 2 — Start React Dashboard:", bold=True)
    add_para(doc, "cd dashboard && npm run dev", size=11)
    add_para(doc, "Terminal 3 — Start Live Capture (Admin):", bold=True)
    add_para(doc, "python scripts/live_capture.py --interface \"Wi-Fi\"", size=11)
    add_para(doc, "Terminal 4 — Run Attack Simulation:", bold=True)
    add_para(doc, "python scripts/simulate_attacks.py", size=11)

    add_heading_styled(doc, "A.4 Troubleshooting", level=2)
    add_table(doc, ["Issue","Solution"],
        [["No module 'torch'","pip install torch --index-url https://download.pytorch.org/whl/cpu"],
         ["No module 'fastapi'","pip install fastapi uvicorn"],
         ["WinError 10013","Run terminal as Administrator"],
         ["No libpcap","Install Npcap from https://npcap.com"],
         ["Dashboard can't connect","Ensure API running on port 8000"],
         ["Models fail to load","Verify model files exist in models/ directory"]],
        caption="Table A.2: Common Issues and Solutions")

    # ── APPENDIX B — API DOCS ──
    add_page_break(doc)
    add_para(doc, "APPENDIX B", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "API DOCUMENTATION", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, "Base URL: http://localhost:8000", bold=True)
    add_para(doc, "All endpoints accept and return JSON. No authentication required in current version.")

    add_heading_styled(doc, "B.1 Health Check — GET /health", level=2)
    add_para(doc, 'Response: {"status": "healthy", "models_loaded": true, "model_count": 4, "uptime_seconds": 1234.56}', size=10)

    add_heading_styled(doc, "B.2 Single Flow Detection — POST /detect", level=2)
    add_para(doc, 'Request: {"features": [0.123, 0.456, ..., 0.012]}  (78 float values, normalized [0,1])', size=10)
    add_para(doc, 'Response: {"is_attack": true, "confidence": 0.847, "attack_type": "DDoS", "scores": {"isolation_forest": 0.724, "lstm": 0.891, "gnn": 0.912, "random_forest": 0.834}, "processing_time_ms": 52.3}', size=10)

    add_heading_styled(doc, "B.3 Batch Detection — POST /detect/batch", level=2)
    add_para(doc, 'Request: {"flows": [{"features": [...]}, {"features": [...]}]}  (up to 1000 flows)', size=10)
    add_para(doc, 'Response: {"total_flows": 2, "attacks_detected": 1, "processing_time_ms": 105.7, "results": [...]}', size=10)

    add_heading_styled(doc, "B.4 Error Codes", level=2)
    add_table(doc, ["Code","Meaning"],
        [["200","Success"],["400","Bad Request (invalid features)"],
         ["422","Validation Error (schema mismatch)"],
         ["500","Internal Server Error"],["503","Service Unavailable (loading)"]])

    # ── APPENDIX C ──
    add_page_break(doc)
    add_para(doc, "APPENDIX C", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "PROJECT DIRECTORY STRUCTURE", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    structure = [
        ("RINADS/","Root directory"),
        ("  api/server.py","FastAPI backend (595 lines)"),
        ("  dashboard/src/App.jsx","React dashboard (787 lines)"),
        ("  dashboard/src/index.css","Dark theme design system (18 KB)"),
        ("  data/raw/","CIC-IDS2017 CSV files"),
        ("  data/processed/","train.csv, val.csv, test.csv, feature_stats.json"),
        ("  models/isolation_forest/","train.py + model.joblib (1.5 MB)"),
        ("  models/lstm/","train.py + lstm_model.pt (535 KB)"),
        ("  models/gnn/","train_gnn_azure.py + gnn_model.pt (70 KB)"),
        ("  models/random_forest/","train.py + model.joblib (91 MB)"),
        ("  pipeline/detection_pipeline.py","Core 4-pass pipeline (559 lines)"),
        ("  pipeline/test_cross_dataset.py","Cross-dataset test (606 lines)"),
        ("  scripts/live_capture.py","Scapy capture engine (724 lines)"),
        ("  scripts/simulate_attacks.py","5-scenario demo (404 lines)"),
        ("  scripts/syn_flood.py","SYN Flood simulation"),
        ("  scripts/port_scan.py","Port Scan simulation"),
        ("  scripts/ssh_brute.py","SSH Brute Force simulation"),
        ("  utils/data_pipeline.py","Data preprocessing (490 lines)"),
        ("  requirements.txt","Python dependencies"),
        ("  README.md","Project overview"),
    ]
    add_table(doc, ["Path","Description"], structure, caption="Table C.1: Project Directory Structure")
    add_para(doc, "")
    add_para(doc, "GitHub Repository: https://github.com/Kartikxdboii/RINADS", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "")
    add_para(doc, "— END OF REPORT —", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
