"""Build: Chapter 2 — Literature Review"""
from docx_utils import *

def build(doc):
    add_page_break(doc)
    add_para(doc, "CHAPTER 2", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "LITERATURE REVIEW / BACKGROUND STUDY", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    # 2.1
    add_heading_styled(doc, "2.1 Timeline of the Reported Problem", level=2)
    add_para(doc, "The problem of detecting unauthorized or malicious activity within computer networks has been a subject of academic and industrial research since the inception of networked computing.")
    events = [
        ("1980","James P. Anderson published the seminal report 'Computer Security Threat Monitoring and Surveillance' for the U.S. Department of Defense, establishing the concept of automated intrusion detection."),
        ("1987","Dorothy Denning published 'An Intrusion-Detection Model' in IEEE Transactions, formalizing the theoretical foundation for anomaly-based intrusion detection."),
        ("1998","DARPA Intrusion Detection Evaluation at MIT Lincoln Lab produced the KDD Cup 1999 dataset. Martin Roesch released Snort, the first widely-adopted open-source signature-based IDS."),
        ("2009","Tavallaee et al. proposed the NSL-KDD dataset as an improved version of KDD Cup 1999, addressing redundancy issues. Suricata released as multi-threaded IDS/IPS engine."),
        ("2012","Deep learning revolution (AlexNet/ImageNet) sparked research into applying DNNs to cybersecurity problems including intrusion detection."),
        ("2017","CIC-IDS2017 dataset released by Canadian Institute for Cybersecurity — ~2.83M labeled flows, 78 features, 15 classes. Became the new benchmark standard."),
        ("2018","CSE-CIC-IDS2018 dataset released with additional attack types. Used in RINADS for cross-dataset generalization testing."),
        ("2020-2025","Exponential growth in AI-powered IDS research including ensemble methods, attention mechanisms, GNNs, federated learning, and transformers."),
    ]
    add_table(doc, ["Year","Key Development"], events, caption="Table 2.0: Timeline of IDS Evolution")

    # 2.2
    add_heading_styled(doc, "2.2 Proposed Solutions in Literature", level=2)
    add_heading_styled(doc, "2.2.1 Signature-Based Systems", level=3)
    add_para(doc, "Signature-based IDS (Snort, Suricata, Zeek/Bro) match network traffic against a database of known attack patterns. Research by Roesch (1999) and Paxson (1999) established the foundations for pattern-matching engines.")
    add_bold_para(doc, "Strengths: ", "Near-zero false positive rates for known attacks; fast, deterministic matching; well-understood operational model.")
    add_bold_para(doc, "Limitations: ", "Cannot detect zero-day attacks; requires constant signature database updates; vulnerable to evasion through obfuscation and polymorphism.")

    add_heading_styled(doc, "2.2.2 Statistical Anomaly Detection", level=3)
    add_para(doc, "Liu et al. (2008) proposed the Isolation Forest algorithm for anomaly detection, based on the insight that anomalies are 'few and different' and therefore easier to isolate through random partitioning. Isolation Forest has been widely adopted in network IDS research due to its computational efficiency and unsupervised nature.")
    add_para(doc, "Lakhina et al. (2004) applied Principal Component Analysis (PCA) to network traffic anomaly detection, demonstrating that volume anomalies could be detected by analyzing principal components of traffic flow matrices.")

    add_heading_styled(doc, "2.2.3 Supervised Classification", level=3)
    add_para(doc, "Research by Amor et al. (2004), Zhang and Zulkernine (2006), and Farnaaz and Jabbar (2016) demonstrated the effectiveness of supervised classifiers — Naive Bayes, Decision Trees, SVMs, and Random Forest — for network intrusion detection. Farnaaz and Jabbar (2016) reported that Random Forest achieved 99.67% accuracy on NSL-KDD.")

    add_heading_styled(doc, "2.2.4 Deep Learning Approaches", level=3)
    add_para(doc, "Kim et al. (2016), Staudemeyer (2015), and Yin et al. (2017) applied LSTM networks to IDS, leveraging their ability to model temporal dependencies. Wang et al. (2017) applied CNNs to network traffic as 2D images. Mirsky et al. (2018) proposed Kitsune, an ensemble of autoencoders for unsupervised anomaly detection.")

    add_heading_styled(doc, "2.2.5 Graph Neural Network Approaches", level=3)
    add_para(doc, "Lo et al. (2022), Zhou et al. (2020), and Bilot et al. (2023) explored GNNs for network security. Graph Attention Networks (GAT), proposed by Veličković et al. (2018), extend GNNs with attention mechanisms that allow nodes to differentially weight information from neighbours based on learned importance.")

    add_heading_styled(doc, "2.2.6 Ensemble and Hybrid Approaches", level=3)
    add_para(doc, "Researchers including Peddabachigari et al. (2007) and Al-Yaseen et al. (2017) explored combining multiple classifiers. These ensemble approaches consistently demonstrated that combining diverse models improves accuracy. However, most existing ensemble work combines models of the same type rather than fundamentally different analysis paradigms — a distinction central to the RINADS contribution.")

    # 2.3
    add_heading_styled(doc, "2.3 Bibliometric Analysis", level=2)
    add_table(doc, ["Technique","Representative Work","Reported Effectiveness","Drawbacks"],
        [["Signature Matching","Roesch (1999)","~100% on known attacks","Cannot detect zero-day"],
         ["Isolation Forest","Liu et al. (2008)","85-90% accuracy","High FPR (10-15%)"],
         ["Random Forest","Farnaaz & Jabbar (2016)","99.67% on NSL-KDD","No temporal context"],
         ["LSTM/RNN","Yin et al. (2017)","97.5% on NSL-KDD","Computationally expensive"],
         ["CNN","Wang et al. (2017)","97.8% on NSL-KDD","Unnatural flow representation"],
         ["Autoencoder","Mirsky et al. (2018)","96% on various","No attack classification"],
         ["GNN/GAT","Veličković et al. (2018)","98%+","Requires graph construction"],
         ["Ensemble (homo.)","Peddabachigari (2007)","98.5% on KDD","Single paradigm only"],
         ["Multi-pass (RINADS)","This project","99.74% on CIC-IDS2017","Higher latency per flow"]],
        caption="Table 2.1: Bibliometric Analysis of IDS Techniques")

    # 2.4
    add_heading_styled(doc, "2.4 Review Summary", level=2)
    add_para(doc, "The comprehensive literature review reveals the following key findings that directly inform the RINADS design:")
    add_bold_para(doc, "Finding 1: ", "No single model type is sufficient. Statistical models detect volume-based anomalies but miss sophisticated attacks. Temporal models capture time-evolving patterns but cannot identify coordinated multi-source attacks. Graph models excel at relational patterns but may miss isolated anomalies.")
    add_bold_para(doc, "Finding 2: ", "Ensemble approaches consistently outperform individual models. However, most existing work combines models of the same paradigm rather than different analysis paradigms.")
    add_bold_para(doc, "Finding 3: ", "CIC-IDS2017 is the current benchmark standard with 2.83M flows, 78 features, and 15 classes.")
    add_bold_para(doc, "Finding 4: ", "False positive reduction is the primary operational challenge. High FPR (30-40%) in operational deployments remains the critical barrier.")
    add_bold_para(doc, "Finding 5: ", "Full-stack deployment is rarely addressed. Most research focuses on the ML pipeline in isolation.")

    # 2.5
    add_heading_styled(doc, "2.5 Problem Definition", level=2)
    add_para(doc, "Based on the literature review findings, the specific problem addressed by this project is formally defined as:", bold=True)
    add_para(doc, "Design, implement, and evaluate a multi-pass heterogeneous ensemble machine learning pipeline for network intrusion detection that combines statistical (Isolation Forest), temporal (LSTM with Attention), graph-based (Graph Attention Network), and behavioral (Random Forest) analysis paradigms, achieving detection accuracy ≥ 94%, false positive rate ≤ 15%, multi-class attack type classification for 14 distinct categories, and real-time inference capability through a REST API and interactive dashboard.", italic=True)

    # 2.6
    add_heading_styled(doc, "2.6 Goals and Objectives", level=2)
    objectives = [
        ("Obj 1","Implement 5-step data preprocessing pipeline for CIC-IDS2017 with stratified 70/15/15 split"),
        ("Obj 2","Train Isolation Forest (Pass 1) with FPR < 15%"),
        ("Obj 3","Train LSTM + Attention (Pass 2) on Azure GPU with ≥ 95% accuracy"),
        ("Obj 4","Train GAT (Pass 3) on Azure GPU with ≥ 97% accuracy"),
        ("Obj 5","Train Random Forest (Pass 4) for multi-class with ≥ 99% accuracy"),
        ("Obj 6","Integrate all 4 models: combined accuracy ≥ 94%, FPR ≤ 15%"),
        ("Obj 7","Develop FastAPI backend with ≥ 5 endpoints"),
        ("Obj 8","Build React dashboard with ≥ 5 views"),
        ("Obj 9","Develop Scapy live capture engine with 78-feature extraction"),
        ("Obj 10","Create ≥ 3 attack simulation scripts"),
        ("Obj 11","Cross-dataset generalization test on CSE-CIC-IDS2018"),
    ]
    add_table(doc, ["Objective","Description"], objectives, caption="Table 2.2: Project Objectives")
