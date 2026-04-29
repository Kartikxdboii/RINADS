"""Build: Abstract, Abbreviations, Symbols, TOC, List of Figures/Tables"""
from docx_utils import *

def build(doc):
    # ── ABSTRACT ──
    add_page_break(doc)
    add_para(doc, "ABSTRACT", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, "Network intrusion detection remains a critical challenge in modern cybersecurity, with traditional signature-based systems failing to detect novel and sophisticated attack patterns while anomaly-based approaches suffer from unacceptably high false positive rates, often exceeding 30-40%. This project presents RINADS (Recursive Intelligence Network Anomaly Detection System), a novel multi-pass machine learning pipeline that addresses these limitations by combining four specialized models — Isolation Forest, LSTM with Attention, Graph Attention Network (GAT), and Random Forest — to analyze network traffic from statistical, temporal, graph-structural, and behavioral perspectives, respectively.")
    add_para(doc, "The system is trained on the CIC-IDS2017 benchmark dataset comprising approximately 2.83 million labeled network flows across 15 classes (1 benign + 14 attack types) with 78 extracted features per flow. Each model in the pipeline contributes a normalized anomaly score weighted by its individual performance: Isolation Forest (10%), LSTM with Attention (25%), GNN/GAT (30%), and Random Forest (35%). The weighted scores are aggregated, and a threshold of 0.5 determines the final binary verdict (attack or normal), while the Random Forest additionally provides multi-class attack type classification.")
    add_para(doc, "Experimental evaluation on 50,000 test flows demonstrates that the combined pipeline achieves 99.74% accuracy, 99.32% precision, 99.14% recall, an F1 score of 0.9923, a ROC-AUC of 0.9999, and a false positive rate of only 0.14% — significantly surpassing every individual model. Cross-dataset generalization testing on the unseen CSE-CIC-IDS2018 dataset reveals 77.5% accuracy with 96.09% precision, confirming robust transferability for familiar attack patterns while identifying the need for periodic retraining against novel attack vectors.")
    add_para(doc, "The project delivers a full-stack implementation comprising the ML pipeline, a FastAPI REST backend with 12 endpoints, a React 19 interactive dashboard with 7 views, a real-time live packet capture engine using Scapy, and attack simulation scripts for demonstration purposes. The LSTM and GNN models were trained on Microsoft Azure ML Studio using GPU compute instances (NC6 with Tesla K80).")
    add_bold_para(doc, "Keywords: ", "Intrusion Detection System, Machine Learning, Multi-Pass Detection, Isolation Forest, LSTM, Graph Attention Network, Random Forest, Ensemble Learning, CIC-IDS2017, Network Security, Anomaly Detection, Deep Learning")

    # ── GRAPHICAL ABSTRACT ──
    add_page_break(doc)
    add_para(doc, "GRAPHICAL ABSTRACT", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_image(doc, "pipeline_architecture.png", "Graphical Abstract: RINADS Multi-Pass Detection Pipeline", width=6.0)
    add_image(doc, "system_architecture.png", "System Architecture Overview", width=6.0)

    # ── ABBREVIATIONS ──
    add_page_break(doc)
    add_para(doc, "ABBREVIATIONS", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    abbrevs = [
        ("ACK","Acknowledgement (TCP Flag)"),("API","Application Programming Interface"),
        ("AUC","Area Under Curve"),("CIC","Canadian Institute for Cybersecurity"),
        ("CORS","Cross-Origin Resource Sharing"),("CSV","Comma-Separated Values"),
        ("DDoS","Distributed Denial of Service"),("DoS","Denial of Service"),
        ("FN","False Negative"),("FP","False Positive"),("FPR","False Positive Rate"),
        ("GAT","Graph Attention Network"),("GNN","Graph Neural Network"),
        ("GPU","Graphics Processing Unit"),("HTTP","Hypertext Transfer Protocol"),
        ("IAT","Inter-Arrival Time"),("IDS","Intrusion Detection System"),
        ("IF","Isolation Forest"),("JSON","JavaScript Object Notation"),
        ("LSTM","Long Short-Term Memory"),("ML","Machine Learning"),
        ("REST","Representational State Transfer"),("RF","Random Forest"),
        ("RINADS","Recursive Intelligence Network Anomaly Detection System"),
        ("ROC","Receiver Operating Characteristic"),("SOC","Security Operations Center"),
        ("SYN","Synchronize (TCP Flag)"),("TCP","Transmission Control Protocol"),
        ("UDP","User Datagram Protocol"),
    ]
    add_table(doc, ["Abbreviation", "Full Form"], abbrevs)

    # ── SYMBOLS ──
    add_page_break(doc)
    add_para(doc, "SYMBOLS", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    symbols = [
        ("X","Feature matrix (input data)"),("y","Label vector (ground truth)"),
        ("w_i","Weight assigned to model i in ensemble"),
        ("θ","Threshold for binary classification (0.5)"),
        ("σ","Sigmoid activation function"),
        ("h_t","Hidden state at time step t (LSTM)"),
        ("c_t","Cell state at time step t (LSTM)"),
        ("α_ij","Attention coefficient from node i to j (GAT)"),
        ("A","Adjacency matrix (GNN)"),
        ("TP","True Positive count"),("TN","True Negative count"),
        ("FP","False Positive count"),("FN","False Negative count"),
    ]
    add_table(doc, ["Symbol", "Description"], symbols)

    # ── TABLE OF CONTENTS ──
    add_page_break(doc)
    add_para(doc, "TABLE OF CONTENTS", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    toc_items = [
        "List of Figures ............... i",
        "List of Tables ............... ii",
        "Abstract ..................... iii",
        "Graphical Abstract ........... iv",
        "Abbreviations ................ v",
        "Symbols ...................... vi",
        "",
        "Chapter 1. Introduction .......................... 1",
        "   1.1 Need Identification",
        "   1.2 Identification of Problem",
        "   1.3 Identification of Tasks",
        "   1.4 Timeline",
        "   1.5 Organization of the Report",
        "",
        "Chapter 2. Literature Review ..................... 10",
        "   2.1 Timeline of the Reported Problem",
        "   2.2 Proposed Solutions in Literature",
        "   2.3 Bibliometric Analysis",
        "   2.4 Review Summary",
        "   2.5 Problem Definition",
        "   2.6 Goals and Objectives",
        "",
        "Chapter 3. Design Flow / Process ................. 20",
        "   3.1 Evaluation and Selection of Specifications",
        "   3.2 Design Constraints",
        "   3.3 Feature Finalization Subject to Constraints",
        "   3.4 Design Flow — Alternative Designs",
        "   3.5 Design Selection",
        "   3.6 Implementation Plan / Methodology",
        "",
        "Chapter 4. Results Analysis and Validation ....... 30",
        "   4.1 Implementation of Solution",
        "   4.2 Data Pipeline Implementation",
        "   4.3 Model Training Results",
        "   4.4 Multi-Pass Pipeline Integration",
        "   4.5 Cross-Dataset Generalization Testing",
        "   4.6 API Backend and Dashboard",
        "   4.7 Live Capture and Attack Simulation",
        "   4.8 Data Validation and Interpretation",
        "",
        "Chapter 5. Conclusion and Future Work ............ 50",
        "   5.1 Conclusion",
        "   5.2 Future Work",
        "",
        "References ...................................... 55",
        "Appendix A — User Manual ....................... 57",
        "Appendix B — API Documentation ................. 62",
        "Appendix C — Source Code Listings ............... 65",
    ]
    for item in toc_items:
        if item == "":
            doc.add_paragraph()
        elif item.startswith("   "):
            add_para(doc, item, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
        else:
            add_para(doc, item, bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)

    # ── LIST OF FIGURES ──
    add_page_break(doc)
    add_para(doc, "LIST OF FIGURES", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    figs = [
        ("1.1","Growth in Global Cyberattack Volume"),("1.2","RINADS Project Gantt Chart"),
        ("3.1","RINADS High-Level System Architecture"),("3.2","Multi-Pass Detection Pipeline Architecture"),
        ("3.3","Data Pipeline Flowchart"),("4.1","CIC-IDS2017 Dataset Class Distribution"),
        ("4.8","Random Forest Top-10 Feature Importance"),("4.11","False Positive Rate Comparison"),
        ("4.12","Pipeline Confusion Matrix"),("4.13","Model Accuracy Comparison Bar Chart"),
        ("4.14","Model Weight Distribution Pie Chart"),("4.15","Cross-Dataset Generalization Comparison"),
    ]
    add_table(doc, ["Figure No.", "Title"], figs)

    # ── LIST OF TABLES ──
    add_page_break(doc)
    add_para(doc, "LIST OF TABLES", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    tabs = [
        ("1.1","Growth in Global Cyber Threat Landscape"),("1.2","Project Timeline"),
        ("2.1","Bibliometric Analysis of IDS Techniques"),
        ("3.1","Dataset Comparison"),("3.2","Feature Categories"),("3.3","Technology Stack"),
        ("3.4","Design Alternative Comparison"),("3.5","Model Architecture Summary"),
        ("4.1","CIC-IDS2017 CSV Files"),("4.2","Data Cleaning Summary"),("4.3","Label Distribution"),
        ("4.4","Train/Val/Test Split"),("4.5","Isolation Forest Results"),
        ("4.7","LSTM Architecture"),("4.9","LSTM Results"),("4.10","GNN Architecture"),
        ("4.12","GNN Results"),("4.13","Random Forest Results"),
        ("4.15","RF Feature Importance"),("4.16","Pipeline Combined Results"),
        ("4.17","Pipeline Confusion Matrix"),("4.19","Cross-Dataset Results"),
        ("4.21","API Endpoints"),("4.24","Achievement Summary"),
    ]
    add_table(doc, ["Table No.", "Title"], tabs)
