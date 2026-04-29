"""
RINADS - Multi-Pass Detection Pipeline (Core Integration)
===========================================================

THIS IS THE BRAIN OF RINADS.

Think of it as a panel of 4 expert judges. Each judge examines the
same network flow from their unique perspective, then they VOTE:

    Judge 1 (Isolation Forest): "Statistically, this looks weird"    → 0.87
    Judge 2 (LSTM):            "The recent flow pattern is suspicious" → 0.92
    Judge 3 (GNN):             "Many flows targeting this port"       → 0.78
    Judge 4 (Random Forest):   "This matches DDoS signature"         → 0.95

    Panel Decision: Weighted average = 0.89 → ATTACK (DDoS, 89% confidence)

HOW WEIGHTING WORKS:
    Not all judges are equally reliable. Random Forest (99.3% accuracy)
    gets more weight than Isolation Forest (81.6%). The weights are
    proportional to each model's ROC-AUC or accuracy:

    IF weight:   0.10  (least reliable — initial screening only)
    LSTM weight: 0.25  (good at temporal patterns)
    GNN weight:  0.30  (best ROC-AUC, lowest FPR)
    RF weight:   0.35  (highest accuracy)

    These weights are NORMALIZED to sum to 1.0.

WHY NOT JUST USE RANDOM FOREST?
    Because each model catches DIFFERENT attacks:
    - RF misses 18 attacks → LSTM might catch those (temporal patterns)
    - LSTM misses 2,442 → GNN might catch some (coordination patterns)
    - Together, missed attacks approach ZERO

PIPELINE FLOW:
    1. Receive incoming flow(s)
    2. Pass 1 (IF):   Score each flow independently
    3. Pass 2 (LSTM): Score based on recent flow sequence
    4. Pass 3 (GNN):  Score based on port-group relationships
    5. Pass 4 (RF):   Classify attack type with confidence
    6. COMBINE:       Weighted aggregation → final verdict
    7. OUTPUT:        {is_attack, confidence, attack_type, per_model_scores}
"""

import os
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import json
import time
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

import torch
import torch.nn as nn
import torch.nn.functional as F

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score, roc_curve,
)

# ============================================================
# PATHS
# ============================================================
BASE_DIR = r"d:\RINADS"
MODELS_DIR = os.path.join(BASE_DIR, "models")
SPLITS_DIR = os.path.join(BASE_DIR, "data", "splits")
RESULTS_DIR = os.path.join(BASE_DIR, "pipeline", "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


# ============================================================
# MODEL DEFINITIONS (needed to load PyTorch models)
# ============================================================

# -- LSTM + Attention --
class Attention(nn.Module):
    def __init__(self, hidden_size):
        super().__init__()
        self.attention_linear = nn.Linear(hidden_size, 1)

    def forward(self, lstm_output):
        scores = self.attention_linear(lstm_output)
        weights = torch.softmax(scores, dim=1)
        context = torch.sum(weights * lstm_output, dim=1)
        return context, weights.squeeze(-1)


class LSTMDetector(nn.Module):
    def __init__(self, input_size=78, hidden_size=64, num_layers=2, dropout=0.3):
        super().__init__()
        self.lstm = nn.LSTM(input_size=input_size, hidden_size=hidden_size,
                            num_layers=num_layers, batch_first=True,
                            dropout=dropout)
        self.attention = Attention(hidden_size)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_size, 32), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(32, 1), nn.Sigmoid(),
        )

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        context, attn_weights = self.attention(lstm_out)
        return self.classifier(context).squeeze(-1), attn_weights


# -- GNN (GAT) --
class GraphAttentionLayer(nn.Module):
    def __init__(self, in_features, out_features, num_heads=4, dropout=0.3):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = out_features // num_heads
        self.W = nn.Linear(in_features, out_features, bias=False)
        self.attn_left = nn.Parameter(torch.zeros(1, num_heads, self.head_dim))
        self.attn_right = nn.Parameter(torch.zeros(1, num_heads, self.head_dim))
        nn.init.xavier_uniform_(self.attn_left)
        nn.init.xavier_uniform_(self.attn_right)
        self.leaky_relu = nn.LeakyReLU(0.2)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x, adj):
        B = x.size(0)
        h = self.W(x).view(B, self.num_heads, self.head_dim)
        score_left = (h * self.attn_left).sum(dim=-1, keepdim=True)
        score_right = (h * self.attn_right).sum(dim=-1, keepdim=True)
        scores = score_left + score_right.permute(1, 0, 2).reshape(1, self.num_heads, B)
        scores = self.leaky_relu(scores)
        mask = adj.unsqueeze(1)
        scores = scores.masked_fill(mask == 0, float("-inf"))
        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        h_t = h.permute(1, 0, 2)
        out = torch.bmm(attn_weights.permute(1, 0, 2), h_t)
        out = out.permute(1, 0, 2).reshape(B, -1)
        return out, attn_weights.mean(dim=1)


class GNNDetector(nn.Module):
    def __init__(self, input_size=78, hidden_size=64, num_heads=4, dropout=0.3):
        super().__init__()
        self.input_proj = nn.Linear(input_size, hidden_size)
        self.gat1 = GraphAttentionLayer(hidden_size, hidden_size, num_heads, dropout)
        self.norm1 = nn.LayerNorm(hidden_size)
        self.gat2 = GraphAttentionLayer(hidden_size, hidden_size, num_heads, dropout)
        self.norm2 = nn.LayerNorm(hidden_size)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_size, 32), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(32, 1), nn.Sigmoid(),
        )

    def forward(self, x, adj):
        h = F.relu(self.input_proj(x))
        h1, _ = self.gat1(h, adj)
        h = self.norm1(F.relu(h1) + h)
        h2, attn = self.gat2(h, adj)
        h = self.norm2(F.relu(h2) + h)
        return self.classifier(h).squeeze(-1), attn


# ============================================================
# MULTI-PASS PIPELINE
# ============================================================

class RINADSPipeline:
    """
    The core detection engine. Loads all 4 models and combines
    their predictions into a final verdict.

    USAGE:
        pipeline = RINADSPipeline()
        pipeline.load_models()
        results = pipeline.predict(flows_df)

    Each model contributes a SCORE (0-1) and the pipeline
    computes a weighted average for the final decision.
    """

    # Weights based on model performance (ROC-AUC / accuracy)
    WEIGHTS = {
        "isolation_forest": 0.10,   # Quick filter, least accurate
        "lstm":             0.25,   # Good temporal detection
        "gnn":              0.30,   # Best ROC-AUC, lowest FPR
        "random_forest":    0.35,   # Highest overall accuracy
    }

    ATTACK_LABELS = {
        0: "BENIGN", 1: "Bot", 2: "DDoS", 3: "DoS GoldenEye",
        4: "DoS Hulk", 5: "DoS Slowhttptest", 6: "DoS slowloris",
        7: "FTP-Patator", 8: "Heartbleed", 9: "Infiltration",
        10: "PortScan", 11: "SSH-Patator", 12: "Web Attack - Brute Force",
        13: "Web Attack - SQL Injection", 14: "Web Attack - XSS",
    }

    THRESHOLD = 0.5  # Final score above this = attack

    def __init__(self):
        self.if_model = None
        self.lstm_model = None
        self.gnn_model = None
        self.rf_model = None
        self.device = torch.device("cpu")
        self.seq_length = 10
        self.gnn_batch_size = 256

    def load_models(self):
        """Load all 4 trained models from disk."""
        print("[PIPELINE] Loading models...")

        # Pass 1: Isolation Forest
        if_path = os.path.join(MODELS_DIR, "isolation_forest", "isolation_forest_model.joblib")
        self.if_model = joblib.load(if_path)
        print(f"  ✓ Isolation Forest loaded")

        # Pass 2: LSTM + Attention
        self.lstm_model = LSTMDetector()
        lstm_path = os.path.join(MODELS_DIR, "lstm", "results", "lstm_model.pt")
        self.lstm_model.load_state_dict(torch.load(lstm_path, map_location="cpu", weights_only=True))
        self.lstm_model.eval()
        print(f"  ✓ LSTM + Attention loaded")

        # Pass 3: GNN (GAT)
        self.gnn_model = GNNDetector()
        gnn_path = os.path.join(MODELS_DIR, "gnn", "results", "gnn_model.pt")
        self.gnn_model.load_state_dict(torch.load(gnn_path, map_location="cpu", weights_only=True))
        self.gnn_model.eval()
        print(f"  ✓ GNN (GAT) loaded")

        # Pass 4: Random Forest
        rf_path = os.path.join(MODELS_DIR, "random_forest", "random_forest_model.joblib")
        self.rf_model = joblib.load(rf_path)
        print(f"  ✓ Random Forest loaded")

        print("[PIPELINE] All models loaded!\n")

    def _score_isolation_forest(self, X):
        """
        Pass 1: Isolation Forest anomaly scores.
        Returns scores in [0, 1] range (higher = more anomalous).
        """
        raw_scores = self.if_model.decision_function(X)
        # IF scores are negative for anomalies, positive for normal
        # Normalize to [0, 1]: more negative = higher anomaly score
        scores = 1 - (raw_scores - raw_scores.min()) / (raw_scores.max() - raw_scores.min() + 1e-10)
        return scores

    def _score_lstm(self, X):
        """
        Pass 2: LSTM sequence-based scores.
        Creates sliding windows and returns anomaly scores.
        """
        n = len(X)
        scores = np.zeros(n)

        with torch.no_grad():
            # First (seq_length-1) flows don't have full context
            # Score them with a shorter window or assign average
            for i in range(self.seq_length - 1, n):
                seq = X[i - self.seq_length + 1 : i + 1]
                seq_tensor = torch.tensor(seq, dtype=torch.float32).unsqueeze(0)
                score, _ = self.lstm_model(seq_tensor)
                scores[i] = score.item()

            # For first flows without full context, use the first available score
            if n >= self.seq_length:
                scores[:self.seq_length - 1] = scores[self.seq_length - 1]

        return scores

    def _score_gnn(self, X):
        """
        Pass 3: GNN graph-based scores.
        Creates mini-graphs per batch and returns anomaly scores.
        """
        n = len(X)
        scores = np.zeros(n)
        bs = self.gnn_batch_size

        with torch.no_grad():
            for start in range(0, n - bs + 1, bs):
                batch = X[start : start + bs]
                features = torch.tensor(batch, dtype=torch.float32)

                # Build adjacency (same dest port = connected)
                dest_ports = features[:, 0]
                adj = (dest_ports.unsqueeze(0) == dest_ports.unsqueeze(1)).float()
                adj = adj + torch.eye(bs)
                adj = (adj > 0).float()

                preds, _ = self.gnn_model(features, adj)
                scores[start : start + bs] = preds.numpy()

            # Handle remaining flows
            remaining = n % bs
            if remaining > 0:
                batch = X[n - remaining:]
                features = torch.tensor(batch, dtype=torch.float32)
                r = len(batch)
                dest_ports = features[:, 0]
                adj = (dest_ports.unsqueeze(0) == dest_ports.unsqueeze(1)).float()
                adj = adj + torch.eye(r)
                adj = (adj > 0).float()
                preds, _ = self.gnn_model(features, adj)
                scores[n - remaining:] = preds.numpy()

        return scores

    def _score_random_forest(self, X):
        """
        Pass 4: Random Forest class probabilities.
        Returns probability of being ANY attack class (1 - P(benign)).
        Also returns the predicted class for attack type identification.
        """
        proba = self.rf_model.predict_proba(X)
        classes = self.rf_model.predict(X)

        # Score = 1 - probability of class 0 (BENIGN)
        benign_idx = list(self.rf_model.classes_).index(0) if 0 in self.rf_model.classes_ else 0
        scores = 1 - proba[:, benign_idx]

        return scores, classes

    def predict(self, X, verbose=True):
        """
        Run the full 4-pass pipeline on input flows.

        Args:
            X: numpy array of shape (n_flows, 78) — feature vectors
            verbose: whether to print progress

        Returns:
            dict with final scores, per-model scores, verdicts, etc.
        """
        n = len(X)
        if verbose:
            print(f"[PIPELINE] Analyzing {n:,} flows through 4-pass detection...")

        # Pass 1: Isolation Forest
        t = time.time()
        if_scores = self._score_isolation_forest(X)
        if verbose:
            print(f"  Pass 1 (Isolation Forest): {time.time()-t:.1f}s")

        # Pass 2: LSTM
        t = time.time()
        lstm_scores = self._score_lstm(X)
        if verbose:
            print(f"  Pass 2 (LSTM+Attention):   {time.time()-t:.1f}s")

        # Pass 3: GNN
        t = time.time()
        gnn_scores = self._score_gnn(X)
        if verbose:
            print(f"  Pass 3 (GNN/GAT):          {time.time()-t:.1f}s")

        # Pass 4: Random Forest
        t = time.time()
        rf_scores, rf_classes = self._score_random_forest(X)
        if verbose:
            print(f"  Pass 4 (Random Forest):    {time.time()-t:.1f}s")

        # Combine scores with weighted average
        final_scores = (
            self.WEIGHTS["isolation_forest"] * if_scores +
            self.WEIGHTS["lstm"] * lstm_scores +
            self.WEIGHTS["gnn"] * gnn_scores +
            self.WEIGHTS["random_forest"] * rf_scores
        )

        # Final verdict
        is_attack = (final_scores >= self.THRESHOLD).astype(int)
        attack_types = [self.ATTACK_LABELS.get(c, "Unknown") for c in rf_classes]

        return {
            "final_scores": final_scores,
            "is_attack": is_attack,
            "attack_types": attack_types,
            "rf_classes": rf_classes,
            "per_model_scores": {
                "isolation_forest": if_scores,
                "lstm": lstm_scores,
                "gnn": gnn_scores,
                "random_forest": rf_scores,
            },
        }


# ============================================================
# EVALUATION
# ============================================================

def evaluate_pipeline(pipeline, X, y_true, name="Test"):
    """Evaluate the full pipeline on a dataset."""
    results = pipeline.predict(X)
    y_pred = results["is_attack"]
    y_scores = results["final_scores"]

    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    auc = roc_auc_score(y_true, y_scores)
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0

    metrics = {
        "accuracy": round(acc, 4), "precision": round(prec, 4),
        "recall": round(rec, 4), "f1_score": round(f1, 4),
        "roc_auc": round(auc, 4), "false_positive_rate": round(fpr, 4),
        "true_positives": int(tp), "true_negatives": int(tn),
        "false_positives": int(fp), "false_negatives": int(fn),
    }

    return metrics, results, y_scores


def create_visualizations(y_true, y_scores, y_pred, per_model_scores, metrics):
    """Create 4-panel visualization of pipeline results."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("RINADS - Multi-Pass Pipeline Results", fontsize=14, fontweight="bold")

    # Plot 1: ROC curve comparison (all models + pipeline)
    for name, scores in per_model_scores.items():
        fpr_c, tpr_c, _ = roc_curve(y_true, scores)
        auc_val = roc_auc_score(y_true, scores)
        label_map = {
            "isolation_forest": "IF", "lstm": "LSTM",
            "gnn": "GNN", "random_forest": "RF"
        }
        axes[0, 0].plot(fpr_c, tpr_c, lw=1.5, alpha=0.7,
                        label=f"{label_map[name]} (AUC={auc_val:.3f})")

    fpr_c, tpr_c, _ = roc_curve(y_true, y_scores)
    axes[0, 0].plot(fpr_c, tpr_c, "k-", lw=2.5,
                    label=f"Pipeline (AUC={metrics['roc_auc']:.3f})")
    axes[0, 0].plot([0, 1], [0, 1], "k--", lw=0.5)
    axes[0, 0].set_xlabel("FPR"); axes[0, 0].set_ylabel("TPR")
    axes[0, 0].set_title("ROC Curves — All Models vs Pipeline")
    axes[0, 0].legend(fontsize=8); axes[0, 0].grid(True, alpha=0.3)

    # Plot 2: Confusion Matrix
    cm = confusion_matrix(y_true, y_pred)
    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[0, 1],
                xticklabels=["Normal", "Attack"], yticklabels=["Normal", "Attack"])
    axes[0, 1].set_xlabel("Predicted"); axes[0, 1].set_ylabel("Actual")
    axes[0, 1].set_title("Pipeline Confusion Matrix")

    # Plot 3: Model accuracy comparison
    model_names = ["Isolation\nForest", "LSTM\n+Attention", "GNN\n(GAT)", "Random\nForest", "PIPELINE\n(Combined)"]
    accuracies = [81.6, 97.9, 98.4, 99.3, metrics["accuracy"] * 100]
    colors = ["#ff6b6b", "#ffa726", "#66bb6a", "#42a5f5", "#ab47bc"]
    bars = axes[1, 0].bar(model_names, accuracies, color=colors, edgecolor="white", linewidth=1.5)
    axes[1, 0].set_ylabel("Accuracy (%)")
    axes[1, 0].set_title("Accuracy Comparison")
    axes[1, 0].set_ylim(75, 101)
    for bar, val in zip(bars, accuracies):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                        f"{val:.1f}%", ha="center", fontsize=9, fontweight="bold")
    axes[1, 0].grid(True, alpha=0.3, axis="y")

    # Plot 4: Per-model weights visualization
    weight_names = ["IF\n(10%)", "LSTM\n(25%)", "GNN\n(30%)", "RF\n(35%)"]
    weight_vals = [0.10, 0.25, 0.30, 0.35]
    wedges, texts, autotexts = axes[1, 1].pie(
        weight_vals, labels=weight_names, autopct="%1.0f%%",
        colors=["#ff6b6b", "#ffa726", "#66bb6a", "#42a5f5"],
        startangle=90, textprops={"fontsize": 10}
    )
    axes[1, 1].set_title("Model Weight Distribution")

    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "pipeline_results.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: pipeline_results.png")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print("  RINADS - MULTI-PASS DETECTION PIPELINE")
    print("  Combining 4 Models into One Decision Engine")
    print("=" * 60)
    start = time.time()

    # Load pipeline
    pipeline = RINADSPipeline()
    pipeline.load_models()

    # Load test data
    print("[PIPELINE] Loading test data...")
    test_df = pd.read_csv(os.path.join(SPLITS_DIR, "test.csv"),
                          engine="python", on_bad_lines="skip")
    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [c for c in test_df.columns if c not in label_cols]

    # Use a subset for local CPU testing (full test set is 378K)
    sample_size = min(50000, len(test_df))
    X_test = test_df[feature_cols].values[:sample_size]
    y_test = test_df["label_binary"].values[:sample_size]
    print(f"  Test samples: {sample_size:,}")
    print(f"  Attack ratio: {y_test.mean()*100:.1f}%\n")

    # Run pipeline
    metrics, results, y_scores = evaluate_pipeline(pipeline, X_test, y_test)

    # Print results
    print(f"\n{'='*60}")
    print(f"  PIPELINE RESULTS (on {sample_size:,} test flows)")
    print(f"{'='*60}")
    print(f"  Accuracy:  {metrics['accuracy']*100:.1f}%")
    print(f"  Precision: {metrics['precision']*100:.1f}%")
    print(f"  Recall:    {metrics['recall']*100:.1f}%")
    print(f"  F1:        {metrics['f1_score']:.4f}")
    print(f"  ROC-AUC:   {metrics['roc_auc']:.4f}")
    print(f"  FPR:       {metrics['false_positive_rate']*100:.2f}%")
    print(f"\n  Confusion Matrix:")
    print(f"                    Predicted Normal  Predicted Attack")
    print(f"  Actual Normal     {metrics['true_negatives']:>14,}  {metrics['false_positives']:>16,}")
    print(f"  Actual Attack     {metrics['false_negatives']:>14,}  {metrics['true_positives']:>16,}")

    # Compare with individual models
    print(f"\n  FINAL COMPARISON — Individual vs Pipeline:")
    print(f"    {'Model':<20} {'Accuracy':>10} {'Recall':>10} {'FPR':>10} {'ROC-AUC':>10}")
    print(f"    {'-'*60}")
    print(f"    {'Isolation Forest':<20} {'81.6%':>10} {'54.5%':>10} {'12.9%':>10} {'0.73':>10}")
    print(f"    {'LSTM+Attention':<20} {'97.9%':>10} {'96.2%':>10} {'1.8%':>10} {'0.9975':>10}")
    print(f"    {'GNN (GAT)':<20} {'98.4%':>10} {'93.7%':>10} {'0.6%':>10} {'0.9989':>10}")
    print(f"    {'Random Forest':<20} {'99.3%':>10} {'99.3%':>10} {'0.77%':>10} {'—':>10}")
    print(f"    {'-'*60}")
    print(f"    {'★ PIPELINE':<20} {metrics['accuracy']*100:>9.1f}% {metrics['recall']*100:>9.1f}% {metrics['false_positive_rate']*100:>9.2f}% {metrics['roc_auc']:>10.4f}")

    # Save results
    create_visualizations(y_true=y_test, y_scores=y_scores,
                          y_pred=results["is_attack"],
                          per_model_scores=results["per_model_scores"],
                          metrics=metrics)

    with open(os.path.join(RESULTS_DIR, "pipeline_results.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"  Saved: pipeline_results.json")

    elapsed = time.time() - start
    print(f"\n  Total pipeline time: {elapsed:.1f}s ({elapsed/60:.1f} min)")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
