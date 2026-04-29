"""Generate all charts and diagrams for the RINADS project report."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os

OUT = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.size": 11,
    "axes.titlesize": 13, "axes.labelsize": 11,
    "figure.facecolor": "white"
})

# ── 1. Model Accuracy Comparison ──
def chart_model_comparison():
    models = ["Isolation\nForest", "LSTM +\nAttention", "GNN\n(GAT)", "Random\nForest", "RINADS\nPipeline"]
    accuracy = [81.6, 97.9, 98.4, 99.3, 99.74]
    colors = ["#e74c3c", "#f39c12", "#2ecc71", "#3498db", "#8e44ad"]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(models, accuracy, color=colors, edgecolor="black", linewidth=0.5, width=0.6)
    for b, v in zip(bars, accuracy):
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.3, f"{v}%", ha="center", fontweight="bold", fontsize=10)
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Figure 4.13: Model Accuracy Comparison")
    ax.set_ylim(75, 102)
    ax.grid(axis="y", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "model_accuracy.png"), dpi=200)
    plt.close()

# ── 2. Weight Distribution Pie Chart ──
def chart_weights():
    labels = ["Isolation Forest\n(10%)", "LSTM + Attention\n(25%)", "GNN/GAT\n(30%)", "Random Forest\n(35%)"]
    sizes = [10, 25, 30, 35]
    colors = ["#e74c3c", "#f39c12", "#2ecc71", "#3498db"]
    fig, ax = plt.subplots(figsize=(6, 6))
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, autopct="%1.0f%%",
        startangle=90, textprops={"fontsize": 10}, pctdistance=0.75)
    for t in autotexts:
        t.set_fontweight("bold")
    ax.set_title("Figure 4.14: Model Weight Distribution in Ensemble")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "weight_distribution.png"), dpi=200)
    plt.close()

# ── 3. FPR Comparison ──
def chart_fpr():
    models = ["Traditional\nAnomaly IDS", "Isolation\nForest", "LSTM", "GNN", "Random\nForest", "RINADS\nPipeline"]
    fpr = [35.0, 12.9, 1.8, 0.6, 0.77, 0.14]
    colors = ["#95a5a6", "#e74c3c", "#f39c12", "#2ecc71", "#3498db", "#8e44ad"]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(models, fpr, color=colors, edgecolor="black", linewidth=0.5, width=0.6)
    for b, v in zip(bars, fpr):
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.3, f"{v}%", ha="center", fontweight="bold", fontsize=9)
    ax.set_ylabel("False Positive Rate (%)")
    ax.set_title("Figure 4.11: False Positive Rate Comparison")
    ax.grid(axis="y", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fpr_comparison.png"), dpi=200)
    plt.close()

# ── 4. Cross-Dataset Comparison ──
def chart_cross_dataset():
    metrics = ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]
    v2017 = [99.74, 99.32, 99.14, 99.23, 99.99]
    v2018 = [77.5, 96.09, 14.31, 24.89, 77.86]
    x = np.arange(len(metrics))
    w = 0.35
    fig, ax = plt.subplots(figsize=(8, 5))
    b1 = ax.bar(x-w/2, v2017, w, label="CIC-IDS2017 (Training)", color="#3498db", edgecolor="black", linewidth=0.5)
    b2 = ax.bar(x+w/2, v2018, w, label="CSE-CIC-IDS2018 (Cross)", color="#e74c3c", edgecolor="black", linewidth=0.5)
    for b, v in zip(b1, v2017):
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.5, f"{v:.1f}", ha="center", fontsize=8, color="#2c3e50")
    for b, v in zip(b2, v2018):
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.5, f"{v:.1f}", ha="center", fontsize=8, color="#c0392b")
    ax.set_ylabel("Score (%)")
    ax.set_title("Figure 4.15: Cross-Dataset Generalization Comparison")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.legend()
    ax.set_ylim(0, 110)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "cross_dataset.png"), dpi=200)
    plt.close()

# ── 5. Dataset Class Distribution ──
def chart_class_distribution():
    labels = ["BENIGN", "DoS Hulk", "PortScan", "DDoS", "DoS GoldenEye",
              "FTP-Patator", "SSH-Patator", "DoS Slowhttptest", "DoS Slowloris",
              "Bot", "Web Brute Force", "Web XSS", "Infiltration", "SQL Injection", "Heartbleed"]
    counts = [2271320, 231073, 158930, 128027, 10293, 7938, 5897, 5499, 5796,
              1966, 1507, 652, 36, 21, 11]
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
    bars = ax.barh(labels[::-1], counts[::-1], color=colors[::-1], edgecolor="black", linewidth=0.3)
    ax.set_xlabel("Number of Flows")
    ax.set_title("Figure 4.1: CIC-IDS2017 Dataset Class Distribution")
    ax.set_xscale("log")
    for b, v in zip(bars, counts[::-1]):
        ax.text(b.get_width()*1.1, b.get_y()+b.get_height()/2, f"{v:,}", va="center", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "class_distribution.png"), dpi=200)
    plt.close()

# ── 6. Feature Importance (Top 10) ──
def chart_feature_importance():
    features = ["Destination Port", "Init_Win_bytes_bwd", "Fwd Pkt Len Max",
                "Bwd Pkt Len Max", "Avg Bwd Seg Size", "Fwd Pkt Len Mean",
                "Init_Win_bytes_fwd", "Flow IAT Mean", "Bwd Pkt Len Mean", "Total Len Bwd Pkts"]
    importance = [0.142, 0.089, 0.076, 0.063, 0.055, 0.048, 0.044, 0.039, 0.035, 0.031]
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(features)))[::-1]
    bars = ax.barh(features[::-1], importance[::-1], color=colors, edgecolor="black", linewidth=0.3)
    ax.set_xlabel("Importance Score")
    ax.set_title("Figure 4.8: Random Forest Top-10 Feature Importance")
    for b, v in zip(bars, importance[::-1]):
        ax.text(b.get_width()+0.002, b.get_y()+b.get_height()/2, f"{v:.3f}", va="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "feature_importance.png"), dpi=200)
    plt.close()

# ── 7. Pipeline Architecture Diagram ──
def chart_pipeline_arch():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    # Input
    ax.add_patch(mpatches.FancyBboxPatch((0.5, 5.5), 2, 1, boxstyle="round,pad=0.1", facecolor="#ecf0f1", edgecolor="#2c3e50", linewidth=1.5))
    ax.text(1.5, 6.0, "Network\nTraffic\n(78 features)", ha="center", va="center", fontsize=9, fontweight="bold")
    # Arrow
    ax.annotate("", xy=(3, 6), xytext=(2.5, 6), arrowprops=dict(arrowstyle="->", lw=2))
    # Models
    model_data = [
        (3.2, "Pass 1\nIsolation Forest\n10% weight", "#e74c3c"),
        (4.9, "Pass 2\nLSTM+Attention\n25% weight", "#f39c12"),
        (6.6, "Pass 3\nGNN (GAT)\n30% weight", "#2ecc71"),
        (8.3, "Pass 4\nRandom Forest\n35% weight", "#3498db"),
    ]
    for x, label, color in model_data:
        ax.add_patch(mpatches.FancyBboxPatch((x-0.7, 5.2), 1.4, 1.6, boxstyle="round,pad=0.1", facecolor=color, edgecolor="#2c3e50", linewidth=1.5, alpha=0.85))
        ax.text(x, 6.0, label, ha="center", va="center", fontsize=8, fontweight="bold", color="white")
    # Arrows down
    for x, _, _ in model_data:
        ax.annotate("", xy=(x, 4.6), xytext=(x, 5.2), arrowprops=dict(arrowstyle="->", lw=1.5))
    # Aggregation
    ax.add_patch(mpatches.FancyBboxPatch((3, 3.5), 5, 1, boxstyle="round,pad=0.15", facecolor="#8e44ad", edgecolor="#2c3e50", linewidth=2, alpha=0.9))
    ax.text(5.5, 4.0, "Weighted Score Aggregation\n0.10×IF + 0.25×LSTM + 0.30×GNN + 0.35×RF", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    # Arrow down
    ax.annotate("", xy=(5.5, 2.8), xytext=(5.5, 3.5), arrowprops=dict(arrowstyle="->", lw=2))
    # Decision
    ax.add_patch(mpatches.FancyBboxPatch((3.5, 1.8), 4, 1, boxstyle="round,pad=0.15", facecolor="#27ae60", edgecolor="#2c3e50", linewidth=2))
    ax.text(5.5, 2.3, "Score ≥ 0.5 → ATTACK DETECTED\n99.74% Accuracy | 0.14% FPR | 0.9999 AUC", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    # Title
    ax.text(5, 0.8, "Figure 3.2: RINADS Multi-Pass Detection Pipeline Architecture", ha="center", fontsize=11, fontstyle="italic")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "pipeline_architecture.png"), dpi=200)
    plt.close()

# ── 8. Data Pipeline Flowchart ──
def chart_data_pipeline():
    fig, ax = plt.subplots(figsize=(6, 9))
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 10)
    ax.axis("off")
    steps = [
        (9.2, "Load 8 CSV Files\n(~2.83M rows)", "#3498db"),
        (7.8, "Strip Column\nWhitespace", "#2ecc71"),
        (6.4, "Remove NaN Rows\n(~1,358 removed)", "#e67e22"),
        (5.0, "Remove Infinity\n(~288 removed)", "#e67e22"),
        (3.6, "Label Encoding\n(15 classes → integers)", "#9b59b6"),
        (2.2, "MinMax Normalize\n(to [0,1] range)", "#1abc9c"),
        (0.8, "Stratified Split\n70% / 15% / 15%", "#e74c3c"),
    ]
    for y, label, color in steps:
        ax.add_patch(mpatches.FancyBboxPatch((1.5, y-0.5), 3, 1, boxstyle="round,pad=0.1", facecolor=color, edgecolor="#2c3e50", linewidth=1.2, alpha=0.85))
        ax.text(3, y, label, ha="center", va="center", fontsize=9, fontweight="bold", color="white")
    for i in range(len(steps)-1):
        ax.annotate("", xy=(3, steps[i+1][0]+0.5), xytext=(3, steps[i][0]-0.5), arrowprops=dict(arrowstyle="->", lw=1.5, color="#2c3e50"))
    ax.text(3, 0.1, "Figure 3.3: Data Preprocessing Pipeline Flowchart", ha="center", fontsize=10, fontstyle="italic")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "data_pipeline.png"), dpi=200)
    plt.close()

# ── 9. Confusion Matrix ──
def chart_confusion_matrix():
    fig, ax = plt.subplots(figsize=(6, 5))
    cm = np.array([[41488, 57], [73, 8382]])
    im = ax.imshow(cm, cmap="Blues", aspect="auto")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["Predicted\nNormal", "Predicted\nAttack"])
    ax.set_yticklabels(["Actual\nNormal", "Actual\nAttack"])
    for i in range(2):
        for j in range(2):
            color = "white" if cm[i, j] > 20000 else "black"
            ax.text(j, i, f"{cm[i,j]:,}", ha="center", va="center", fontsize=14, fontweight="bold", color=color)
    ax.set_title("Figure 4.12: Pipeline Confusion Matrix (50,000 Test Flows)")
    plt.colorbar(im, ax=ax, shrink=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "confusion_matrix.png"), dpi=200)
    plt.close()

# ── 10. System Architecture ──
def chart_system_arch():
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    # Live Capture
    ax.add_patch(mpatches.FancyBboxPatch((0.3, 5.5), 2.2, 1.8, boxstyle="round,pad=0.1", facecolor="#1abc9c", edgecolor="#2c3e50", linewidth=1.5, alpha=0.85))
    ax.text(1.4, 6.4, "Live Capture\nEngine\n(Scapy)", ha="center", va="center", fontsize=9, fontweight="bold", color="white")
    # API
    ax.add_patch(mpatches.FancyBboxPatch((3.5, 4.5), 3, 2, boxstyle="round,pad=0.15", facecolor="#2c3e50", edgecolor="#2c3e50", linewidth=2))
    ax.text(5, 5.5, "FastAPI Backend\n12 REST Endpoints\nPort 8000", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    # Pipeline
    ax.add_patch(mpatches.FancyBboxPatch((3.5, 1.5), 3, 2.5, boxstyle="round,pad=0.15", facecolor="#8e44ad", edgecolor="#2c3e50", linewidth=2, alpha=0.9))
    ax.text(5, 2.75, "RINADS Pipeline\nIF + LSTM + GNN + RF\n99.74% Accuracy", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    # Dashboard
    ax.add_patch(mpatches.FancyBboxPatch((7.5, 5.5), 2.2, 1.8, boxstyle="round,pad=0.1", facecolor="#3498db", edgecolor="#2c3e50", linewidth=1.5, alpha=0.85))
    ax.text(8.6, 6.4, "React 19\nDashboard\n7 Views", ha="center", va="center", fontsize=9, fontweight="bold", color="white")
    # Arrows
    ax.annotate("", xy=(3.5, 5.5), xytext=(2.5, 6.0), arrowprops=dict(arrowstyle="->", lw=2, color="#e74c3c"))
    ax.text(2.8, 5.9, "POST\n/detect", fontsize=7, color="#e74c3c")
    ax.annotate("", xy=(7.5, 6.0), xytext=(6.5, 5.5), arrowprops=dict(arrowstyle="<->", lw=2, color="#3498db"))
    ax.text(7.0, 5.9, "HTTP\nJSON", fontsize=7, color="#3498db")
    ax.annotate("", xy=(5, 4.0), xytext=(5, 4.5), arrowprops=dict(arrowstyle="<->", lw=2, color="#8e44ad"))
    ax.text(3, 0.5, "Figure 3.1: RINADS Full System Architecture", ha="left", fontsize=11, fontstyle="italic")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "system_architecture.png"), dpi=200)
    plt.close()

# ── 11. Gantt Chart ──
def chart_gantt():
    phases = [
        ("Week 1-2: Data Pipeline", 0, 2, "#3498db"),
        ("Week 3-4: IF + RF Training", 2, 2, "#e74c3c"),
        ("Week 5-6: LSTM Training", 4, 2, "#f39c12"),
        ("Week 7-8: GNN Training", 6, 2, "#2ecc71"),
        ("Week 9-11: Pipeline + API", 8, 3, "#8e44ad"),
        ("Week 12-14: React Dashboard", 11, 3, "#1abc9c"),
        ("Week 15-16: Demo + Docs", 14, 2, "#e67e22"),
    ]
    fig, ax = plt.subplots(figsize=(10, 4))
    for i, (label, start, dur, color) in enumerate(phases):
        ax.barh(i, dur, left=start, height=0.6, color=color, edgecolor="black", linewidth=0.5, alpha=0.85)
        ax.text(start+dur/2, i, label, ha="center", va="center", fontsize=8, fontweight="bold", color="white")
    ax.set_xlabel("Week")
    ax.set_yticks([])
    ax.set_xticks(range(0, 17))
    ax.set_title("Figure 1.2: RINADS Project Gantt Chart (16 Weeks)")
    ax.grid(axis="x", alpha=0.3)
    ax.invert_yaxis()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "gantt_chart.png"), dpi=200)
    plt.close()

# ── RUN ALL ──
if __name__ == "__main__":
    print("Generating charts...")
    chart_model_comparison()
    print("  [1/11] Model accuracy comparison")
    chart_weights()
    print("  [2/11] Weight distribution")
    chart_fpr()
    print("  [3/11] FPR comparison")
    chart_cross_dataset()
    print("  [4/11] Cross-dataset comparison")
    chart_class_distribution()
    print("  [5/11] Class distribution")
    chart_feature_importance()
    print("  [6/11] Feature importance")
    chart_pipeline_arch()
    print("  [7/11] Pipeline architecture")
    chart_data_pipeline()
    print("  [8/11] Data pipeline flowchart")
    chart_confusion_matrix()
    print("  [9/11] Confusion matrix")
    chart_system_arch()
    print("  [10/11] System architecture")
    chart_gantt()
    print("  [11/11] Gantt chart")
    print(f"\nAll 11 charts saved to: {OUT}")
