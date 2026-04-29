"""Build: Chapter 1 — Introduction"""
from docx_utils import *

def build(doc):
    add_page_break(doc)
    add_para(doc, "CHAPTER 1", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "INTRODUCTION", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    # 1.1
    add_heading_styled(doc, "1.1 Need Identification", level=2)
    add_para(doc, "The proliferation of networked computing systems and the rapid expansion of internet-connected infrastructure have dramatically increased the attack surface available to cybercriminals, state-sponsored actors, and malicious insiders. According to a report by Cybersecurity Ventures, global cybercrime costs were projected to reach USD 10.5 trillion annually by 2025, up from USD 3 trillion in 2015 — representing the greatest transfer of economic wealth in history. The Check Point Research Global Cyber Attacks Report (2024) documented a 38% increase in global cyberattacks compared to the previous year, with an average organization experiencing over 1,168 weekly attacks.")

    add_table(doc, ["Year","Est. Annual Cost (USD)","Weekly Attacks/Org","Notable Trend"],
        [["2018","$3 trillion","~450","Rise of crypto-jacking"],
         ["2020","$6 trillion","~700","Pandemic-driven exploits"],
         ["2022","$8 trillion","~950","Ransomware-as-a-Service"],
         ["2024","$9.5 trillion","~1,168","AI-powered attack automation"],
         ["2025","$10.5 trillion (proj.)","~1,300+","Supply chain and zero-day"]],
        caption="Table 1.1: Growth in Global Cyber Threat Landscape")

    add_para(doc, "In response to these escalating threats, Intrusion Detection Systems (IDS) have become an essential component of any organization's cybersecurity posture. An IDS monitors network traffic and system activities for malicious behaviour or policy violations, serving as an automated security analyst that examines every packet or flow traversing the network.")
    add_para(doc, "Traditional IDS deployments fall into two broad categories:")
    add_bold_para(doc, "1. Signature-based IDS (e.g., Snort, Suricata): ", "These systems maintain a database of known attack signatures. While fast and accurate for known threats, signature-based systems are fundamentally reactive: they cannot detect zero-day attacks, novel malware variants, or sophisticated attack campaigns that evade established patterns.")
    add_bold_para(doc, "2. Anomaly-based IDS (e.g., ML-based systems): ", "These systems learn a statistical model of 'normal' network behaviour and flag deviations as potential intrusions. However, existing anomaly-based systems suffer from high false positive rates in the range of 30-40%, resulting in 'alert fatigue' — where security analysts begin to ignore alerts, potentially missing genuine threats.")
    add_para(doc, "The mean time to detect a breach in 2023 was 204 days (IBM Cost of a Data Breach Report). Security Operations Centers (SOCs) report that analysts spend up to 32% of their time investigating false positives (Ponemon Institute, 2023). The cybersecurity skills gap reached 3.4 million unfilled positions globally in 2024 (ISC² Workforce Study), making automated, high-accuracy detection systems essential.")

    # 1.2
    add_heading_styled(doc, "1.2 Identification of Problem", level=2)
    add_para(doc, "Based on the need identification outlined above, the broad problem can be stated as follows:", bold=True)
    add_para(doc, "Existing network intrusion detection systems, whether signature-based or anomaly-based, fail to simultaneously achieve high detection accuracy and low false positive rates when deployed in real-world network environments.", bold=True, italic=True)
    add_para(doc, "Specifically, the problem encompasses the following dimensions:")
    add_bold_para(doc, "1. Single-perspective Analysis Limitation: ", "Current ML-based IDS systems typically rely on a single machine learning model to analyze network traffic. A single model can only capture one perspective of network behaviour — statistical anomalies, temporal patterns, or relational structures. No single model can simultaneously excel at detecting all attack types.")
    add_bold_para(doc, "2. High False Positive Rates: ", "Anomaly-based systems that rely on a single decision boundary inevitably produce a trade-off between detection rate and false alarm rate, generating unsustainable alert volumes for security teams.")
    add_bold_para(doc, "3. Lack of Attack Type Classification: ", "Many existing systems produce only binary (normal/attack) verdicts without identifying the specific type of attack, limiting the usefulness for incident response.")
    add_bold_para(doc, "4. Static Model Deployment: ", "Most deployed IDS solutions use models trained on a fixed dataset and do not incorporate mechanisms for real-time inference on live network traffic.")
    add_bold_para(doc, "5. Limited Generalization: ", "Models trained on one dataset often fail to generalize to traffic from different network environments, time periods, or attack variants.")

    # 1.3
    add_heading_styled(doc, "1.3 Identification of Tasks", level=2)
    tasks = [
        ("Task 1: Data Acquisition and Preprocessing","Acquire CIC-IDS2017 dataset (~2.83M flows, 78 features, 15 classes). Implement cleaning, encoding, normalization, and stratified splitting (70/15/15)."),
        ("Task 2: Isolation Forest (Pass 1)","Train unsupervised anomaly detection model with 200 trees."),
        ("Task 3: LSTM with Attention (Pass 2)","Design 2-layer LSTM with self-attention. Train on Azure ML Studio GPU."),
        ("Task 4: Graph Attention Network (Pass 3)","Design custom GAT with multi-head attention and port-based adjacency. Train on Azure GPU."),
        ("Task 5: Random Forest (Pass 4)","Train supervised multi-class classifier with 200 trees for attack type identification."),
        ("Task 6: Pipeline Integration","Integrate all 4 models with weighted score aggregation (10/25/30/35)."),
        ("Task 7: Cross-Dataset Testing","Test on unseen CSE-CIC-IDS2018 dataset with feature harmonization."),
        ("Task 8: Backend API","Develop FastAPI REST backend with 12 endpoints."),
        ("Task 9: Frontend Dashboard","Build React 19 interactive dashboard with 7 views."),
        ("Task 10: Live Capture","Develop Scapy-based packet capture engine with 78-feature extraction."),
        ("Task 11: Documentation","Prepare comprehensive documentation and project report."),
    ]
    add_table(doc, ["Task","Description"], [[t,d] for t,d in tasks], caption="Table 1.3: Project Task Decomposition")

    # 1.4 Timeline
    add_heading_styled(doc, "1.4 Timeline", level=2)
    add_para(doc, "The project was executed over a 16-week period from January to April 2026, following a phased development approach organized into five major phases.")
    add_image(doc, "gantt_chart.png", "Figure 1.2: RINADS Project Gantt Chart (16 Weeks)", width=6.0)

    add_table(doc, ["Week","Phase","Component","Status"],
        [["1-2","Phase 1: Foundation","Environment Setup + Data Pipeline","✓ Complete"],
         ["3-4","Phase 1: Foundation","Isolation Forest + Random Forest Training","✓ Complete"],
         ["5-6","Phase 2: Deep Learning","LSTM Setup + Azure GPU Training","✓ Complete"],
         ["7-8","Phase 2: Deep Learning","GNN/GAT Architecture + Azure GPU Training","✓ Complete"],
         ["9-11","Phase 3: Integration","Pipeline Integration + FastAPI + Cross-Dataset","✓ Complete"],
         ["12-14","Phase 4: Frontend","React Dashboard (Design + Features + Polish)","✓ Complete"],
         ["15-16","Phase 5: Polish","Attack Simulation + Live Capture + Docs","✓ Complete"]],
        caption="Table 1.2: Project Timeline")

    # 1.5
    add_heading_styled(doc, "1.5 Organization of the Report", level=2)
    add_bold_para(doc, "Chapter 1 — Introduction: ", "Presents the context, need identification, problem statement, task decomposition, project timeline, and report organization.")
    add_bold_para(doc, "Chapter 2 — Literature Review: ", "Provides a comprehensive review of existing intrusion detection systems, machine learning approaches to network security, bibliometric analysis, problem definition, and objectives.")
    add_bold_para(doc, "Chapter 3 — Design Flow / Process: ", "Details system design methodology, feature evaluation, design constraints, alternative architectures, design selection rationale, and implementation methodology.")
    add_bold_para(doc, "Chapter 4 — Results Analysis and Validation: ", "Presents comprehensive results including data pipeline, model training, pipeline evaluation, cross-dataset testing, API/dashboard validation, and live capture testing.")
    add_bold_para(doc, "Chapter 5 — Conclusion and Future Work: ", "Summarizes outcomes, discusses deviations, and proposes future directions.")
    add_bold_para(doc, "Appendices: ", "Include User Manual (A), API Documentation (B), and Source Code Listings (C).")
