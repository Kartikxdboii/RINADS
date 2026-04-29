"""
RINADS — Cross-Dataset Generalization Test
============================================
Tests trained CIC-IDS2017 models on CSE-CIC-IDS2018 data.

This proves the pipeline GENERALIZES beyond its training data — 
critical for academic defense and real-world value.

Both datasets use CICFlowMeter features (same 78 columns), so
the pipeline works with minimal adaptation.

USAGE:
    python pipeline/test_cross_dataset.py

OUTPUT:
    pipeline/results/cross_dataset_results.json   — metrics
    pipeline/results/cross_dataset_results.png    — visualizations
    pipeline/results/cross_dataset_comparison.json — side-by-side comparison
"""

import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import json
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score, roc_curve,
    classification_report,
)

# Import the pipeline
sys.path.insert(0, r"d:\RINADS")
from pipeline.detection_pipeline import RINADSPipeline, evaluate_pipeline

# ============================================================
# PATHS
# ============================================================
BASE_DIR = r"d:\RINADS"
DATASET_DIR = os.path.join(BASE_DIR, "extradataset", "CSE-CIC-IDS2018")
RESULTS_DIR = os.path.join(BASE_DIR, "pipeline", "results")
STATS_PATH = os.path.join(BASE_DIR, "data", "processed", "feature_stats.json")
os.makedirs(RESULTS_DIR, exist_ok=True)

# CIC-IDS2017 features (our training features)
with open(STATS_PATH, "r") as f:
    stats = json.load(f)
FEATURE_COLUMNS = stats["feature_columns"]  # 78 features
MIN_VALUES = stats["min_values"]
MAX_VALUES = stats["max_values"]


def find_csv_files(root_dir):
    """Recursively find all CSV files in the dataset directory."""
    csv_files = []
    for dirpath, _, filenames in os.walk(root_dir):
        for fn in filenames:
            if fn.lower().endswith(".csv"):
                full = os.path.join(dirpath, fn)
                csv_files.append(full)
    return sorted(csv_files)


def load_and_harmonize_2018(csv_files, max_rows_per_file=None):
    """
    Load CSE-CIC-IDS2018 CSVs and harmonize with CIC-IDS2017 features.
    
    Both datasets use CICFlowMeter, so column names are very similar
    with minor variations (spacing, capitalization).
    """
    print(f"\n[DATA] Found {len(csv_files)} CSV files:")
    for f in csv_files:
        size_mb = os.path.getsize(f) / (1024 * 1024)
        print(f"  • {os.path.basename(f)} ({size_mb:.1f} MB)")

    all_dfs = []
    
    for csv_path in csv_files:
        basename = os.path.basename(csv_path)
        print(f"\n  Loading: {basename}...", end=" ")
        
        try:
            df = pd.read_csv(csv_path, engine="c", on_bad_lines="skip",
                             low_memory=False, encoding="utf-8")
        except:
            try:
                df = pd.read_csv(csv_path, engine="c", on_bad_lines="skip",
                                 low_memory=False, encoding="latin-1")
            except Exception as e:
                print(f"SKIP ({e})")
                continue
        
        print(f"{len(df):,} rows, {len(df.columns)} cols")
        
        # Strip column whitespace
        df.columns = df.columns.str.strip()
        
        if max_rows_per_file and len(df) > max_rows_per_file:
            df = df.sample(n=max_rows_per_file, random_state=42)
            print(f"    → Sampled to {max_rows_per_file:,} rows")
        
        all_dfs.append(df)
    
    if not all_dfs:
        print("[ERROR] No CSV files loaded!")
        return None, None, None

    combined = pd.concat(all_dfs, ignore_index=True)
    print(f"\n[DATA] Combined: {len(combined):,} rows, {len(combined.columns)} columns")
    print(f"  Columns: {list(combined.columns[:10])}...")

    # ── Identify the label column ──
    label_col = None
    for candidate in ["Label", "label", "LABEL", "Attack", "attack_cat"]:
        if candidate in combined.columns:
            label_col = candidate
            break
    
    if label_col is None:
        print("[ERROR] Cannot find label column!")
        print(f"  Available columns: {list(combined.columns)}")
        return None, None, None
    
    print(f"\n[DATA] Label column: '{label_col}'")
    print(f"  Unique labels: {combined[label_col].nunique()}")
    print(f"  Distribution:")
    label_dist = combined[label_col].value_counts()
    for lab, cnt in label_dist.items():
        print(f"    {lab}: {cnt:,} ({cnt/len(combined)*100:.1f}%)")

    # ── Create binary label ──
    # Anything not BENIGN → attack
    benign_variants = ["benign", "normal", "BENIGN", "Benign", "Normal"]
    combined["is_attack"] = (~combined[label_col].astype(str).str.strip().isin(benign_variants)).astype(int)
    
    # Keep original label for attack type mapping
    combined["original_label"] = combined[label_col].astype(str).str.strip()
    
    print(f"\n  Binary split: {combined['is_attack'].sum():,} attacks / {(combined['is_attack']==0).sum():,} normal")

    # ── Map features to CIC-IDS2017 format ──
    # CIC-IDS2018 uses abbreviated CICFlowMeter column names.
    # Explicit mapping from 2017 full names → 2018 abbreviated names:
    EXPLICIT_MAP_2017_TO_2018 = {
        "Destination Port": "Dst Port",
        "Flow Duration": "Flow Duration",
        "Total Fwd Packets": "Tot Fwd Pkts",
        "Total Backward Packets": "Tot Bwd Pkts",
        "Total Length of Fwd Packets": "TotLen Fwd Pkts",
        "Total Length of Bwd Packets": "TotLen Bwd Pkts",
        "Fwd Packet Length Max": "Fwd Pkt Len Max",
        "Fwd Packet Length Min": "Fwd Pkt Len Min",
        "Fwd Packet Length Mean": "Fwd Pkt Len Mean",
        "Fwd Packet Length Std": "Fwd Pkt Len Std",
        "Bwd Packet Length Max": "Bwd Pkt Len Max",
        "Bwd Packet Length Min": "Bwd Pkt Len Min",
        "Bwd Packet Length Mean": "Bwd Pkt Len Mean",
        "Bwd Packet Length Std": "Bwd Pkt Len Std",
        "Flow Bytes/s": "Flow Byts/s",
        "Flow Packets/s": "Flow Pkts/s",
        "Flow IAT Mean": "Flow IAT Mean",
        "Flow IAT Std": "Flow IAT Std",
        "Flow IAT Max": "Flow IAT Max",
        "Flow IAT Min": "Flow IAT Min",
        "Fwd IAT Total": "Fwd IAT Tot",
        "Fwd IAT Mean": "Fwd IAT Mean",
        "Fwd IAT Std": "Fwd IAT Std",
        "Fwd IAT Max": "Fwd IAT Max",
        "Fwd IAT Min": "Fwd IAT Min",
        "Bwd IAT Total": "Bwd IAT Tot",
        "Bwd IAT Mean": "Bwd IAT Mean",
        "Bwd IAT Std": "Bwd IAT Std",
        "Bwd IAT Max": "Bwd IAT Max",
        "Bwd IAT Min": "Bwd IAT Min",
        "Fwd PSH Flags": "Fwd PSH Flags",
        "Bwd PSH Flags": "Bwd PSH Flags",
        "Fwd URG Flags": "Fwd URG Flags",
        "Bwd URG Flags": "Bwd URG Flags",
        "Fwd Header Length": "Fwd Header Len",
        "Bwd Header Length": "Bwd Header Len",
        "Fwd Packets/s": "Fwd Pkts/s",
        "Bwd Packets/s": "Bwd Pkts/s",
        "Min Packet Length": "Pkt Len Min",
        "Max Packet Length": "Pkt Len Max",
        "Packet Length Mean": "Pkt Len Mean",
        "Packet Length Std": "Pkt Len Std",
        "Packet Length Variance": "Pkt Len Var",
        "FIN Flag Count": "FIN Flag Cnt",
        "SYN Flag Count": "SYN Flag Cnt",
        "RST Flag Count": "RST Flag Cnt",
        "PSH Flag Count": "PSH Flag Cnt",
        "ACK Flag Count": "ACK Flag Cnt",
        "URG Flag Count": "URG Flag Cnt",
        "CWE Flag Count": "CWE Flag Count",
        "ECE Flag Count": "ECE Flag Cnt",
        "Down/Up Ratio": "Down/Up Ratio",
        "Average Packet Size": "Pkt Size Avg",
        "Avg Fwd Segment Size": "Fwd Seg Size Avg",
        "Avg Bwd Segment Size": "Bwd Seg Size Avg",
        "Fwd Header Length.1": "Fwd Header Len",  # same col in 2018
        "Fwd Avg Bytes/Bulk": "Fwd Byts/b Avg",
        "Fwd Avg Packets/Bulk": "Fwd Pkts/b Avg",
        "Fwd Avg Bulk Rate": "Fwd Blk Rate Avg",
        "Bwd Avg Bytes/Bulk": "Bwd Byts/b Avg",
        "Bwd Avg Packets/Bulk": "Bwd Pkts/b Avg",
        "Bwd Avg Bulk Rate": "Bwd Blk Rate Avg",
        "Subflow Fwd Packets": "Subflow Fwd Pkts",
        "Subflow Fwd Bytes": "Subflow Fwd Byts",
        "Subflow Bwd Packets": "Subflow Bwd Pkts",
        "Subflow Bwd Bytes": "Subflow Bwd Byts",
        "Init_Win_bytes_forward": "Init Fwd Win Byts",
        "Init_Win_bytes_backward": "Init Bwd Win Byts",
        "act_data_pkt_fwd": "Fwd Act Data Pkts",
        "min_seg_size_forward": "Fwd Seg Size Min",
        "Active Mean": "Active Mean",
        "Active Std": "Active Std",
        "Active Max": "Active Max",
        "Active Min": "Active Min",
        "Idle Mean": "Idle Mean",
        "Idle Std": "Idle Std",
        "Idle Max": "Idle Max",
        "Idle Min": "Idle Min",
    }

    # Build case-insensitive lookup of available 2018 columns
    available_cols = {c.strip().lower(): c for c in combined.columns}
    
    col_map = {}
    for target_col in FEATURE_COLUMNS:
        # First try explicit mapping
        mapped_name = EXPLICIT_MAP_2017_TO_2018.get(target_col)
        if mapped_name and mapped_name.strip().lower() in available_cols:
            col_map[target_col] = available_cols[mapped_name.strip().lower()]
            continue
        
        # Fallback: exact match by lowercase
        target_lower = target_col.strip().lower()
        if target_lower in available_cols:
            col_map[target_col] = available_cols[target_lower]
            continue
        
        col_map[target_col] = None

    mapped = sum(1 for v in col_map.values() if v is not None)
    missing_features = [k for k, v in col_map.items() if v is None]
    
    print(f"\n[DATA] Feature mapping: {mapped}/{len(FEATURE_COLUMNS)} features found")
    if missing_features:
        print(f"  Missing ({len(missing_features)}): {missing_features[:10]}{'...' if len(missing_features) > 10 else ''}")

    # ── Build feature matrix ──
    X = np.zeros((len(combined), len(FEATURE_COLUMNS)), dtype=np.float64)
    
    for i, feat in enumerate(FEATURE_COLUMNS):
        src_col = col_map[feat]
        if src_col is not None and src_col in combined.columns:
            col_data = pd.to_numeric(combined[src_col], errors="coerce").fillna(0)
            X[:, i] = col_data.values
        # Missing features remain 0

    # ── Clean ──
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    # ── Normalize using CIC-IDS2017 training stats ──
    print("[DATA] Normalizing with CIC-IDS2017 training statistics...")
    for i, feat in enumerate(FEATURE_COLUMNS):
        mn = MIN_VALUES.get(feat, 0)
        mx = MAX_VALUES.get(feat, 1)
        rng = mx - mn
        if rng != 0:
            X[:, i] = (X[:, i] - mn) / rng
        else:
            X[:, i] = 0
    
    # Clip to [0, 1] — out-of-distribution values get clamped
    X = np.clip(X, 0, 1)
    
    y = combined["is_attack"].values
    attack_types = combined["original_label"].values
    
    return X, y, attack_types


def create_cross_dataset_visualizations(y_true, y_scores, y_pred, per_model_scores, 
                                          metrics_2018, metrics_2017, attack_types):
    """Create comprehensive comparison visualizations."""
    fig, axes = plt.subplots(2, 3, figsize=(20, 12))
    fig.suptitle("RINADS — Cross-Dataset Generalization: CIC-IDS2017 → CSE-CIC-IDS2018", 
                 fontsize=14, fontweight="bold", y=0.98)

    # 1. ROC Curves (all models + pipeline)
    for name, scores in per_model_scores.items():
        try:
            fpr_c, tpr_c, _ = roc_curve(y_true, scores)
            auc_val = roc_auc_score(y_true, scores)
            label_map = {"isolation_forest": "IF", "lstm": "LSTM", "gnn": "GNN", "random_forest": "RF"}
            axes[0, 0].plot(fpr_c, tpr_c, lw=1.5, alpha=0.7,
                            label=f"{label_map[name]} (AUC={auc_val:.3f})")
        except:
            pass
    
    fpr_c, tpr_c, _ = roc_curve(y_true, y_scores)
    axes[0, 0].plot(fpr_c, tpr_c, "k-", lw=2.5,
                    label=f"Pipeline (AUC={metrics_2018['roc_auc']:.3f})")
    axes[0, 0].plot([0, 1], [0, 1], "k--", lw=0.5)
    axes[0, 0].set_xlabel("FPR"); axes[0, 0].set_ylabel("TPR")
    axes[0, 0].set_title("ROC Curves on CIC-IDS2018")
    axes[0, 0].legend(fontsize=8); axes[0, 0].grid(True, alpha=0.3)

    # 2. Confusion Matrix
    cm = confusion_matrix(y_true, y_pred)
    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[0, 1],
                xticklabels=["Normal", "Attack"], yticklabels=["Normal", "Attack"])
    axes[0, 1].set_xlabel("Predicted"); axes[0, 1].set_ylabel("Actual")
    axes[0, 1].set_title("Confusion Matrix (CIC-IDS2018)")

    # 3. Dataset Comparison — Same Model, Two Datasets
    comparison_metrics = ["Accuracy", "Precision", "Recall", "F1", "AUC"]
    vals_2017 = [99.74, 99.32, 99.14, 99.23, 99.99]
    vals_2018 = [
        metrics_2018["accuracy"] * 100,
        metrics_2018["precision"] * 100,
        metrics_2018["recall"] * 100,
        metrics_2018["f1_score"] * 100,
        metrics_2018["roc_auc"] * 100,
    ]
    
    x = np.arange(len(comparison_metrics))
    w = 0.35
    bars1 = axes[0, 2].bar(x - w/2, vals_2017, w, label="CIC-IDS2017 (Train)", color="#3b82f6", alpha=0.85)
    bars2 = axes[0, 2].bar(x + w/2, vals_2018, w, label="CSE-CIC-IDS2018 (Cross)", color="#ef4444", alpha=0.85)
    axes[0, 2].set_ylabel("Score (%)"); axes[0, 2].set_title("Cross-Dataset Comparison")
    axes[0, 2].set_xticks(x); axes[0, 2].set_xticklabels(comparison_metrics)
    axes[0, 2].legend(); axes[0, 2].grid(True, alpha=0.3, axis="y")
    axes[0, 2].set_ylim(max(0, min(min(vals_2017), min(vals_2018)) - 10), 102)
    
    for bar, val in zip(bars1, vals_2017):
        axes[0, 2].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                        f"{val:.1f}", ha="center", fontsize=7, fontweight="bold", color="#3b82f6")
    for bar, val in zip(bars2, vals_2018):
        axes[0, 2].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                        f"{val:.1f}", ha="center", fontsize=7, fontweight="bold", color="#ef4444")

    # 4. Per-model accuracy on 2018
    model_names = ["IF", "LSTM", "GNN", "RF"]
    model_scores = []
    for name, scores in per_model_scores.items():
        preds = (scores >= 0.5).astype(int)
        model_scores.append(accuracy_score(y_true, preds) * 100)
    model_scores.append(metrics_2018["accuracy"] * 100)
    model_names.append("Pipeline")
    colors = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6", "#8b5cf6"]
    bars = axes[1, 0].bar(model_names, model_scores, color=colors, edgecolor="white", linewidth=1.5)
    for bar, val in zip(bars, model_scores):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                        f"{val:.1f}%", ha="center", fontsize=9, fontweight="bold")
    axes[1, 0].set_ylabel("Accuracy (%)")
    axes[1, 0].set_title("Per-Model Accuracy on CIC-IDS2018")
    axes[1, 0].set_ylim(0, 105)
    axes[1, 0].grid(True, alpha=0.3, axis="y")

    # 5. Attack type detection breakdown
    unique_types = sorted(set(attack_types[y_true == 1]))[:15]
    type_metrics = []
    for at in unique_types:
        mask = attack_types == at
        if mask.sum() < 5: continue
        detected = y_pred[mask].sum()
        total = mask.sum()
        rate = detected / total * 100 if total > 0 else 0
        type_metrics.append({"type": at[:18], "rate": rate, "total": total})
    
    if type_metrics:
        type_metrics.sort(key=lambda x: x["rate"], reverse=True)
        types_to_show = type_metrics[:10]
        bars = axes[1, 1].barh(
            [t["type"] for t in types_to_show],
            [t["rate"] for t in types_to_show],
            color="#ef4444", alpha=0.8
        )
        for bar, t in zip(bars, types_to_show):
            axes[1, 1].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                            f"{t['rate']:.0f}% ({t['total']:,})", va="center", fontsize=8)
        axes[1, 1].set_xlabel("Detection Rate (%)")
        axes[1, 1].set_title("Per-Attack-Type Detection (2018)")
        axes[1, 1].set_xlim(0, 110)
        axes[1, 1].invert_yaxis()
    
    # 6. Score distribution
    axes[1, 2].hist(y_scores[y_true == 0], bins=50, alpha=0.6, color="#10b981", label="Normal", density=True)
    axes[1, 2].hist(y_scores[y_true == 1], bins=50, alpha=0.6, color="#ef4444", label="Attack", density=True)
    axes[1, 2].axvline(x=0.5, color="white", linestyle="--", linewidth=1.5, label="Threshold")
    axes[1, 2].set_xlabel("Pipeline Score")
    axes[1, 2].set_ylabel("Density")
    axes[1, 2].set_title("Score Distribution (2018)")
    axes[1, 2].legend(fontsize=8)
    axes[1, 2].grid(True, alpha=0.3)

    plt.tight_layout()
    save_path = os.path.join(RESULTS_DIR, "cross_dataset_results.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {save_path}")


def main():
    print("=" * 65)
    print("  RINADS — CROSS-DATASET GENERALIZATION TEST")
    print("  Trained on CIC-IDS2017 → Testing on CSE-CIC-IDS2018")
    print("=" * 65)
    start_time = time.time()

    # ── Find CSVs ──
    csv_files = find_csv_files(DATASET_DIR)
    if not csv_files:
        print(f"[ERROR] No CSV files found in {DATASET_DIR}")
        print("  Please extract CSE-CIC-IDS2018.zip first")
        sys.exit(1)

    # ── Load & harmonize ──
    # Sample 10K per file for reasonable CPU runtime
    X, y, attack_types = load_and_harmonize_2018(csv_files, max_rows_per_file=10000)
    
    if X is None:
        print("[ERROR] Failed to load dataset")
        sys.exit(1)

    # Cap total to 50K for CPU pipeline eval
    max_total = 50000
    if len(X) > max_total:
        idx = np.random.RandomState(42).choice(len(X), max_total, replace=False)
        X = X[idx]
        y = y[idx]
        attack_types = attack_types[idx]
        print(f"\n[DATA] Sampled to {max_total:,} total flows for pipeline evaluation")
    
    print(f"\n  Final dataset: {len(X):,} flows")
    print(f"  Attack ratio: {y.mean()*100:.1f}%")
    print(f"  Feature shape: {X.shape}")

    # ── Load pipeline ──
    pipeline = RINADSPipeline()
    pipeline.load_models()

    # ── Run pipeline ──
    print(f"\n[PIPELINE] Running 4-pass detection on CIC-IDS2018 data...")
    results = pipeline.predict(X)
    y_pred = results["is_attack"]
    y_scores = results["final_scores"]

    # ── Calculate metrics ──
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

    metrics_2018 = {
        "dataset": "CSE-CIC-IDS2018",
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

    # ── Per-model accuracy on 2018 ──
    per_model_accuracy = {}
    for name, scores in results["per_model_scores"].items():
        preds = (scores >= 0.5).astype(int)
        per_model_accuracy[name] = round(accuracy_score(y, preds) * 100, 2)
    metrics_2018["per_model_accuracy"] = per_model_accuracy

    # ── Per attack type breakdown ──
    attack_breakdown = {}
    unique_types = sorted(set(attack_types[y == 1]))
    for at in unique_types:
        mask = attack_types == at
        total = int(mask.sum())
        detected = int(y_pred[mask].sum())
        if total >= 3:
            attack_breakdown[at] = {
                "total": total,
                "detected": detected,
                "detection_rate": round(detected / total * 100, 1) if total > 0 else 0
            }
    metrics_2018["attack_type_breakdown"] = attack_breakdown

    # ── Print results ──
    print(f"\n{'='*65}")
    print(f"  CROSS-DATASET RESULTS")
    print(f"  Trained: CIC-IDS2017 | Tested: CSE-CIC-IDS2018")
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

    print(f"\n  Per-model accuracy on 2018:")
    for name, a in per_model_accuracy.items():
        print(f"    {name:<20}: {a:.1f}%")

    print(f"\n  Per attack type detection:")
    for at, info in sorted(attack_breakdown.items(), key=lambda x: x[1]["detection_rate"], reverse=True):
        print(f"    {at:<25}: {info['detected']}/{info['total']} ({info['detection_rate']:.0f}%)")

    # ── Comparison with 2017 results ──
    metrics_2017 = {
        "accuracy": 0.9974, "precision": 0.9932, "recall": 0.9914,
        "f1_score": 0.9923, "roc_auc": 0.9999, "false_positive_rate": 0.0014,
    }

    comparison = {
        "trained_on": "CIC-IDS2017",
        "original_results": metrics_2017,
        "cross_dataset": {
            "tested_on": "CSE-CIC-IDS2018",
            **metrics_2018,
        },
        "delta": {
            "accuracy": round((acc - metrics_2017["accuracy"]) * 100, 2),
            "precision": round((prec - metrics_2017["precision"]) * 100, 2),
            "recall": round((rec - metrics_2017["recall"]) * 100, 2),
            "f1_score": round(f1 - metrics_2017["f1_score"], 4),
            "roc_auc": round(auc - metrics_2017["roc_auc"], 4),
        },
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    print(f"\n{'='*65}")
    print(f"  COMPARISON: CIC-IDS2017 vs CSE-CIC-IDS2018")
    print(f"{'='*65}")
    print(f"  {'Metric':<15} {'2017 (train)':<15} {'2018 (cross)':<15} {'Delta':<10}")
    print(f"  {'-'*55}")
    print(f"  {'Accuracy':<15} {metrics_2017['accuracy']*100:<14.2f}% {acc*100:<14.2f}% {comparison['delta']['accuracy']:+.2f}%")
    print(f"  {'Precision':<15} {metrics_2017['precision']*100:<14.2f}% {prec*100:<14.2f}% {comparison['delta']['precision']:+.2f}%")
    print(f"  {'Recall':<15} {metrics_2017['recall']*100:<14.2f}% {rec*100:<14.2f}% {comparison['delta']['recall']:+.2f}%")
    print(f"  {'F1':<15} {metrics_2017['f1_score']:<14.4f}  {f1:<14.4f}  {comparison['delta']['f1_score']:+.4f}")
    print(f"  {'ROC-AUC':<15} {metrics_2017['roc_auc']:<14.4f}  {auc:<14.4f}  {comparison['delta']['roc_auc']:+.4f}")

    # ── Save results ──
    results_path = os.path.join(RESULTS_DIR, "cross_dataset_results.json")
    with open(results_path, "w") as f:
        json.dump(metrics_2018, f, indent=2)
    print(f"\n  Saved: {results_path}")

    comparison_path = os.path.join(RESULTS_DIR, "cross_dataset_comparison.json")
    with open(comparison_path, "w") as f:
        json.dump(comparison, f, indent=2)
    print(f"  Saved: {comparison_path}")

    # ── Visualizations ──
    print("\n[VIZ] Creating cross-dataset comparison charts...")
    create_cross_dataset_visualizations(
        y_true=y, y_scores=y_scores, y_pred=y_pred,
        per_model_scores=results["per_model_scores"],
        metrics_2018=metrics_2018, metrics_2017=metrics_2017,
        attack_types=attack_types,
    )

    elapsed = time.time() - start_time
    print(f"\n  Total time: {elapsed:.1f}s ({elapsed/60:.1f} min)")
    print(f"{'='*65}")
    print(f"\n✅ Cross-dataset test complete!")
    print(f"   Results: pipeline/results/cross_dataset_results.json")
    print(f"   Charts:  pipeline/results/cross_dataset_results.png")
    print(f"   Compare: pipeline/results/cross_dataset_comparison.json")


if __name__ == "__main__":
    main()
