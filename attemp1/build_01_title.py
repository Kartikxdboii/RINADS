"""Build: Title page, Certificate, Acknowledgement"""
from docx_utils import *

def build(doc):
    # ── TITLE PAGE ──
    add_blank_lines(doc, 4)
    add_para(doc, "RINADS: RECURSIVE INTELLIGENCE NETWORK\nANOMALY DETECTION SYSTEM", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, "A Multi-Pass Machine Learning Pipeline for\nReal-Time Network Intrusion Detection", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    add_para(doc, "A PROJECT REPORT", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, "Submitted by", bold=True, italic=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "KARTIK RAJPUT", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, "in partial fulfillment for the award of the degree of", italic=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "BACHELOR OF TECHNOLOGY", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "IN", size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "COMPUTER SCIENCE AND ENGINEERING\n(CYBER SECURITY)", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    add_para(doc, "Chandigarh University", size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "APRIL 2026", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, "GitHub: https://github.com/Kartikxdboii/RINADS", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ── CERTIFICATE ──
    add_page_break(doc)
    add_blank_lines(doc, 2)
    add_para(doc, "BONAFIDE CERTIFICATE", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
    add_para(doc, 'Certified that this project report "RINADS: Recursive Intelligence Network Anomaly Detection System" is the bonafide work of KARTIK RAJPUT who carried out the project work under my/our supervision.')
    add_blank_lines(doc, 4)
    add_para(doc, "SIGNATURE", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_para(doc, "Head of the Department\nDepartment of Computer Science and Engineering (Cyber Security)\nChandigarh University")
    add_blank_lines(doc, 3)
    add_para(doc, "SIGNATURE", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_para(doc, "Supervisor\nDepartment of Computer Science and Engineering (Cyber Security)\nChandigarh University")
    add_blank_lines(doc, 3)
    add_para(doc, "Submitted for the project viva-voce examination held on _______________")
    add_blank_lines(doc, 2)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r1 = p.add_run("INTERNAL EXAMINER")
    r1.font.name = "Times New Roman"; r1.font.size = Pt(12); r1.bold = True
    r2 = p.add_run("                              ")
    r2.font.name = "Times New Roman"
    r3 = p.add_run("EXTERNAL EXAMINER")
    r3.font.name = "Times New Roman"; r3.font.size = Pt(12); r3.bold = True

    # ── ACKNOWLEDGEMENT ──
    add_page_break(doc)
    add_para(doc, "ACKNOWLEDGEMENT", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_para(doc, 'I would like to express my sincere gratitude to all those who contributed to the successful completion of this project, "RINADS: Recursive Intelligence Network Anomaly Detection System."')
    add_para(doc, "First and foremost, I extend my heartfelt thanks to my project supervisor for their invaluable guidance, continuous encouragement, and constructive feedback throughout the course of this project. Their expertise in the domains of cybersecurity and machine learning has been instrumental in shaping the direction and outcome of this work.")
    add_para(doc, "I am deeply grateful to the Head of the Department of Computer Science and Engineering (Cyber Security), Chandigarh University, for providing the necessary infrastructure, resources, and an enabling academic environment that facilitated the development of this project.")
    add_para(doc, "I wish to acknowledge the Canadian Institute for Cybersecurity (CIC) at the University of New Brunswick for making the CIC-IDS2017 and CSE-CIC-IDS2018 benchmark datasets publicly available, which served as the foundational datasets for training and validating the machine learning models in this project.")
    add_para(doc, "I also extend my thanks to Microsoft Azure for providing student credits through the Azure for Students programme, which enabled GPU-accelerated training of the LSTM and GNN deep learning models on Azure ML Studio.")
    add_para(doc, "I am thankful to the open-source communities behind PyTorch, scikit-learn, FastAPI, React, Scapy, and numerous other libraries and frameworks whose tools were indispensable to the implementation of RINADS.")
    add_para(doc, "Finally, I express my deep appreciation to my family and friends for their unwavering moral support, patience, and encouragement during the development period of this project.")
