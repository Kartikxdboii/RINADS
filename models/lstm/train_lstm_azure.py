"""
RINADS - LSTM with Attention Training Script (Azure ML - FULL DATA)
====================================================================
Upload this to Azure ML Studio Notebooks and run from terminal:
    python train_lstm_azure.py

Expected folder structure in Azure ML Studio:
    RINADS/
        data/
            train.csv
            val.csv
            test.csv
        train_lstm_azure.py   <-- this file
"""

import os
import json
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score, roc_curve,
)

# ============================================================
# AUTO-DETECT PATHS
# ============================================================
POSSIBLE_DATA_DIRS = [
    "./data", "../data", ".",
    "/home/azureuser/cloudfiles/code/data",
]

DATA_DIR = None
for d in POSSIBLE_DATA_DIRS:
    if os.path.exists(os.path.join(d, "train.csv")):
        DATA_DIR = d
        break

if DATA_DIR is None:
    print("ERROR: Cannot find train.csv. Searching...")
    for root, dirs, files in os.walk("/home/azureuser/cloudfiles/code"):
        for f in files:
            if f == "train.csv":
                print(f"  FOUND: {os.path.join(root, f)}")
    print("\nUpdate DATA_DIR in this script with the correct path.")
    exit(1)

RESULTS_DIR = "./lstm_results"
os.makedirs(RESULTS_DIR, exist_ok=True)

# ============================================================
# CONFIGURATION — FULL DATASET, NO SUBSAMPLING
# ============================================================
CONFIG = {
    "seq_length": 10,
    "input_size": 78,
    "hidden_size": 64,
    "num_layers": 2,
    "dropout": 0.3,
    "use_attention": True,
    "batch_size": 512,       # Larger batches for faster training
    "epochs": 15,
    "learning_rate": 0.001,
    "weight_decay": 1e-5,
    "random_seed": 42,
    "num_workers": 4,
}

# ============================================================
# MEMORY-EFFICIENT DATASET (loads sequences on-the-fly)
# ============================================================
class FlowSequenceDataset(Dataset):
    """
    Instead of pre-computing ALL sequences (would need ~55GB RAM),
    this stores the flat data and creates sequences ON DEMAND.
    Only the current batch's sequences exist in memory at any time.
    """
    def __init__(self, features, labels, seq_length):
        self.features = features.astype(np.float32)
        self.labels = labels.astype(np.float32)
        self.seq_length = seq_length
        self.n_sequences = len(features) - seq_length + 1

    def __len__(self):
        return self.n_sequences

    def __getitem__(self, idx):
        seq = self.features[idx : idx + self.seq_length]
        label = self.labels[idx + self.seq_length - 1]
        return torch.from_numpy(seq), torch.tensor(label)

# ============================================================
# ATTENTION
# ============================================================
class Attention(nn.Module):
    def __init__(self, hidden_size):
        super().__init__()
        self.attention_linear = nn.Linear(hidden_size, 1)

    def forward(self, lstm_output):
        scores = self.attention_linear(lstm_output)
        weights = torch.softmax(scores, dim=1)
        context = torch.sum(weights * lstm_output, dim=1)
        return context, weights.squeeze(-1)

# ============================================================
# LSTM MODEL
# ============================================================
class LSTMDetector(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=config["input_size"],
            hidden_size=config["hidden_size"],
            num_layers=config["num_layers"],
            batch_first=True,
            dropout=config["dropout"] if config["num_layers"] > 1 else 0,
        )
        self.attention = Attention(config["hidden_size"]) if config["use_attention"] else None
        self.classifier = nn.Sequential(
            nn.Linear(config["hidden_size"], 32),
            nn.ReLU(),
            nn.Dropout(config["dropout"]),
            nn.Linear(32, 1),
            nn.Sigmoid(),
        )

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        if self.attention:
            context, attn_weights = self.attention(lstm_out)
        else:
            context = lstm_out[:, -1, :]
            attn_weights = None
        output = self.classifier(context)
        return output.squeeze(-1), attn_weights

# ============================================================
# TRAINING FUNCTIONS
# ============================================================
def train_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total_loss, correct, total = 0, 0, 0
    for batch_idx, (seqs, labels) in enumerate(loader):
        seqs, labels = seqs.to(device), labels.to(device)
        preds, _ = model(seqs)
        loss = criterion(preds, labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        correct += ((preds >= 0.5).float() == labels).sum().item()
        total += labels.size(0)
        if batch_idx % 500 == 0 and batch_idx > 0:
            print(f"    Batch {batch_idx}/{len(loader)} Loss:{loss.item():.4f} Acc:{correct/total*100:.1f}%")
    return total_loss / len(loader), correct / total

def validate(model, loader, criterion, device):
    model.eval()
    total_loss, correct, total = 0, 0, 0
    with torch.no_grad():
        for seqs, labels in loader:
            seqs, labels = seqs.to(device), labels.to(device)
            preds, _ = model(seqs)
            loss = criterion(preds, labels)
            total_loss += loss.item()
            correct += ((preds >= 0.5).float() == labels).sum().item()
            total += labels.size(0)
    return total_loss / len(loader), correct / total

def evaluate_full(model, loader, device):
    model.eval()
    all_preds, all_scores, all_labels = [], [], []
    with torch.no_grad():
        for seqs, labels in loader:
            seqs = seqs.to(device)
            preds, _ = model(seqs)
            all_scores.extend(preds.cpu().numpy())
            all_preds.extend((preds >= 0.5).float().cpu().numpy())
            all_labels.extend(labels.numpy())
    y_true, y_pred, y_scores = np.array(all_labels), np.array(all_preds), np.array(all_scores)
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    auc = roc_auc_score(y_true, y_scores)
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    return {
        "accuracy": round(acc, 4), "precision": round(prec, 4),
        "recall": round(rec, 4), "f1_score": round(f1, 4),
        "roc_auc": round(auc, 4), "false_positive_rate": round(fpr, 4),
        "true_positives": int(tp), "true_negatives": int(tn),
        "false_positives": int(fp), "false_negatives": int(fn),
        "total_samples": len(y_true),
    }, y_true, y_pred, y_scores

# ============================================================
# MAIN
# ============================================================
def main():
    print("=" * 60)
    print("  RINADS - LSTM WITH ATTENTION (PASS 2) - AZURE")
    print("  FULL DATASET TRAINING")
    print("=" * 60)
    start_time = time.time()
    torch.manual_seed(CONFIG["random_seed"])
    np.random.seed(CONFIG["random_seed"])
    device = torch.device("cpu")
    cores = os.cpu_count()
    torch.set_num_threads(cores)
    print(f"  Device: {device} ({cores} cores)")
    print(f"  Data dir: {os.path.abspath(DATA_DIR)}")

    # Load ALL data
    print("\n[1/5] LOADING FULL DATASET")
    print("-" * 50)
    t = time.time()
    train_df = pd.read_csv(os.path.join(DATA_DIR, "train.csv"), engine="python", on_bad_lines="skip")
    val_df = pd.read_csv(os.path.join(DATA_DIR, "val.csv"), engine="python", on_bad_lines="skip")
    test_df = pd.read_csv(os.path.join(DATA_DIR, "test.csv"), engine="python", on_bad_lines="skip")
    print(f"  Loaded in {time.time()-t:.0f}s")

    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [c for c in train_df.columns if c not in label_cols]

    # USE ALL DATA — no subsampling
    X_train = train_df[feature_cols].values
    y_train = train_df["label_binary"].values
    X_val = val_df[feature_cols].values
    y_val = val_df["label_binary"].values
    X_test = test_df[feature_cols].values
    y_test = test_df["label_binary"].values

    # Free memory
    del train_df, val_df, test_df

    print(f"  Train: {len(X_train):,}  Val: {len(X_val):,}  Test: {len(X_test):,}")
    print(f"  Features: {len(feature_cols)}  Attack ratio: {y_train.mean()*100:.1f}%")

    # Create efficient datasets (on-the-fly sequence loading)
    print("  Creating sequence datasets (memory-efficient)...")
    train_ds = FlowSequenceDataset(X_train, y_train, CONFIG["seq_length"])
    val_ds = FlowSequenceDataset(X_val, y_val, CONFIG["seq_length"])
    test_ds = FlowSequenceDataset(X_test, y_test, CONFIG["seq_length"])

    train_loader = DataLoader(train_ds, batch_size=CONFIG["batch_size"],
                              shuffle=True, num_workers=CONFIG["num_workers"], pin_memory=True)
    val_loader = DataLoader(val_ds, batch_size=CONFIG["batch_size"],
                            shuffle=False, num_workers=CONFIG["num_workers"], pin_memory=True)
    test_loader = DataLoader(test_ds, batch_size=CONFIG["batch_size"],
                             shuffle=False, num_workers=CONFIG["num_workers"], pin_memory=True)
    print(f"  Sequences: train={len(train_ds):,} val={len(val_ds):,} test={len(test_ds):,}")
    print(f"  Batches per epoch: {len(train_loader):,}")

    # Build model
    print("\n[2/5] BUILDING MODEL")
    print("-" * 50)
    model = LSTMDetector(CONFIG).to(device)
    params = sum(p.numel() for p in model.parameters())
    print(f"  Architecture: LSTM(2 layers, 64 hidden) + Attention + Classifier")
    print(f"  Parameters: {params:,}")

    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=CONFIG["learning_rate"],
                                 weight_decay=CONFIG["weight_decay"])

    # Train
    print(f"\n[3/5] TRAINING ({CONFIG['epochs']} epochs on FULL data)")
    print("-" * 50)
    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
    best_val_loss = float("inf")

    for epoch in range(1, CONFIG["epochs"] + 1):
        t = time.time()
        tl, ta = train_one_epoch(model, train_loader, criterion, optimizer, device)
        vl, va = validate(model, val_loader, criterion, device)
        history["train_loss"].append(tl)
        history["val_loss"].append(vl)
        history["train_acc"].append(ta)
        history["val_acc"].append(va)
        elapsed = time.time() - t
        print(f"  Epoch {epoch:2d}/{CONFIG['epochs']} | "
              f"TrLoss:{tl:.4f} TrAcc:{ta:.3f} | "
              f"VlLoss:{vl:.4f} VlAcc:{va:.3f} | {elapsed:.0f}s")
        if vl < best_val_loss:
            best_val_loss = vl
            torch.save(model.state_dict(), os.path.join(RESULTS_DIR, "lstm_model.pt"))
            print(f"    -> Best model saved")

    # Evaluate
    model.load_state_dict(torch.load(os.path.join(RESULTS_DIR, "lstm_model.pt"), weights_only=True))
    print(f"\n[4/5] EVALUATING ON FULL TEST SET ({len(test_ds):,} sequences)")
    print("-" * 50)
    results, y_true, y_pred, y_scores = evaluate_full(model, test_loader, device)
    print(f"  Accuracy:  {results['accuracy']*100:.1f}%")
    print(f"  Precision: {results['precision']*100:.1f}%")
    print(f"  Recall:    {results['recall']*100:.1f}%")
    print(f"  F1:        {results['f1_score']:.4f}")
    print(f"  ROC-AUC:   {results['roc_auc']:.4f}")
    print(f"  FPR:       {results['false_positive_rate']*100:.1f}%")
    print(f"\n  Confusion Matrix:")
    print(f"                    Predicted Normal  Predicted Attack")
    print(f"  Actual Normal     {results['true_negatives']:>14,}  {results['false_positives']:>16,}")
    print(f"  Actual Attack     {results['false_negatives']:>14,}  {results['true_positives']:>16,}")

    # Visualize
    print(f"\n[5/5] SAVING RESULTS")
    print("-" * 50)
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("RINADS - LSTM with Attention (Pass 2) - Full Dataset", fontsize=14, fontweight="bold")

    axes[0].plot(history["train_loss"], "b-o", label="Train", markersize=3)
    axes[0].plot(history["val_loss"], "r-o", label="Val", markersize=3)
    axes[0].set_xlabel("Epoch"); axes[0].set_ylabel("Loss")
    axes[0].set_title("Training Progress"); axes[0].legend(); axes[0].grid(True, alpha=0.3)

    fpr_c, tpr_c, _ = roc_curve(y_true, y_scores)
    axes[1].plot(fpr_c, tpr_c, "darkorange", lw=2, label=f"AUC={results['roc_auc']:.4f}")
    axes[1].plot([0,1],[0,1],"k--"); axes[1].set_xlabel("FPR"); axes[1].set_ylabel("TPR")
    axes[1].set_title("ROC Curve"); axes[1].legend(); axes[1].grid(True, alpha=0.3)

    cm = confusion_matrix(y_true, y_pred)
    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[2],
                xticklabels=["Normal","Attack"], yticklabels=["Normal","Attack"])
    axes[2].set_xlabel("Predicted"); axes[2].set_ylabel("Actual")
    axes[2].set_title("Confusion Matrix")

    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "lstm_results.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: lstm_results.png")

    with open(os.path.join(RESULTS_DIR, "evaluation_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(RESULTS_DIR, "training_config.json"), "w") as f:
        json.dump(CONFIG, f, indent=2)
    with open(os.path.join(RESULTS_DIR, "training_history.json"), "w") as f:
        json.dump(history, f, indent=2)
    print(f"  All results saved to: {os.path.abspath(RESULTS_DIR)}/")

    total = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"  TRAINING COMPLETE in {total:.0f}s ({total/60:.1f} min)")
    print(f"")
    print(f"  COMPARISON:")
    print(f"    {'Model':<20} {'Accuracy':>10} {'Recall':>10} {'FPR':>10}")
    print(f"    {'Isolation Forest':<20} {'81.6%':>10} {'54.5%':>10} {'12.9%':>10}")
    print(f"    {'Random Forest':<20} {'99.3%':>10} {'99.3%':>10} {'0.77%':>10}")
    print(f"    {'LSTM+Attention':<20} {results['accuracy']*100:>9.1f}% {results['recall']*100:>9.1f}% {results['false_positive_rate']*100:>9.1f}%")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
