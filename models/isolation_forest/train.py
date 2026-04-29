"""
RINADS - Isolation Forest Training Script (Pass 1)
=====================================================

WHAT IS ISOLATION FOREST?
    An unsupervised anomaly detection algorithm. It works by randomly
    partitioning data using decision trees. The key insight:

    ANOMALIES are EASIER to isolate than normal points.

    Why? Because anomalies are "few and different":
    - Few: Attacks are rare compared to normal traffic
    - Different: Attack features have unusual values

    In a random tree, anomalies end up in leaves after FEW splits,
    while normal points need MANY splits. The "path length" (number
    of splits to isolate a point) becomes the anomaly score.

    Short path = anomaly = possible attack
    Long path  = normal  = benign traffic

ROLE IN RINADS:
    This is PASS 1 of 4. It acts as a fast statistical filter:
    - Quickly scores every flow from 0.0 (normal) to 1.0 (anomaly)
    - Flows scoring above threshold get passed to deeper models (LSTM, GNN)
    - Flows scoring below are classified as BENIGN immediately
    - This saves computation: ~70-80% of traffic is normal and gets filtered

KEY HYPERPARAMETERS:
    - n_estimators: Number of trees (more = more stable but slower)
    - contamination: Expected % of anomalies in data (we know ~20%)
    - max_samples: Samples per tree (smaller = more diverse trees)
    - random_state: Seed for reproducibility

EVALUATION METRICS WE USE:
    - ROC-AUC: Overall ranking quality (higher = better, 1.0 = perfect)
    - Precision: Of all "attack" predictions, how many were real attacks?
    - Recall: Of all real attacks, how many did we catch?
    - F1-Score: Harmonic mean of precision and recall
    - False Positive Rate: Normal traffic incorrectly flagged as attack
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import os
import json
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend (no GUI needed)
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_curve,
)


# ============================================================
# CONFIGURATION
# ============================================================

SPLITS_DIR = r"d:\RINADS\data\splits"
MODEL_DIR = r"d:\RINADS\models\isolation_forest"
RESULTS_DIR = os.path.join(MODEL_DIR, "results")

# Isolation Forest hyperparameters
# We'll start with reasonable defaults, then tune
CONFIG = {
    "n_estimators": 200,         # Number of trees in the forest
    "contamination": 0.20,       # Expected anomaly ratio (~20% attacks)
    "max_samples": "auto",       # Samples per tree (auto = min(256, n_samples))
    "max_features": 1.0,         # Use all features
    "random_state": 42,          # Reproducibility
    "n_jobs": -1,                # Use all CPU cores for speed
}

RANDOM_SEED = 42


def load_splits():
    """
    Load the preprocessed train/val/test splits.

    We load features (X) and binary labels (y) separately.
    Binary labels because Isolation Forest does BINARY detection:
    normal (0) vs anomaly (1).

    NOTE: We train Isolation Forest on ALL data (normal + attack)
    even though it's "unsupervised". scikit-learn's implementation
    uses the contamination parameter to estimate the anomaly boundary.
    """
    print("\n[1/5] LOADING DATA")
    print("-" * 50)

    train_df = pd.read_csv(os.path.join(SPLITS_DIR, "train.csv"))
    val_df = pd.read_csv(os.path.join(SPLITS_DIR, "val.csv"))
    test_df = pd.read_csv(os.path.join(SPLITS_DIR, "test.csv"))

    print(f"  Train: {len(train_df):>9,} rows")
    print(f"  Val:   {len(val_df):>9,} rows")
    print(f"  Test:  {len(test_df):>9,} rows")

    # Separate features from labels
    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [c for c in train_df.columns if c not in label_cols]

    X_train = train_df[feature_cols].values
    y_train = train_df["label_binary"].values

    X_val = val_df[feature_cols].values
    y_val = val_df["label_binary"].values

    X_test = test_df[feature_cols].values
    y_test = test_df["label_binary"].values

    print(f"  Features: {len(feature_cols)}")
    print(f"  Train attack ratio: {y_train.mean()*100:.1f}%")

    return X_train, y_train, X_val, y_val, X_test, y_test, feature_cols


def train_model(X_train):
    """
    Train the Isolation Forest model.

    HOW ISOLATION FOREST TRAINING WORKS:
    1. Randomly select a subset of samples (max_samples)
    2. Randomly select a feature
    3. Randomly select a split value between min and max of that feature
    4. Split the data into two groups
    5. Repeat steps 2-4 recursively until each point is isolated
    6. Record the depth (path length) at which each point was isolated
    7. Repeat steps 1-6 for n_estimators trees

    Short average path length = anomaly (easy to isolate)
    Long average path length = normal (hard to isolate, blends with crowd)
    """
    print("\n[2/5] TRAINING ISOLATION FOREST")
    print("-" * 50)
    print(f"  Config: {json.dumps(CONFIG, indent=4)}")

    model = IsolationForest(
        n_estimators=CONFIG["n_estimators"],
        contamination=CONFIG["contamination"],
        max_samples=CONFIG["max_samples"],
        max_features=CONFIG["max_features"],
        random_state=CONFIG["random_state"],
        n_jobs=CONFIG["n_jobs"],
    )

    start = time.time()
    model.fit(X_train)
    elapsed = time.time() - start

    print(f"\n  Training completed in {elapsed:.1f} seconds")
    print(f"  Trees built: {model.n_estimators}")

    return model


def evaluate_model(model, X, y, split_name="Test"):
    """
    Evaluate the model and compute all relevant metrics.

    UNDERSTANDING THE METRICS:

    Confusion Matrix:
                    Predicted Normal  Predicted Attack
    Actual Normal       TN                FP
    Actual Attack       FN                TP

    - TP (True Positive): Real attack correctly detected        -> GOOD
    - TN (True Negative): Normal traffic correctly classified   -> GOOD
    - FP (False Positive): Normal traffic flagged as attack     -> BAD (wastes analyst time)
    - FN (False Negative): Real attack missed                   -> VERY BAD (security breach!)

    Metrics:
    - Precision = TP / (TP + FP) -> "Of all attack alerts, how many were real?"
    - Recall    = TP / (TP + FN) -> "Of all real attacks, how many did we catch?"
    - F1        = 2 * (Prec * Rec) / (Prec + Rec) -> Balance of both
    - ROC-AUC   = Area under ROC curve -> Overall quality (1.0 = perfect)
    - FPR       = FP / (FP + TN) -> False Positive Rate (our key target: <15%)

    In IDS, RECALL is more important than precision because:
    Missing a real attack (FN) is far worse than a false alarm (FP).
    A false alarm wastes time, but a missed attack causes a breach.
    """
    print(f"\n  Evaluating on {split_name} set ({len(y):,} samples)...")

    # Isolation Forest returns: -1 for anomalies, 1 for normal
    # We need to convert to: 1 for anomalies (attack), 0 for normal
    raw_predictions = model.predict(X)
    y_pred = (raw_predictions == -1).astype(int)

    # Anomaly scores (continuous) - used for ROC-AUC
    # decision_function returns negative for anomalies, positive for normal
    # We negate it so higher = more anomalous (intuitive)
    raw_scores = model.decision_function(X)
    anomaly_scores = -raw_scores  # Flip: higher = more anomalous

    # Normalize scores to [0, 1] for easier interpretation
    score_min = anomaly_scores.min()
    score_max = anomaly_scores.max()
    if score_max > score_min:
        anomaly_scores_norm = (anomaly_scores - score_min) / (score_max - score_min)
    else:
        anomaly_scores_norm = np.zeros_like(anomaly_scores)

    # Compute metrics
    precision = precision_score(y, y_pred, zero_division=0)
    recall = recall_score(y, y_pred, zero_division=0)
    f1 = f1_score(y, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y, anomaly_scores_norm)

    # Confusion matrix
    cm = confusion_matrix(y, y_pred)
    tn, fp, fn, tp = cm.ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0  # False Positive Rate
    accuracy = (tp + tn) / (tp + tn + fp + fn)

    results = {
        "split": split_name,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc_auc, 4),
        "false_positive_rate": round(fpr, 4),
        "true_positives": int(tp),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "total_samples": len(y),
    }

    # Print results
    print(f"\n  --- {split_name} Results ---")
    print(f"  Accuracy:            {accuracy:.4f}  ({accuracy*100:.1f}%)")
    print(f"  Precision:           {precision:.4f}  ({precision*100:.1f}%)")
    print(f"  Recall:              {recall:.4f}  ({recall*100:.1f}%)")
    print(f"  F1-Score:            {f1:.4f}")
    print(f"  ROC-AUC:             {roc_auc:.4f}")
    print(f"  False Positive Rate: {fpr:.4f}  ({fpr*100:.1f}%) {'< 15% TARGET MET!' if fpr < 0.15 else '> 15% NEEDS IMPROVEMENT'}")
    print(f"\n  Confusion Matrix:")
    print(f"                    Predicted Normal  Predicted Attack")
    print(f"  Actual Normal     {tn:>14,}  {fp:>16,}")
    print(f"  Actual Attack     {fn:>14,}  {tp:>16,}")

    return results, anomaly_scores_norm, y_pred


def create_visualizations(y_test, anomaly_scores, y_pred, results):
    """
    Create charts showing model performance.

    We generate 3 plots:
    1. ROC Curve - Shows tradeoff between TPR and FPR at all thresholds
    2. Confusion Matrix Heatmap - Visual of TP/TN/FP/FN
    3. Score Distribution - How anomaly scores differ for normal vs attack
    """
    print("\n[4/5] CREATING VISUALIZATIONS")
    print("-" * 50)

    os.makedirs(RESULTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("RINADS - Isolation Forest (Pass 1) Results", fontsize=14, fontweight="bold")

    # Plot 1: ROC Curve
    fpr_curve, tpr_curve, _ = roc_curve(y_test, anomaly_scores)
    axes[0].plot(fpr_curve, tpr_curve, color="darkorange", lw=2,
                 label=f"ROC (AUC = {results['roc_auc']:.4f})")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1, label="Random (AUC = 0.5)")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].set_title("ROC Curve")
    axes[0].legend(loc="lower right")
    axes[0].grid(True, alpha=0.3)

    # Plot 2: Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[1],
                xticklabels=["Normal", "Attack"],
                yticklabels=["Normal", "Attack"])
    axes[1].set_xlabel("Predicted")
    axes[1].set_ylabel("Actual")
    axes[1].set_title("Confusion Matrix")

    # Plot 3: Anomaly Score Distribution
    normal_scores = anomaly_scores[y_test == 0]
    attack_scores = anomaly_scores[y_test == 1]
    axes[2].hist(normal_scores, bins=50, alpha=0.6, label=f"Normal (n={len(normal_scores):,})",
                 color="green", density=True)
    axes[2].hist(attack_scores, bins=50, alpha=0.6, label=f"Attack (n={len(attack_scores):,})",
                 color="red", density=True)
    axes[2].set_xlabel("Anomaly Score")
    axes[2].set_ylabel("Density")
    axes[2].set_title("Score Distribution")
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    plot_path = os.path.join(RESULTS_DIR, "isolation_forest_results.png")
    plt.savefig(plot_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {plot_path}")


def save_model(model, results, feature_cols):
    """
    Save the trained model and results to disk.

    We use joblib (not pickle) because:
    - More efficient for large numpy arrays inside sklearn models
    - Handles compression well
    - Standard practice for scikit-learn models
    """
    print("\n[5/5] SAVING MODEL & RESULTS")
    print("-" * 50)

    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)

    # Save model
    model_path = os.path.join(MODEL_DIR, "isolation_forest_model.joblib")
    joblib.dump(model, model_path)
    model_size = os.path.getsize(model_path) / 1024 / 1024
    print(f"  Model saved: {model_path} ({model_size:.1f} MB)")

    # Save results
    results_path = os.path.join(RESULTS_DIR, "evaluation_results.json")
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Results saved: {results_path}")

    # Save config
    config_path = os.path.join(RESULTS_DIR, "training_config.json")
    with open(config_path, "w") as f:
        json.dump(CONFIG, f, indent=2)
    print(f"  Config saved: {config_path}")

    # Save feature columns (needed for prediction later)
    cols_path = os.path.join(MODEL_DIR, "feature_columns.json")
    with open(cols_path, "w") as f:
        json.dump(feature_cols, f)
    print(f"  Feature columns saved: {cols_path}")


def main():
    """
    Complete Isolation Forest training pipeline:
    Load -> Train -> Evaluate -> Visualize -> Save
    """
    print("=" * 60)
    print("  RINADS - ISOLATION FOREST TRAINING (PASS 1)")
    print("=" * 60)
    overall_start = time.time()

    # Step 1: Load data
    X_train, y_train, X_val, y_val, X_test, y_test, feature_cols = load_splits()

    # Step 2: Train model
    model = train_model(X_train)

    # Step 3: Evaluate on all splits
    print("\n[3/5] EVALUATING MODEL")
    print("-" * 50)

    train_results, _, _ = evaluate_model(model, X_train, y_train, "Train")
    val_results, _, _ = evaluate_model(model, X_val, y_val, "Validation")
    test_results, test_scores, test_preds = evaluate_model(model, X_test, y_test, "Test")

    # Step 4: Create visualizations
    create_visualizations(y_test, test_scores, test_preds, test_results)

    # Step 5: Save everything
    all_results = {
        "train": train_results,
        "validation": val_results,
        "test": test_results,
    }
    save_model(model, all_results, feature_cols)

    elapsed = time.time() - overall_start
    print(f"\n{'=' * 60}")
    print(f"  TRAINING COMPLETE in {elapsed:.1f} seconds")
    print(f"")
    print(f"  KEY TEST METRICS:")
    print(f"    Accuracy:  {test_results['accuracy']*100:.1f}%")
    print(f"    ROC-AUC:   {test_results['roc_auc']:.4f}")
    print(f"    Recall:    {test_results['recall']*100:.1f}% (attacks caught)")
    print(f"    FPR:       {test_results['false_positive_rate']*100:.1f}% (target <15%)")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
