"""
RINADS — Cross-Dataset Test #2: UNSW-NB15
==========================================
Tests CIC-IDS2017-trained models on UNSW-NB15 (CICFlowMeter-processed).

This is a DIFFERENT dataset from a DIFFERENT institution — proving
true generalization across data distributions.

USAGE:
    d:\\RINADS\\venv\\Scripts\\python.exe pipeline/test_unsw.py

OUTPUT:
    pipeline/results/unsw_results.json
    pipeline/results/unsw_results.png
    pipeline/results/unsw_comparison.json
"""

import os, sys, io, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score, roc_curve,
)

sys.path.insert(0, r"d:\RINADS")
from pipeline.detection_pipeline import RINADSPipeline

# ============================================================
BASE_DIR = r"d:\RINADS"
UNSW_CSV = os.path.join(BASE_DIR, "extradataset", "CIC-UNSW", "CICFlowMeter_out.csv")
RESULTS_DIR = os.path.join(BASE_DIR, "pipeline", "results")
STATS_PATH = os.path.join(BASE_DIR, "data", "processed", "feature_stats.json")
os.makedirs(RESULTS_DIR, exist_ok=True)

with open(STATS_PATH, "r") as f:
    stats = json.load(f)
FEATURE_COLUMNS = stats["feature_columns"]
MIN_VALUES = stats["min_values"]
MAX_VALUES = stats["max_values"]

# UNSW CICFlowMeter column names → CIC-IDS2017 column names
# These are almost identical since both used CICFlowMeter, with minor naming diffs
UNSW_TO_2017 = {
    "Dst Port": "Destination Port",
    "Flow Duration": "Flow Duration",
    "Total Fwd Packet": "Total Fwd Packets",
    "Total Bwd packets": "Total Backward Packets",
    "Total Length of Fwd Packet": "Total Length of Fwd Packets",
    "Total Length of Bwd Packet": "Total Length of Bwd Packets",
    "Fwd Packet Length Max": "Fwd Packet Length Max",
    "Fwd Packet Length Min": "Fwd Packet Length Min",
    "Fwd Packet Length Mean": "Fwd Packet Length Mean",
    "Fwd Packet Length Std": "Fwd Packet Length Std",
    "Bwd Packet Length Max": "Bwd Packet Length Max",
    "Bwd Packet Length Min": "Bwd Packet Length Min",
    "Bwd Packet Length Mean": "Bwd Packet Length Mean",
    "Bwd Packet Length Std": "Bwd Packet Length Std",
    "Flow Bytes/s": "Flow Bytes/s",
    "Flow Packets/s": "Flow Packets/s",
    "Flow IAT Mean": "Flow IAT Mean",
    "Flow IAT Std": "Flow IAT Std",
    "Flow IAT Max": "Flow IAT Max",
    "Flow IAT Min": "Flow IAT Min",
    "Fwd IAT Total": "Fwd IAT Total",
    "Fwd IAT Mean": "Fwd IAT Mean",
    "Fwd IAT Std": "Fwd IAT Std",
    "Fwd IAT Max": "Fwd IAT Max",
    "Fwd IAT Min": "Fwd IAT Min",
    "Bwd IAT Total": "Bwd IAT Total",
    "Bwd IAT Mean": "Bwd IAT Mean",
    "Bwd IAT Std": "Bwd IAT Std",
    "Bwd IAT Max": "Bwd IAT Max",
    "Bwd IAT Min": "Bwd IAT Min",
    "Fwd PSH Flags": "Fwd PSH Flags",
    "Bwd PSH Flags": "Bwd PSH Flags",
    "Fwd URG Flags": "Fwd URG Flags",
    "Bwd URG Flags": "Bwd URG Flags",
    "Fwd Header Length": "Fwd Header Length",
    "Bwd Header Length": "Bwd Header Length",
    "Fwd Packets/s": "Fwd Packets/s",
    "Bwd Packets/s": "Bwd Packets/s",
    "Packet Length Min": "Min Packet Length",
    "Packet Length Max": "Max Packet Length",
    "Packet Length Mean": "Packet Length Mean",
    "Packet Length Std": "Packet Length Std",
    "Packet Length Variance": "Packet Length Variance",
    "FIN Flag Count": "FIN Flag Count",
    "SYN Flag Count": "SYN Flag Count",
    "RST Flag Count": "RST Flag Count",
    "PSH Flag Count": "PSH Flag Count",
    "ACK Flag Count": "ACK Flag Count",
    "URG Flag Count": "URG Flag Count",
    "CWR Flag Count": "CWE Flag Count",  # CWR vs CWE naming diff
    "ECE Flag Count": "ECE Flag Count",
    "Down/Up Ratio": "Down/Up Ratio",
    "Average Packet Size": "Average Packet Size",
    "Fwd Segment Size Avg": "Avg Fwd Segment Size",
    "Bwd Segment Size Avg": "Avg Bwd Segment Size",
    "Fwd Bytes/Bulk Avg": "Fwd Avg Bytes/Bulk",
    "Fwd Packet/Bulk Avg": "Fwd Avg Packets/Bulk",
    "Fwd Bulk Rate Avg": "Fwd Avg Bulk Rate",
    "Bwd Bytes/Bulk Avg": "Bwd Avg Bytes/Bulk",
    "Bwd Packet/Bulk Avg": "Bwd Avg Packets/Bulk",
    "Bwd Bulk Rate Avg": "Bwd Avg Bulk Rate",
    "Subflow Fwd Packets": "Subflow Fwd Packets",
    "Subflow Fwd Bytes": "Subflow Fwd Bytes",
    "Subflow Bwd Packets": "Subflow Bwd Packets",
    "Subflow Bwd Bytes": "Subflow Bwd Bytes",
    "FWD Init Win Bytes": "Init_Win_bytes_forward",
    "Bwd Init Win Bytes": "Init_Win_bytes_backward",
    "Fwd Act Data Pkts": "act_data_pkt_fwd",
    "Fwd Seg Size Min": "min_seg_size_forward",
    "Active Mean": "Active Mean",
    "Active Std": "Active Std",
    "Active Max": "Active Max",
    "Active Min": "Active Min",
    "Idle Mean": "Idle Mean",
    "Idle Std": "Idle Std",
    "Idle Max": "Idle Max",
    "Idle Min": "Idle Min",
}

# Reverse: 2017 target → UNSW source
MAP_2017_TO_UNSW = {v: k for k, v in UNSW_TO_2017.items()}
# Also handle Fwd Header Length.1 → same as Fwd Header Length in UNSW
MAP_2017_TO_UNSW["Fwd Header Length.1"] = "Fwd Header Length"


def main():
    print("=" * 65)
    print("  RINADS — CROSS-DATASET TEST #2: UNSW-NB15")
    print("  Trained on CIC-IDS2017 → Testing on UNSW-NB15")
    print("=" * 65)
    start_time = time.time()

    # ── Load CSV with sampling (1.9GB file) ──
    print(f"\n[DATA] Loading UNSW-NB15 CICFlowMeter data...")
    print(f"  File: {UNSW_CSV} ({os.path.getsize(UNSW_CSV) / 1e9:.1f} GB)")

    # Read in chunks and sample
    chunk_size = 100000
    sampled_chunks = []
    total_rows = 0
    rng = np.random.RandomState(42)

    for chunk in pd.read_csv(UNSW_CSV, chunksize=chunk_size, engine="c",
                              low_memory=False, on_bad_lines="skip"):
        chunk.columns = chunk.columns.str.strip()
        total_rows += len(chunk)
        # Sample ~10% of each chunk
        sample_n = min(5000, len(chunk))
        sampled_chunks.append(chunk.sample(n=sample_n, random_state=rng))
        print(f"    Chunk: {total_rows:,} rows processed...", end="\r")
        # Cap at 50K sampled rows
        total_sampled = sum(len(c) for c in sampled_chunks)
        if total_sampled >= 50000:
            break

    print(f"\n  Total rows scanned: {total_rows:,}")

    df = pd.concat(sampled_chunks, ignore_index=True)
    # Final cap
    if len(df) > 50000:
        df = df.sample(n=50000, random_state=42)
    print(f"  Sampled: {len(df):,} rows for pipeline evaluation")

    # ── Labels ──
    label_col = "Label"
    df[label_col] = df[label_col].astype(str).str.strip()

    print(f"\n  Label distribution:")
    label_dist = df[label_col].value_counts()
    for lab, cnt in label_dist.items():
        print(f"    {lab}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

    benign_variants = ["Benign", "benign", "BENIGN", "Normal", "normal"]
    df["is_attack"] = (~df[label_col].isin(benign_variants)).astype(int)
    df["original_label"] = df[label_col]

    n_attack = df["is_attack"].sum()
    n_normal = (df["is_attack"] == 0).sum()
    print(f"\n  Binary: {n_attack:,} attacks / {n_normal:,} normal")

    # ── Feature mapping ──
    print(f"\n[DATA] Mapping UNSW features → CIC-IDS2017 format...")
    available = {c.strip().lower(): c for c in df.columns}

    col_map = {}
    for target in FEATURE_COLUMNS:
        unsw_name = MAP_2017_TO_UNSW.get(target)
        if unsw_name and unsw_name.strip().lower() in available:
            col_map[target] = available[unsw_name.strip().lower()]
        elif target.strip().lower() in available:
            col_map[target] = available[target.strip().lower()]
        else:
            col_map[target] = None

    mapped = sum(1 for v in col_map.values() if v is not None)
    missing = [k for k, v in col_map.items() if v is None]
    print(f"  Mapped: {mapped}/{len(FEATURE_COLUMNS)} features")
    if missing:
        print(f"  Missing ({len(missing)}): {missing}")

    # ── Build feature matrix ──
    X = np.zeros((len(df), len(FEATURE_COLUMNS)), dtype=np.float64)
    for i, feat in enumerate(FEATURE_COLUMNS):
        src = col_map[feat]
        if src and src in df.columns:
            X[:, i] = pd.to_numeric(df[src], errors="coerce").fillna(0).values

    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    # ── Normalize with CIC-IDS2017 stats ──
    print("[DATA] Normalizing with CIC-IDS2017 training statistics...")
    for i, feat in enumerate(FEATURE_COLUMNS):
        mn = MIN_VALUES.get(feat, 0)
        mx = MAX_VALUES.get(feat, 1)
        rng_val = mx - mn
        if rng_val != 0:
            X[:, i] = (X[:, i] - mn) / rng_val
        else:
            X[:, i] = 0
    X = np.clip(X, 0, 1)

    y = df["is_attack"].values
    attack_types = df["original_label"].values

    print(f"\n  Final: {len(X):,} flows, {X.shape[1]} features")
    print(f"  Attack ratio: {y.mean()*100:.1f}%")

    # ── Load pipeline ──
    pipeline = RINADSPipeline()
    pipeline.load_models()

    # ── Run ──
    print(f"\n[PIPELINE] Running 4-pass detection on UNSW-NB15 data...")
    results = pipeline.predict(X)
    y_pred = results["is_attack"]
    y_scores = results["final_scores"]

    # ── Metrics ──
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred, zero_division=0)
    rec = recall_score(y, y_pred, zero_division=0)
    f1 = f1_score(y, y_pred, zero_division=0)
    try:
        auc = roc_auc_score(y, y_scores)
    except:
        auc = 0.0

    cm = confusion_matrix(y, y_pred)
    if cm.shape == (2, 2):
        tn, fp, fn, tp = cm.ravel()
    else:
        tn = fp = fn = tp = 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0

    metrics = {
        "dataset": "UNSW-NB15",
        "total_flows": int(len(X)),
        "attack_flows": int(y.sum()),
        "normal_flows": int((y == 0).sum()),
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(auc, 4),
        "false_positive_rate": round(fpr, 4),
        "true_positives": int(tp),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
    }

    # Per-model accuracy
    per_model = {}
    for name, scores in results["per_model_scores"].items():
        preds = (scores >= 0.5).astype(int)
        per_model[name] = round(accuracy_score(y, preds) * 100, 2)
    metrics["per_model_accuracy"] = per_model

    # Per attack type
    attack_breakdown = {}
    for at in sorted(set(attack_types[y == 1])):
        mask = attack_types == at
        total = int(mask.sum())
        detected = int(y_pred[mask].sum())
        if total >= 3:
            attack_breakdown[at] = {
                "total": total,
                "detected": detected,
                "detection_rate": round(detected / total * 100, 1) if total > 0 else 0
            }
    metrics["attack_type_breakdown"] = attack_breakdown

    # ── Print ──
    print(f"\n{'='*65}")
    print(f"  UNSW-NB15 CROSS-DATASET RESULTS")
    print(f"  Trained: CIC-IDS2017 | Tested: UNSW-NB15")
    print(f"{'='*65}")
    print(f"  Accuracy:  {acc*100:.2f}%")
    print(f"  Precision: {prec*100:.2f}%")
    print(f"  Recall:    {rec*100:.2f}%")
    print(f"  F1:        {f1:.4f}")
    print(f"  ROC-AUC:   {auc:.4f}")
    print(f"  FPR:       {fpr*100:.2f}%")
    print(f"\n  Confusion Matrix:")
    print(f"                    Predicted Normal  Predicted Attack")
    print(f"  Actual Normal     {tn:>14,}  {fp:>16,}")
    print(f"  Actual Attack     {fn:>14,}  {tp:>16,}")

    print(f"\n  Per-model accuracy:")
    for name, a in per_model.items():
        print(f"    {name:<20}: {a:.1f}%")

    print(f"\n  Per attack type:")
    for at, info in sorted(attack_breakdown.items(), key=lambda x: x[1]["detection_rate"], reverse=True):
        print(f"    {at:<20}: {info['detected']}/{info['total']} ({info['detection_rate']:.0f}%)")

    # ── Comparison ──
    m2017 = {"accuracy": 0.9974, "precision": 0.9932, "recall": 0.9914,
             "f1_score": 0.9923, "roc_auc": 0.9999, "false_positive_rate": 0.0014}
    m2018 = {"accuracy": 0.775, "precision": 0.9609, "recall": 0.1431,
             "f1_score": 0.2492, "roc_auc": 0.7786}

    comparison = {
        "trained_on": "CIC-IDS2017",
        "datasets": {
            "CIC-IDS2017": m2017,
            "CSE-CIC-IDS2018": m2018,
            "UNSW-NB15": {
                "accuracy": metrics["accuracy"],
                "precision": metrics["precision"],
                "recall": metrics["recall"],
                "f1_score": metrics["f1_score"],
                "roc_auc": metrics["roc_auc"],
                "false_positive_rate": metrics["false_positive_rate"],
            }
        },
        "unsw_details": metrics,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    print(f"\n{'='*65}")
    print(f"  3-DATASET COMPARISON")
    print(f"{'='*65}")
    print(f"  {'Metric':<12} {'2017(Train)':<14} {'2018(Cross)':<14} {'UNSW(Cross)':<14}")
    print(f"  {'-'*54}")
    print(f"  {'Accuracy':<12} {m2017['accuracy']*100:<13.2f}% {m2018['accuracy']*100:<13.2f}% {acc*100:<13.2f}%")
    print(f"  {'Precision':<12} {m2017['precision']*100:<13.2f}% {m2018['precision']*100:<13.2f}% {prec*100:<13.2f}%")
    print(f"  {'Recall':<12} {m2017['recall']*100:<13.2f}% {m2018['recall']*100:<13.2f}% {rec*100:<13.2f}%")
    print(f"  {'F1':<12} {m2017['f1_score']:<13.4f}  {m2018['f1_score']:<13.4f}  {f1:<13.4f}")
    print(f"  {'ROC-AUC':<12} {m2017['roc_auc']:<13.4f}  {m2018['roc_auc']:<13.4f}  {auc:<13.4f}")

    # ── Save ──
    with open(os.path.join(RESULTS_DIR, "unsw_results.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    with open(os.path.join(RESULTS_DIR, "unsw_comparison.json"), "w") as f:
        json.dump(comparison, f, indent=2)
    print(f"\n  Saved: unsw_results.json, unsw_comparison.json")

    # ── Visualization ──
    print("\n[VIZ] Creating UNSW + 3-dataset comparison charts...")
    fig, axes = plt.subplots(2, 3, figsize=(20, 12))
    fig.suptitle("RINADS — 3-Dataset Comparison: CIC-IDS2017 → CIC-IDS2018 → UNSW-NB15",
                 fontsize=14, fontweight="bold", y=0.98)

    # 1. ROC Curves
    for name, scores in results["per_model_scores"].items():
        try:
            fpr_c, tpr_c, _ = roc_curve(y, scores)
            auc_val = roc_auc_score(y, scores)
            lm = {"isolation_forest": "IF", "lstm": "LSTM", "gnn": "GNN", "random_forest": "RF"}
            axes[0, 0].plot(fpr_c, tpr_c, lw=1.5, alpha=0.7, label=f"{lm[name]} (AUC={auc_val:.3f})")
        except:
            pass
    fpr_c, tpr_c, _ = roc_curve(y, y_scores)
    axes[0, 0].plot(fpr_c, tpr_c, "k-", lw=2.5, label=f"Pipeline (AUC={auc:.3f})")
    axes[0, 0].plot([0, 1], [0, 1], "k--", lw=0.5)
    axes[0, 0].set_xlabel("FPR"); axes[0, 0].set_ylabel("TPR")
    axes[0, 0].set_title("ROC Curves on UNSW-NB15"); axes[0, 0].legend(fontsize=8)
    axes[0, 0].grid(True, alpha=0.3)

    # 2. Confusion Matrix
    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[0, 1],
                xticklabels=["Normal", "Attack"], yticklabels=["Normal", "Attack"])
    axes[0, 1].set_xlabel("Predicted"); axes[0, 1].set_ylabel("Actual")
    axes[0, 1].set_title("Confusion Matrix (UNSW-NB15)")

    # 3. 3-Dataset Comparison
    metrics_names = ["Accuracy", "Precision", "Recall", "F1", "AUC"]
    v2017 = [99.74, 99.32, 99.14, 99.23, 99.99]
    v2018 = [77.5, 96.09, 14.31, 24.92, 77.86]
    vunsw = [acc*100, prec*100, rec*100, f1*100, auc*100]
    x = np.arange(len(metrics_names))
    w = 0.25
    axes[0, 2].bar(x - w, v2017, w, label="CIC-IDS2017", color="#3b82f6", alpha=0.85)
    axes[0, 2].bar(x, v2018, w, label="CIC-IDS2018", color="#ef4444", alpha=0.85)
    axes[0, 2].bar(x + w, vunsw, w, label="UNSW-NB15", color="#10b981", alpha=0.85)
    axes[0, 2].set_ylabel("Score (%)"); axes[0, 2].set_title("3-Dataset Comparison")
    axes[0, 2].set_xticks(x); axes[0, 2].set_xticklabels(metrics_names)
    axes[0, 2].legend(fontsize=8); axes[0, 2].grid(True, alpha=0.3, axis="y")
    axes[0, 2].set_ylim(0, 102)

    # 4. Per-model accuracy
    model_names = list(per_model.keys()) + ["Pipeline"]
    model_vals = list(per_model.values()) + [acc * 100]
    colors = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6", "#8b5cf6"]
    bars = axes[1, 0].bar([n[:6] for n in model_names], model_vals, color=colors[:len(model_vals)])
    for bar, val in zip(bars, model_vals):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                        f"{val:.1f}%", ha="center", fontsize=9, fontweight="bold")
    axes[1, 0].set_ylabel("Accuracy (%)"); axes[1, 0].set_title("Per-Model on UNSW-NB15")
    axes[1, 0].set_ylim(0, 105); axes[1, 0].grid(True, alpha=0.3, axis="y")

    # 5. Attack type detection
    if attack_breakdown:
        sorted_attacks = sorted(attack_breakdown.items(), key=lambda x: x[1]["detection_rate"], reverse=True)
        atk_names = [a[0][:15] for a in sorted_attacks]
        atk_rates = [a[1]["detection_rate"] for a in sorted_attacks]
        bars = axes[1, 1].barh(atk_names, atk_rates, color="#ef4444", alpha=0.8)
        for bar, a in zip(bars, sorted_attacks):
            axes[1, 1].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                            f"{a[1]['detection_rate']:.0f}% ({a[1]['total']:,})", va="center", fontsize=8)
        axes[1, 1].set_xlabel("Detection Rate (%)"); axes[1, 1].set_title("Per-Attack Detection (UNSW)")
        axes[1, 1].set_xlim(0, 110); axes[1, 1].invert_yaxis()

    # 6. Score distribution
    axes[1, 2].hist(y_scores[y == 0], bins=50, alpha=0.6, color="#10b981", label="Normal", density=True)
    axes[1, 2].hist(y_scores[y == 1], bins=50, alpha=0.6, color="#ef4444", label="Attack", density=True)
    axes[1, 2].axvline(x=0.5, color="white", linestyle="--", linewidth=1.5, label="Threshold")
    axes[1, 2].set_xlabel("Pipeline Score"); axes[1, 2].set_ylabel("Density")
    axes[1, 2].set_title("Score Distribution (UNSW)"); axes[1, 2].legend(fontsize=8)
    axes[1, 2].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "unsw_results.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: unsw_results.png")

    elapsed = time.time() - start_time
    print(f"\n  Total time: {elapsed:.1f}s ({elapsed/60:.1f} min)")
    print(f"{'='*65}")
    print(f"\n✅ UNSW-NB15 cross-dataset test complete!")


if __name__ == "__main__":
    main()
