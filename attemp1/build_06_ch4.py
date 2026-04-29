"""Build: Chapter 4 — Results Analysis and Validation"""
from docx_utils import *

def build(doc):
    add_page_break(doc)
    add_para(doc, "CHAPTER 4", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "RESULTS ANALYSIS AND VALIDATION", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    # 4.1
    add_heading_styled(doc, "4.1 Implementation of Solution", level=2)
    add_para(doc, "The RINADS system was implemented using modern tools and frameworks. The complete source code is hosted at: https://github.com/Kartikxdboii/RINADS")

    # 4.2
    add_heading_styled(doc, "4.2 Data Pipeline Implementation", level=2)
    add_table(doc, ["CSV File","Day","Rows","Attack Types Present"],
        [["Monday-WorkingHours","Monday","~529,918","BENIGN only"],
         ["Tuesday-WorkingHours","Tuesday","~445,909","FTP-Patator, SSH-Patator"],
         ["Wednesday-WorkingHours","Wednesday","~692,703","DoS (4 types), Heartbleed"],
         ["Thursday-Morning","Thursday AM","~170,366","Web Attacks (3 types)"],
         ["Thursday-Afternoon","Thursday PM","~288,602","Infiltration"],
         ["Friday-Morning","Friday AM","~191,033","Bot"],
         ["Friday-PM-DDoS","Friday PM","~225,745","DDoS"],
         ["Friday-PM-PortScan","Friday PM","~286,467","PortScan"],
         ["Total","","~2,830,743","14 attack types + BENIGN"]],
        caption="Table 4.1: CIC-IDS2017 CSV Files and Row Counts")

    add_table(doc, ["Cleaning Step","Rows Removed","% of Total"],
        [["NaN values","~1,358","0.048%"],["Infinity values","~288","0.010%"],
         ["Duplicates","Variable","< 0.5%"],["Total removed","~1,646+","< 0.6%"],
         ["Final clean dataset","~2,827,876","99.9%"]],
        caption="Table 4.2: Data Cleaning Summary")

    add_image(doc, "class_distribution.png", "Figure 4.1: CIC-IDS2017 Dataset Class Distribution", width=6.0)

    add_table(doc, ["Split","Rows","Percentage","Attack Ratio","Purpose"],
        [["Training","~1,761,780","70%","~19.7%","Model learning"],
         ["Validation","~377,524","15%","~19.7%","Hyperparameter tuning"],
         ["Test","~377,524","15%","~19.7%","Final evaluation"]],
        caption="Table 4.4: Train/Validation/Test Split Statistics")

    # 4.3
    add_heading_styled(doc, "4.3 Model Training Results", level=2)

    # 4.3.1 IF
    add_heading_styled(doc, "4.3.1 Isolation Forest (Pass 1) — Unsupervised Anomaly Detection", level=3)
    add_table(doc, ["Parameter","Value"],
        [["Algorithm","Isolation Forest (scikit-learn)"],["n_estimators","200 trees"],
         ["contamination","0.20"],["Training time","~84 seconds on CPU"],["Model size","1.5 MB"]],
        caption="Table 4.5: Isolation Forest Configuration")
    add_table(doc, ["Metric","Value","Interpretation"],
        [["Accuracy","81.6%","Correct classification rate"],["Precision","46.1%","~46% of flagged are attacks"],
         ["Recall","54.5%","Catches ~half of attacks"],["F1 Score","0.500","Harmonic mean"],
         ["ROC-AUC","0.7303","Decent ranking ability"],["FPR","12.9%","Below 15% target"]],
        caption="Table 4.6: Isolation Forest Evaluation Results")
    add_para(doc, "The Isolation Forest achieves its primary objective as a fast, unsupervised first-pass filter. While its 54.5% recall is insufficient for standalone deployment, it fulfills two critical roles: FPR below the 15% target, and complementary detection of statistically unusual flows missed by supervised models. It contributes only 10% weight to the ensemble.")

    # 4.3.2 LSTM
    add_heading_styled(doc, "4.3.2 LSTM with Attention (Pass 2) — Temporal Pattern Detection", level=3)
    add_table(doc, ["Component","Specification"],
        [["Input size","78 features per flow"],["Sequence length","10 flows (sliding window)"],
         ["LSTM layers","2 (stacked)"],["Hidden size","64 units per layer"],
         ["Attention","Self-attention (Linear(64→1) + Softmax)"],
         ["Classifier","Linear(64→32)→ReLU→Dropout→Linear(32→1)→Sigmoid"],
         ["Parameters","72,322"],["Platform","Azure ML Studio (NC6, K80 GPU)"],
         ["Training time","~47 minutes"],["Model size","535 KB"]],
        caption="Table 4.7: LSTM Architecture and Training Configuration")
    add_table(doc, ["Metric","Value","Improvement over IF"],
        [["Accuracy","97.9%","+16.3%"],["Precision","96.5%","+50.4%"],
         ["Recall","96.2%","+41.7%"],["F1 Score","0.964","+0.464"],
         ["ROC-AUC","0.9975","+0.267"],["FPR","1.8%","−11.1%"]],
        caption="Table 4.9: LSTM Evaluation Results")
    add_para(doc, "The LSTM demonstrates dramatic improvement over the Isolation Forest. Its ROC-AUC of 0.9975 indicates near-perfect discrimination. The attention mechanism allows the model to focus on the most suspicious flows within each 10-flow sequence. Its key strength is temporal pattern detection: identifying attacks that appear normal individually but suspicious in sequence.")

    # 4.3.3 GNN
    add_heading_styled(doc, "4.3.3 GNN — Graph Attention Network (Pass 3)", level=3)
    add_table(doc, ["Component","Specification"],
        [["Input projection","Linear(78→64) + ReLU"],
         ["GAT Layer 1","GraphAttentionLayer(64→64, 4 heads) + LayerNorm + Residual"],
         ["GAT Layer 2","GraphAttentionLayer(64→64, 4 heads) + LayerNorm + Residual"],
         ["Graph construction","Destination-port adjacency"],
         ["Parameters","15,873"],["Platform","Azure ML Studio (NC6, K80)"],
         ["Training time","~35 minutes"],["Model size","70 KB"]],
        caption="Table 4.10: GNN Architecture Configuration")
    add_table(doc, ["Metric","Value","vs LSTM"],
        [["Accuracy","98.4%","+0.5%"],["Precision","97.8%","+1.3%"],
         ["Recall","93.7%","−2.5%"],["F1 Score","0.957","−0.007"],
         ["ROC-AUC","0.9989","+0.0014"],["FPR","0.6%","−1.2%"]],
        caption="Table 4.12: GNN Evaluation Results")
    add_para(doc, "The GNN achieves the highest ROC-AUC (0.9989) and lowest FPR (0.6%) of all individual models. The graph-based neighborhood context reduces false alarms: a suspicious-looking flow surrounded by normal neighbours has its anomaly score reduced. It receives 30% weight in the ensemble.")

    # 4.3.4 RF
    add_heading_styled(doc, "4.3.4 Random Forest (Pass 4) — Multi-Class Classification", level=3)
    add_table(doc, ["Metric","Value"],
        [["n_estimators","200 trees"],["max_depth","30"],["class_weight","balanced"],
         ["Training time","~8 min CPU"],["Model size","91 MB"],["Classes","15"],
         ["Accuracy","99.3%"],["Precision","99.8%"],["Recall","99.3%"],
         ["F1 Score","0.996"],["FPR","0.77%"],["Attacks missed","18 out of 63,861"]],
        caption="Table 4.13: Random Forest Configuration and Results")
    add_image(doc, "feature_importance.png", "Figure 4.8: Random Forest Top-10 Feature Importance", width=5.5)
    add_para(doc, "The Random Forest is the best individual model (99.3% accuracy). Destination Port is the most discriminative feature (0.142), followed by TCP window sizes and packet length statistics. It receives the highest weight (35%) and uniquely provides multi-class attack type classification.")

    # 4.4
    add_heading_styled(doc, "4.4 Multi-Pass Pipeline Integration", level=2)
    add_para(doc, "Final Score = 0.10 × IF + 0.25 × LSTM + 0.30 × GNN + 0.35 × RF. If Score ≥ 0.5 → ATTACK.", bold=True)
    add_image(doc, "model_accuracy.png", "Figure 4.13: Model Accuracy Comparison", width=5.5)
    add_table(doc, ["Metric","Pipeline","Best Individual","Improvement"],
        [["Accuracy","99.74%","99.3% (RF)","+0.44%"],
         ["Precision","99.32%","99.8% (RF)","−0.48%"],
         ["Recall","99.14%","99.3% (RF)","−0.16%"],
         ["F1 Score","0.9923","0.996 (RF)","−0.004"],
         ["ROC-AUC","0.9999","0.9989 (GNN)","+0.001"],
         ["FPR","0.14%","0.6% (GNN)","4.3× better"]],
        caption="Table 4.16: RINADS Pipeline Combined Results (50,000 Test Flows)")
    add_image(doc, "confusion_matrix.png", "Figure 4.12: Pipeline Confusion Matrix (50,000 Test Flows)", width=4.5)
    add_image(doc, "weight_distribution.png", "Figure 4.14: Model Weight Distribution", width=4.5)
    add_image(doc, "fpr_comparison.png", "Figure 4.11: False Positive Rate Comparison", width=5.5)
    add_para(doc, "The pipeline achieves a 5.5× reduction in FPR compared to the best individual model. In a network processing 1 million flows/day, the pipeline generates ~1,400 false alarms vs ~6,000 for GNN alone — directly reducing analyst workload in SOCs.")

    # 4.5
    add_heading_styled(doc, "4.5 Cross-Dataset Generalization Testing", level=2)
    add_image(doc, "cross_dataset.png", "Figure 4.15: Cross-Dataset Generalization Comparison", width=5.5)
    add_table(doc, ["Metric","CIC-IDS2017 (Train)","CSE-CIC-IDS2018 (Cross)","Delta"],
        [["Accuracy","99.74%","77.5%","−22.2%"],["Precision","99.32%","96.09%","−3.2%"],
         ["Recall","99.14%","14.31%","−84.8%"],["F1 Score","0.9923","0.2489","−0.74"],
         ["ROC-AUC","0.9999","0.7786","−0.22"],["FPR","0.14%","0.21%","+0.07%"]],
        caption="Table 4.19: Cross-Dataset Generalization Results")
    add_bold_para(doc, "Finding 1 — High Precision Transfers (96.09%): ", "When the pipeline detects an attack on unseen data, it is correct 96% of the time. The specificity of learned attack signatures transfers well.")
    add_bold_para(doc, "Finding 2 — Low Recall on Novel Attacks (14.31%): ", "The pipeline misses 85.7% of attacks in the unseen dataset, primarily due to novel attack types (HOIC DDoS, Bot variant) not in training data. Familiar attacks (DoS-SlowHTTPTest, FTP-BruteForce) transfer at 100%.")
    add_bold_para(doc, "Finding 3 — FPR Remains Excellent (0.21%): ", "The model's concept of 'normal' traffic generalizes well across datasets.")

    # 4.6
    add_heading_styled(doc, "4.6 API Backend and Dashboard", level=2)
    add_table(doc, ["Endpoint","Method","Description","Response Time"],
        [["/","GET","Root — API info","< 10 ms"],["/health","GET","Health check","< 10 ms"],
         ["/stats","GET","Detection statistics","< 10 ms"],["/models","GET","Model details","< 10 ms"],
         ["/detect","POST","Single-flow detection","~50 ms"],["/detect/batch","POST","Batch (up to 1000)","~500 ms"],
         ["/simulate/result","POST","Push simulation result","< 10 ms"],
         ["/simulate/results","GET","Get simulation results","< 10 ms"],
         ["/simulate/clear","POST","Clear simulation state","< 10 ms"],
         ["/run/script","POST","Launch background script","< 50 ms"],
         ["/run/status","GET","Running process status","< 10 ms"],
         ["/run/stop","POST","Terminate script","< 50 ms"]],
        caption="Table 4.21: API Endpoint Specifications")

    add_table(doc, ["View","Description","Key Features"],
        [["Dashboard","System overview","Stats cards, Timeline chart, Attack pie chart"],
         ["Pipeline","Multi-pass visualization","Animated flow, per-model accuracy bars"],
         ["Models","Individual model details","4 model cards with metrics"],
         ["Live Feed","Real-time detection","Auto-updating table (2s polling)"],
         ["Threats","Attack-only view","Attack stats, confidence breakdown"],
         ["Sniffer","Live capture controls","Start/stop, packet statistics"],
         ["Attacks","Simulation controls","Script selection, target IP, execution"]],
        caption="Table 4.22: React Dashboard View Descriptions")

    # 4.7
    add_heading_styled(doc, "4.7 Live Capture and Attack Simulation", level=2)
    add_para(doc, "The live capture engine (scripts/live_capture.py, 724 lines) captures real network packets using Scapy, aggregates them into bidirectional flows using 5-tuple keys, extracts all 78 CIC-IDS2017 features, normalizes using training statistics, and sends to the API for real-time detection.")
    add_table(doc, ["Script","Attack Type","Method","Packets"],
        [["syn_flood.py","DDoS (SYN Flood)","TCP SYN from random ports","500"],
         ["port_scan.py","Port Scan","SYN probes to ports 1-1024","~1024"],
         ["ssh_brute.py","SSH Brute Force","Rapid connections to port 22","~100"],
         ["normal_traffic.py","Benign","HTTP GET + DNS queries","~50"]],
        caption="Table 4.23: Attack Simulation Scripts")

    # 4.8
    add_heading_styled(doc, "4.8 Data Validation and Interpretation", level=2)
    add_table(doc, ["Objective","Target","Achieved","Status"],
        [["Detection Accuracy","≥ 94%","99.74%","✓ Exceeded by 5.74%"],
         ["False Positive Rate","≤ 15%","0.14%","✓ Exceeded by 107×"],
         ["ROC-AUC","Not specified","0.9999","✓ Near-perfect"],
         ["ML Models","4","4 (IF, LSTM, GNN, RF)","✓ Complete"],
         ["API Endpoints","≥ 5","12","✓ Exceeded by 2.4×"],
         ["Dashboard Views","≥ 5","7","✓ Exceeded"],
         ["Attack Scripts","≥ 3","4 + 1 demo","✓ Exceeded"],
         ["Live Capture","Yes","724-line Scapy engine","✓ Complete"],
         ["Cross-Dataset","Generalize","77.5% on CIC-IDS2018","✓ Tested"],
         ["Azure Training","GPU","LSTM + GNN on NC6 (K80)","✓ Complete"]],
        caption="Table 4.24: Achievement Summary vs Project Objectives")
