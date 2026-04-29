"""
RINADS - Random Forest Training Script (Pass 4)
==================================================

WHAT IS RANDOM FOREST?
    A supervised classification algorithm that builds many decision trees
    and combines their votes. Unlike Isolation Forest (unsupervised),
    Random Forest LEARNS from labeled data — it knows what DDoS,
    PortScan, Brute Force etc. actually look like.

HOW IT WORKS:
    1. Create N decision trees (we use 200)
    2. Each tree gets a random SUBSET of training data (bagging)
    3. At each split, only a random SUBSET of features is considered
    4. Each tree learns its own rules independently
    5. For prediction: all trees vote, majority wins

    WHY random subsets? If all trees see the same data and features,
    they'd all learn the same rules — useless! Randomness creates
    DIVERSITY. Some trees might be experts at detecting DDoS, others
    at PortScan. Together, they're smarter than any single tree.

    This is called "ensemble learning" — combining many weak learners
    into one strong learner. Like asking 200 analysts instead of 1.

ROLE IN RINADS (Pass 4 - Behavioral Validation):
    This is the FINAL pass. After Isolation Forest (statistical filter),
    LSTM (temporal patterns), and GNN (flow correlation), the Random
    Forest acts as the final validator:
    - It matches flows against learned attack signatures
    - It classifies into specific attack types (not just "anomaly")
    - It provides feature importance (which features indicate attacks)
    - Its confidence score helps weight the final aggregated decision

BONUS - FEATURE IMPORTANCE:
    Random Forest can tell us WHICH features are most important for
    detecting attacks. This is invaluable because:
    - It helps us understand what makes attacks different from normal traffic
    - It can guide future feature engineering
    - It's a great talking point in your viva!

KEY HYPERPARAMETERS:
    - n_estimators: Number of trees (200)
    - max_depth: Maximum tree depth (None = grow until pure)
    - class_weight: "balanced" adjusts for imbalanced classes
    - min_samples_split: Minimum samples to split a node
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
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
)


# ============================================================
# CONFIGURATION
# ============================================================

SPLITS_DIR = r"d:\RINADS\data\splits"
MODEL_DIR = r"d:\RINADS\models\random_forest"
RESULTS_DIR = os.path.join(MODEL_DIR, "results")
LABEL_MAPPING_PATH = r"d:\RINADS\data\processed\label_mapping.json"

CONFIG = {
    "n_estimators": 200,        # Number of trees
    "max_depth": 30,            # Max tree depth (limit to prevent overfitting)
    "min_samples_split": 10,    # Min samples to split a node
    "min_samples_leaf": 5,      # Min samples in a leaf node
    "class_weight": "balanced", # Auto-adjust weights for imbalanced classes
    "random_state": 42,
    "n_jobs": -1,               # Use all CPU cores
}


def load_data():
    """
    Load preprocessed splits and label mapping.

    Unlike Isolation Forest (which used binary labels: normal/attack),
    Random Forest uses MULTI-CLASS labels (label_encoded) to classify
    flows into specific attack types:
      0 = BENIGN, 1 = Bot, 2 = DDoS, ..., 14 = Web Attack XSS

    WHY class_weight="balanced"?
    Our dataset is imbalanced (80% BENIGN, only 11 Heartbleed).
    Without balancing, the model would just predict "BENIGN" for
    everything and get 80% accuracy — but catch ZERO attacks!
    "balanced" makes the model pay MORE attention to rare classes.
    Formula: weight = n_samples / (n_classes * n_samples_per_class)
    """
    print("\n[1/5] LOADING DATA")
    print("-" * 50)

    train_df = pd.read_csv(os.path.join(SPLITS_DIR, "train.csv"))
    val_df = pd.read_csv(os.path.join(SPLITS_DIR, "val.csv"))
    test_df = pd.read_csv(os.path.join(SPLITS_DIR, "test.csv"))

    # Load label mapping for display
    with open(LABEL_MAPPING_PATH) as f:
        label_mapping = json.load(f)
    # Reverse mapping: number -> name
    id_to_label = {v: k for k, v in label_mapping.items()}

    # Separate features and labels
    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [c for c in train_df.columns if c not in label_cols]

    # Use multi-class labels (not binary!)
    X_train = train_df[feature_cols].values
    y_train = train_df["label_encoded"].values

    X_val = val_df[feature_cols].values
    y_val = val_df["label_encoded"].values

    X_test = test_df[feature_cols].values
    y_test = test_df["label_encoded"].values

    print(f"  Train: {len(X_train):>9,} rows")
    print(f"  Val:   {len(X_val):>9,} rows")
    print(f"  Test:  {len(X_test):>9,} rows")
    print(f"  Features: {len(feature_cols)}")
    print(f"  Classes: {len(np.unique(y_train))}")

    return X_train, y_train, X_val, y_val, X_test, y_test, feature_cols, id_to_label


def train_model(X_train, y_train):
    """
    Train the Random Forest classifier.

    Random Forest training builds trees in parallel (n_jobs=-1 uses
    all CPU cores). Each tree sees a different random bootstrap sample
    of the training data, which creates diversity.

    max_depth=30 is a regularization technique to prevent overfitting.
    Without depth limits, trees would grow until every leaf has exactly
    one sample — memorizing the training data instead of learning
    generalizable patterns.
    """
    print("\n[2/5] TRAINING RANDOM FOREST")
    print("-" * 50)
    print(f"  Config: {json.dumps(CONFIG, indent=4)}")

    model = RandomForestClassifier(
        n_estimators=CONFIG["n_estimators"],
        max_depth=CONFIG["max_depth"],
        min_samples_split=CONFIG["min_samples_split"],
        min_samples_leaf=CONFIG["min_samples_leaf"],
        class_weight=CONFIG["class_weight"],
        random_state=CONFIG["random_state"],
        n_jobs=CONFIG["n_jobs"],
    )

    start = time.time()
    model.fit(X_train, y_train)
    elapsed = time.time() - start

    print(f"\n  Training completed in {elapsed:.1f} seconds")
    print(f"  Trees built: {model.n_estimators}")
    print(f"  Max depth used: {max(t.tree_.max_depth for t in model.estimators_)}")

    return model


def evaluate_model(model, X, y, id_to_label, split_name="Test"):
    """
    Evaluate model with multi-class metrics.

    For multi-class problems, metrics are computed PER CLASS:
    - Precision for DDoS, Precision for PortScan, etc.
    - Then averaged using 'weighted' average (accounts for class frequency)

    We also compute:
    - Per-class recall: How well does the model detect EACH attack type?
    - This reveals if the model struggles with specific attacks
    """
    print(f"\n  Evaluating on {split_name} set ({len(y):,} samples)...")

    y_pred = model.predict(X)

    # Overall metrics (weighted average across classes)
    accuracy = accuracy_score(y, y_pred)
    precision = precision_score(y, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y, y_pred, average="weighted", zero_division=0)

    # Binary metrics (for comparison with Isolation Forest)
    y_binary = (y > 0).astype(int)        # 0 = normal, >0 = attack
    y_pred_binary = (y_pred > 0).astype(int)
    cm_binary = confusion_matrix(y_binary, y_pred_binary)
    tn, fp, fn, tp = cm_binary.ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0

    results = {
        "split": split_name,
        "accuracy": round(accuracy, 4),
        "precision_weighted": round(precision, 4),
        "recall_weighted": round(recall, 4),
        "f1_weighted": round(f1, 4),
        "false_positive_rate": round(fpr, 4),
        "true_positives": int(tp),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
    }

    print(f"\n  --- {split_name} Results ---")
    print(f"  Accuracy:            {accuracy:.4f}  ({accuracy*100:.1f}%)")
    print(f"  Precision (weighted):{precision:.4f}  ({precision*100:.1f}%)")
    print(f"  Recall (weighted):   {recall:.4f}  ({recall*100:.1f}%)")
    print(f"  F1-Score (weighted): {f1:.4f}")
    print(f"  FPR (binary):        {fpr:.4f}  ({fpr*100:.1f}%)")

    # Per-class classification report
    if split_name == "Test":
        label_names = [id_to_label.get(i, f"Class_{i}") for i in sorted(np.unique(y))]
        report = classification_report(y, y_pred, target_names=label_names, zero_division=0)
        print(f"\n  Per-Class Report:\n{report}")
        results["classification_report"] = report

    return results, y_pred


def analyze_feature_importance(model, feature_cols):
    """
    Extract and rank feature importance from the Random Forest.

    HOW FEATURE IMPORTANCE WORKS:
    Each time a feature is used to split a node in a tree, it reduces
    impurity (disorder). Features that reduce impurity the MOST across
    all trees are the most important.

    This tells us: "What characteristics differentiate attacks from
    normal traffic?" — incredibly valuable for:
    1. Understanding attack behavior
    2. Explaining results in your viva
    3. Potentially reducing features for faster models
    4. Guiding future feature engineering
    """
    print("\n[4/5] FEATURE IMPORTANCE ANALYSIS")
    print("-" * 50)

    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]  # Sort descending

    print("  Top 15 Most Important Features:")
    top_features = []
    for rank in range(min(15, len(feature_cols))):
        idx = indices[rank]
        name = feature_cols[idx]
        imp = importances[idx]
        print(f"    {rank+1:2d}. {name:35s} -> {imp:.4f}")
        top_features.append({"rank": rank + 1, "feature": name, "importance": round(imp, 4)})

    return top_features, importances, indices


def create_visualizations(y_test, y_pred, id_to_label, top_features, importances, indices, feature_cols):
    """
    Create 3 visualization panels:
    1. Multi-class confusion matrix heatmap
    2. Top 15 feature importance bar chart
    3. Per-class recall bar chart (which attacks are hardest to detect?)
    """
    print("\n[5a] CREATING VISUALIZATIONS")
    print("-" * 50)

    os.makedirs(RESULTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(22, 7))
    fig.suptitle("RINADS - Random Forest (Pass 4) Results", fontsize=14, fontweight="bold")

    # Plot 1: Confusion Matrix (multi-class)
    cm = confusion_matrix(y_test, y_pred)
    label_names = [id_to_label.get(i, f"C{i}") for i in range(len(cm))]
    # Shorten names for readability
    short_names = []
    for name in label_names:
        if len(name) > 12:
            name = name[:12]
        short_names.append(name)

    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[0],
                xticklabels=short_names, yticklabels=short_names)
    axes[0].set_xlabel("Predicted")
    axes[0].set_ylabel("Actual")
    axes[0].set_title("Confusion Matrix (15 classes)")
    axes[0].tick_params(axis="x", rotation=45)
    axes[0].tick_params(axis="y", rotation=0)

    # Plot 2: Top 15 Feature Importance
    top_n = 15
    top_idx = indices[:top_n]
    top_names = [feature_cols[i][:25] for i in top_idx]
    top_imps = importances[top_idx]

    axes[1].barh(range(top_n), top_imps[::-1], color="steelblue")
    axes[1].set_yticks(range(top_n))
    axes[1].set_yticklabels(top_names[::-1], fontsize=8)
    axes[1].set_xlabel("Importance")
    axes[1].set_title("Top 15 Feature Importance")
    axes[1].grid(True, alpha=0.3, axis="x")

    # Plot 3: Per-class Recall
    per_class_recall = []
    for cls_id in sorted(np.unique(y_test)):
        mask = y_test == cls_id
        if mask.sum() > 0:
            cls_recall = (y_pred[mask] == cls_id).mean()
            per_class_recall.append((id_to_label.get(cls_id, f"C{cls_id}")[:15], cls_recall))

    names, recalls = zip(*per_class_recall)
    colors = ["green" if r >= 0.9 else "orange" if r >= 0.7 else "red" for r in recalls]
    axes[2].barh(range(len(names)), recalls, color=colors)
    axes[2].set_yticks(range(len(names)))
    axes[2].set_yticklabels(names, fontsize=8)
    axes[2].set_xlabel("Recall")
    axes[2].set_title("Per-Class Recall")
    axes[2].axvline(x=0.9, color="green", linestyle="--", alpha=0.5, label=">90%")
    axes[2].axvline(x=0.7, color="orange", linestyle="--", alpha=0.5, label=">70%")
    axes[2].legend(fontsize=7)
    axes[2].grid(True, alpha=0.3, axis="x")

    plt.tight_layout()
    plot_path = os.path.join(RESULTS_DIR, "random_forest_results.png")
    plt.savefig(plot_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {plot_path}")


def save_model(model, results, feature_cols, top_features):
    """Save trained model, results, and feature importance."""
    print("\n[5b] SAVING MODEL & RESULTS")
    print("-" * 50)

    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)

    # Save model (will be larger than Isolation Forest due to deeper trees)
    model_path = os.path.join(MODEL_DIR, "random_forest_model.joblib")
    joblib.dump(model, model_path)
    model_size = os.path.getsize(model_path) / 1024 / 1024
    print(f"  Model saved: {model_path} ({model_size:.1f} MB)")

    # Save results
    results_path = os.path.join(RESULTS_DIR, "evaluation_results.json")
    # Remove non-serializable classification report for JSON
    save_results = {}
    for split_name, split_results in results.items():
        save_results[split_name] = {
            k: v for k, v in split_results.items() if k != "classification_report"
        }
    with open(results_path, "w") as f:
        json.dump(save_results, f, indent=2)
    print(f"  Results saved: {results_path}")

    # Save feature importance
    fi_path = os.path.join(RESULTS_DIR, "feature_importance.json")
    with open(fi_path, "w") as f:
        json.dump(top_features, f, indent=2)
    print(f"  Feature importance saved: {fi_path}")

    # Save config
    config_path = os.path.join(RESULTS_DIR, "training_config.json")
    with open(config_path, "w") as f:
        json.dump(CONFIG, f, indent=2)
    print(f"  Config saved: {config_path}")


def main():
    """
    Complete Random Forest training pipeline:
    Load -> Train -> Evaluate -> Feature Importance -> Visualize -> Save
    """
    print("=" * 60)
    print("  RINADS - RANDOM FOREST TRAINING (PASS 4)")
    print("=" * 60)
    overall_start = time.time()

    # Step 1: Load data
    X_train, y_train, X_val, y_val, X_test, y_test, feature_cols, id_to_label = load_data()

    # Step 2: Train model
    model = train_model(X_train, y_train)

    # Step 3: Evaluate on all splits
    print("\n[3/5] EVALUATING MODEL")
    print("-" * 50)
    train_results, _ = evaluate_model(model, X_train, y_train, id_to_label, "Train")
    val_results, _ = evaluate_model(model, X_val, y_val, id_to_label, "Validation")
    test_results, test_preds = evaluate_model(model, X_test, y_test, id_to_label, "Test")

    # Step 4: Feature importance
    top_features, importances, indices = analyze_feature_importance(model, feature_cols)

    # Step 5: Visualize & Save
    create_visualizations(y_test, test_preds, id_to_label, top_features, importances, indices, feature_cols)

    all_results = {"train": train_results, "validation": val_results, "test": test_results}
    save_model(model, all_results, feature_cols, top_features)

    elapsed = time.time() - overall_start
    print(f"\n{'=' * 60}")
    print(f"  TRAINING COMPLETE in {elapsed:.1f} seconds")
    print(f"")
    print(f"  KEY TEST METRICS:")
    print(f"    Accuracy:  {test_results['accuracy']*100:.1f}%")
    print(f"    Recall:    {test_results['recall_weighted']*100:.1f}%")
    print(f"    F1-Score:  {test_results['f1_weighted']:.4f}")
    print(f"    FPR:       {test_results['false_positive_rate']*100:.1f}%")
    print(f"")
    print(f"  COMPARISON WITH ISOLATION FOREST:")
    print(f"    Isolation Forest Accuracy: 81.6%  vs  Random Forest: {test_results['accuracy']*100:.1f}%")
    print(f"    Isolation Forest Recall:   54.5%  vs  Random Forest: {test_results['recall_weighted']*100:.1f}%")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
