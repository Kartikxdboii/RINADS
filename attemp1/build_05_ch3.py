"""Build: Chapter 3 — Design Flow / Process"""
from docx_utils import *

def build(doc):
    add_page_break(doc)
    add_para(doc, "CHAPTER 3", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "DESIGN FLOW / PROCESS", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    # 3.1
    add_heading_styled(doc, "3.1 Evaluation and Selection of Specifications / Features", level=2)
    add_heading_styled(doc, "3.1.1 Dataset Evaluation", level=3)
    add_table(doc, ["Dataset","Year","Size","Attack Types","Features","Limitations"],
        [["KDD Cup 1999","1999","5M records","4 categories","41","Outdated, redundant"],
         ["NSL-KDD","2009","150K records","4 categories","41","Still based on 1998 traffic"],
         ["UNSW-NB15","2015","2.5M records","9 categories","49","Limited attack diversity"],
         ["CIC-IDS2017 ✓","2017","2.83M flows","14 + benign","78","Class imbalance"],
         ["CSE-CIC-IDS2018","2018","16M+ flows","14 + benign","80","Very large dataset"]],
        caption="Table 3.1: Dataset Comparison for IDS Research")
    add_para(doc, "CIC-IDS2017 was selected for its realistic traffic generation, comprehensive attack coverage (14 types), rich feature set (78 flow-level features), benchmark status in recent research, and manageable size for the project timeline.")

    add_heading_styled(doc, "3.1.2 Feature Set Analysis", level=3)
    add_table(doc, ["Category","Count","Example Features","Relevance"],
        [["Packet Counts","2","Total Fwd/Bwd Packets","Flow volume profiling"],
         ["Packet Length Stats","12","Fwd/Bwd Pkt Len Max/Min/Mean/Std","Payload anomaly detection"],
         ["Flow Rates","4","Flow Bytes/s, Flow Packets/s","Volumetric attack detection"],
         ["Inter-Arrival Times","14","Flow/Fwd/Bwd IAT Mean/Std/Max/Min","Timing pattern analysis"],
         ["TCP Flags","12","FIN/SYN/RST/PSH/ACK/URG counts","Protocol state analysis"],
         ["Header/Segment Sizes","8","Fwd/Bwd Header Len, Avg Seg Size","Protocol anomaly detection"],
         ["Behavioral Metrics","9","Down/Up Ratio, Active/Idle stats","Connection behavior"],
         ["Other","17","Dest Port, Flow Duration, Subflow","Service identification"],
         ["Total","78","",""]],
        caption="Table 3.2: Feature Categories in CIC-IDS2017")

    add_heading_styled(doc, "3.1.3 Technology Stack Selection", level=3)
    add_table(doc, ["Layer","Selected","Alternatives","Rationale"],
        [["ML/DL Framework","PyTorch 2.x","TensorFlow, JAX","Dynamic graphs; pythonic API"],
         ["Traditional ML","scikit-learn","XGBoost","Includes IF; consistent API"],
         ["API Backend","FastAPI","Flask, Django","Async; auto-docs; Pydantic"],
         ["Frontend","React 19 + Vite 7","Vue.js, Angular","Rich ecosystem; Recharts"],
         ["Cloud Training","Azure ML Studio","AWS, Colab Pro","Student credits ($100)"],
         ["Packet Capture","Scapy","CICFlowMeter, Zeek","Native Python; cross-platform"],
         ["Dataset","CIC-IDS2017","NSL-KDD, UNSW","Benchmark; 78 features; 15 classes"]],
        caption="Table 3.3: Technology Stack Selection")

    # 3.2
    add_heading_styled(doc, "3.2 Design Constraints", level=2)
    add_bold_para(doc, "Economic: ", "Limited to Azure student credits ($100) for GPU training. Development on single laptop without dedicated server infrastructure. Models designed for CPU inference.")
    add_bold_para(doc, "Environmental: ", "Primary development on Windows 10/11 (Npcap required). Python 3.10+ and Node.js 18+ required.")
    add_bold_para(doc, "Safety/Ethical: ", "All attack simulations on isolated phone hotspot network (private 192.168.x.x). No malicious payloads. All activities on self-owned devices and networks.")
    add_bold_para(doc, "Technical: ", "Python inference limited to ~500 flows/sec on CPU. All 4 models must fit in CPU memory (~94 MB total). CIC-IDS2017 class imbalance (~80% benign) requires stratified sampling.")
    add_bold_para(doc, "Regulatory: ", "CIC-IDS2017 is publicly available anonymized data. Live capture on isolated private network only.")

    # 3.3
    add_heading_styled(doc, "3.3 Analysis and Feature Finalization Subject to Constraints", level=2)
    add_para(doc, "All 78 CIC-IDS2017 features are retained. MinMaxScaler selected over StandardScaler for bounded [0,1] range suitable for neural networks. LSTM sliding window of 10 flows selected empirically. GNN mini-batch graphs of 256 flows for efficient GPU memory usage. Ensemble weights (10/25/30/35) determined empirically based on individual model ROC-AUC and accuracy.")

    # 3.4
    add_heading_styled(doc, "3.4 Design Flow — Alternative Designs", level=2)
    add_heading_styled(doc, "3.4.1 Alternative Design 1: Single-Model IDS", level=3)
    add_para(doc, "Deploy a single high-accuracy model (Random Forest, 99.3% individually) as the sole detection engine. Advantages: simplest architecture, fastest inference, lowest memory. Disadvantages: blind spots for temporal and coordinated attacks; no redundancy; no fallback if model fails on specific attack types.")

    add_heading_styled(doc, "3.4.2 Alternative Design 2: Multi-Pass Heterogeneous Ensemble (RINADS)", level=3)
    add_para(doc, "Combine four fundamentally different model types, each analyzing flows from a unique perspective, and aggregate scores via weighted averaging. Advantages: complementary coverage, reduced false positives, multi-class capability, graceful degradation, per-model interpretability. Disadvantages: higher computation cost, larger memory footprint, more complex engineering.")
    add_image(doc, "pipeline_architecture.png", "Figure 3.2: Multi-Pass Detection Pipeline Architecture", width=6.0)

    # 3.5
    add_heading_styled(doc, "3.5 Design Selection", level=2)
    add_para(doc, "Selected: Alternative Design 2 — Multi-Pass Heterogeneous Ensemble", bold=True)
    add_table(doc, ["Criterion","Single-Model (RF)","Multi-Pass (RINADS)","Winner"],
        [["Accuracy","99.3%","99.74%","RINADS (+0.44%)"],
         ["False Positive Rate","0.77%","0.14%","RINADS (5.5× better)"],
         ["ROC-AUC","N/A","0.9999","RINADS"],
         ["Temporal Detection","No capability","LSTM captures patterns","RINADS"],
         ["Coordinated Detection","No capability","GNN detects multi-source","RINADS"],
         ["Attack Classification","Yes (native)","Yes (via RF Pass 4)","Tie"],
         ["Inference Speed","~5,000 flows/sec","~500 flows/sec","RF (faster)"],
         ["Memory","~91 MB","~94 MB","RF (marginal)"]],
        caption="Table 3.4: Design Alternative Comparison")
    add_para(doc, "The multi-pass design achieves a 5.5× improvement in false positive rate (0.14% vs 0.77%). The 0.14% FPR represents only 57 false alarms out of 41,545 normal test flows — a dramatic reduction from the 30-40% typical of traditional anomaly-based IDS.")

    # 3.6
    add_heading_styled(doc, "3.6 Implementation Plan / Methodology", level=2)
    add_heading_styled(doc, "3.6.1 Data Preprocessing Pipeline Flowchart", level=3)
    add_image(doc, "data_pipeline.png", "Figure 3.3: Data Preprocessing Pipeline Flowchart", width=4.5)

    add_heading_styled(doc, "3.6.2 Model Architecture Specifications", level=3)
    add_table(doc, ["Model","Type","Architecture","Parameters","Platform"],
        [["Isolation Forest","Unsupervised","200 trees, contamination=0.20","~200 trees","Local CPU"],
         ["LSTM + Attention","Deep Learning","2-layer LSTM(64) + Self-Attention + Linear","72,322","Azure NC6 (K80)"],
         ["GNN (GAT)","Deep Learning","Input(78→64) + 2×GAT(4 heads) + LayerNorm","15,873","Azure NC6 (K80)"],
         ["Random Forest","Supervised","200 trees, max_depth=30, balanced weights","~200 trees","Local CPU"]],
        caption="Table 3.5: Model Architecture Summary")

    add_heading_styled(doc, "3.6.3 Full System Architecture", level=3)
    add_image(doc, "system_architecture.png", "Figure 3.1: RINADS Full System Architecture", width=6.0)
    add_para(doc, "The system architecture comprises three main deployment components: (1) the FastAPI backend on port 8000 hosting the ML pipeline, (2) the React 19 dashboard on port 5173 for interactive visualization, and (3) the Scapy-based live capture engine running as an administrator process. All components communicate via HTTP/JSON REST APIs.")
