"""
RINADS - Graph Neural Network Training Script (Pass 3)
Azure ML Version - FULL DATASET
========================================================
Upload this to Azure ML Studio and run:
    cd RINADS
    python train_gnn_azure.py

WHAT IS A GRAPH NEURAL NETWORK (GNN)?
    A GNN analyzes data that has RELATIONSHIPS between items.
    While LSTM sees flows over TIME, GNN sees flows as a NETWORK.

    Think of social media:
    - A regular neural network looks at each person's profile independently
    - A GNN looks at who is FRIENDS with whom — people in the same
      friend group tend to share interests

    In RINADS:
    - A regular model looks at each flow independently
    - The GNN connects flows that target the SAME destination port
      and asks: "Are many flows targeting port 80 simultaneously?
      Are they coming from different sources? That's coordinated!"

HOW OUR GNN WORKS:
    1. Take a batch of flows (e.g., 256 flows)
    2. Build a GRAPH: connect flows that share the same destination port
       (they're talking to the same service)
    3. GRAPH ATTENTION: each flow "looks at" its neighbors and computes
       attention scores — which neighbors are most relevant?
    4. MESSAGE PASSING: each flow updates its representation by
       aggregating information from its relevant neighbors
    5. CLASSIFICATION: final representation → normal or attack

    Example: If 50 flows all target port 80 with large packets,
    each flow alone looks normal. But after message passing, each
    flow "knows" that 49 other similar flows exist — coordinated attack!

GRAPH ATTENTION (GAT):
    Not all neighbors are equally important. GAT learns to assign
    different ATTENTION WEIGHTS to different neighbors.

    Example: Flow A targets port 80 with normal packet size.
    Its neighbors:
    - Flow B: port 80, huge packets  → attention: 0.8 (very relevant!)
    - Flow C: port 80, small packets → attention: 0.2 (less relevant)
    Flow A's updated representation emphasizes the similarity to
    the high-volume flow B, making the attack pattern clearer.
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
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score, roc_curve,
)

# ============================================================
# AUTO-DETECT PATHS
# ============================================================
POSSIBLE_DATA_DIRS = ["./data", "../data", "."]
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
    exit(1)

RESULTS_DIR = "./gnn_results"
os.makedirs(RESULTS_DIR, exist_ok=True)

# ============================================================
# CONFIGURATION
# ============================================================
CONFIG = {
    "input_size": 78,
    "hidden_size": 64,
    "num_heads": 4,         # Multi-head attention (4 different perspectives)
    "dropout": 0.3,
    "batch_size": 256,      # Flows per mini-graph
    "epochs": 15,
    "learning_rate": 0.001,
    "weight_decay": 1e-5,
    "random_seed": 42,
    "num_workers": 4,
    "dest_port_col_idx": 0, # Index of 'Destination Port' in features
}


# ============================================================
# GRAPH CONSTRUCTION
# ============================================================

def build_adjacency(features, batch_size):
    """
    Build adjacency matrix for a batch of flows.

    STRATEGY: Connect flows that share the same destination port.
    Why? Flows targeting the same port are talking to the same service.
    In a DDoS attack, many flows converge on the same port.

    If two flows have the same destination port value, they're connected.
    This creates clusters of flows per service (port 80 cluster,
    port 22 cluster, etc.).

    For efficiency, we also add self-loops (each node connects to itself)
    so the node keeps its own information during message passing.
    """
    # Destination port is the first feature column (index 0)
    dest_ports = features[:, CONFIG["dest_port_col_idx"]]

    # Build adjacency: connect flows with same destination port
    # Using broadcasting for efficiency
    adj = (dest_ports.unsqueeze(0) == dest_ports.unsqueeze(1)).float()

    # Add self-loops
    adj = adj + torch.eye(adj.size(0))
    adj = (adj > 0).float()

    return adj


# ============================================================
# GRAPH ATTENTION LAYER (GAT)
# ============================================================

class GraphAttentionLayer(nn.Module):
    """
    Graph Attention Network (GAT) Layer — implemented from scratch.

    Uses ADDITIVE ATTENTION (more efficient than concatenation):
    score(i,j) = LeakyReLU( a_left^T * h_i + a_right^T * h_j )

    This avoids constructing the O(B^2) pairwise feature matrix,
    making it faster and more memory-efficient.
    """

    def __init__(self, in_features, out_features, num_heads=4, dropout=0.3):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = out_features // num_heads

        # Linear transformation for each head
        self.W = nn.Linear(in_features, out_features, bias=False)

        # Separate attention vectors for source and target nodes
        self.attn_left = nn.Parameter(torch.zeros(1, num_heads, self.head_dim))
        self.attn_right = nn.Parameter(torch.zeros(1, num_heads, self.head_dim))
        nn.init.xavier_uniform_(self.attn_left)
        nn.init.xavier_uniform_(self.attn_right)

        self.leaky_relu = nn.LeakyReLU(0.2)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x, adj):
        """
        x: (B, in_features) — node features
        adj: (B, B) — adjacency matrix
        """
        B = x.size(0)

        # Transform features: (B, out_features) -> (B, heads, head_dim)
        h = self.W(x).view(B, self.num_heads, self.head_dim)

        # Additive attention scores
        # score_left: how important is node i as a SOURCE? (B, heads, 1)
        # score_right: how important is node j as a TARGET? (B, heads, 1)
        score_left = (h * self.attn_left).sum(dim=-1, keepdim=True)   # (B, heads, 1)
        score_right = (h * self.attn_right).sum(dim=-1, keepdim=True) # (B, heads, 1)

        # Pairwise scores via broadcasting: (B, heads, 1) + (1, heads, B)
        scores = score_left + score_right.permute(1, 0, 2).reshape(1, self.num_heads, B)
        scores = self.leaky_relu(scores)  # (B, heads, B)

        # Mask: only attend to connected nodes (same dest port)
        mask = adj.unsqueeze(1)  # (B, 1, B)
        scores = scores.masked_fill(mask == 0, float("-inf"))

        # Softmax over neighbors
        attn_weights = F.softmax(scores, dim=-1)  # (B, heads, B)
        attn_weights = self.dropout(attn_weights)

        # Aggregate: weighted sum of neighbor features
        # attn_weights: (B, heads, B) @ h: (B, heads, dim) -> need h as (heads, B, dim)
        h_t = h.permute(1, 0, 2)  # (heads, B, dim)
        out = torch.bmm(attn_weights.permute(1, 0, 2), h_t)  # (heads, B, dim)
        out = out.permute(1, 0, 2).reshape(B, -1)  # (B, out_features)

        return out, attn_weights.mean(dim=1)  # Average attention across heads



# ============================================================
# GNN MODEL
# ============================================================

class GNNDetector(nn.Module):
    """
    GNN-based anomaly detector.

    ARCHITECTURE:
        Input (78 features per flow)
          |
        Linear Projection (78 -> 64)
          |
        Graph Attention Layer (64 -> 64, 4 heads)
          |  (each flow now has info from its graph neighbors)
        Layer Normalization + Residual Connection
          |
        Graph Attention Layer (64 -> 64, 4 heads)
          |  (second round of message passing — deeper understanding)
        Layer Normalization + Residual Connection
          |
        Classifier (64 -> 32 -> 1 + Sigmoid)
          |
        Anomaly Score (0.0 to 1.0)

    WHY 2 GAT LAYERS?
        Layer 1: Each flow learns about its DIRECT neighbors
        Layer 2: Each flow learns about neighbors-of-neighbors
        (2-hop information propagation)

    RESIDUAL CONNECTIONS:
        Add the input back to the output: output = GAT(input) + input
        This prevents the "over-smoothing" problem where all nodes
        converge to the same representation after too many layers.
    """

    def __init__(self, config):
        super().__init__()

        self.input_proj = nn.Linear(config["input_size"], config["hidden_size"])

        self.gat1 = GraphAttentionLayer(
            config["hidden_size"], config["hidden_size"],
            num_heads=config["num_heads"], dropout=config["dropout"]
        )
        self.norm1 = nn.LayerNorm(config["hidden_size"])

        self.gat2 = GraphAttentionLayer(
            config["hidden_size"], config["hidden_size"],
            num_heads=config["num_heads"], dropout=config["dropout"]
        )
        self.norm2 = nn.LayerNorm(config["hidden_size"])

        self.classifier = nn.Sequential(
            nn.Linear(config["hidden_size"], 32),
            nn.ReLU(),
            nn.Dropout(config["dropout"]),
            nn.Linear(32, 1),
            nn.Sigmoid(),
        )

    def forward(self, x, adj):
        # Project input
        h = F.relu(self.input_proj(x))

        # GAT Layer 1 + residual
        h1, attn1 = self.gat1(h, adj)
        h = self.norm1(F.relu(h1) + h)

        # GAT Layer 2 + residual
        h2, attn2 = self.gat2(h, adj)
        h = self.norm2(F.relu(h2) + h)

        # Classify
        out = self.classifier(h).squeeze(-1)
        return out, attn2


# ============================================================
# DATASET
# ============================================================

class FlowGraphDataset(Dataset):
    """
    Returns batches of flows that form mini-graphs.
    Each batch becomes a complete graph where connected nodes
    share the same destination port.
    """
    def __init__(self, features, labels, batch_size):
        self.features = features.astype(np.float32)
        self.labels = labels.astype(np.float32)
        self.batch_size = batch_size
        self.n_batches = len(features) // batch_size

    def __len__(self):
        return self.n_batches

    def __getitem__(self, idx):
        start = idx * self.batch_size
        end = start + self.batch_size
        return (
            torch.tensor(self.features[start:end]),
            torch.tensor(self.labels[start:end]),
        )


# ============================================================
# TRAINING & EVALUATION
# ============================================================

def train_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total_loss, correct, total = 0, 0, 0
    for batch_idx, (features, labels) in enumerate(loader):
        features, labels = features.squeeze(0).to(device), labels.squeeze(0).to(device)

        # Build graph for this batch
        adj = build_adjacency(features, len(features))

        # Forward
        preds, _ = model(features, adj)
        loss = criterion(preds, labels)

        # Backward
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        correct += ((preds >= 0.5).float() == labels).sum().item()
        total += labels.size(0)

        if batch_idx % 1000 == 0 and batch_idx > 0:
            print(f"    Batch {batch_idx}/{len(loader)} Loss:{loss.item():.4f} Acc:{correct/total*100:.1f}%")

    return total_loss / len(loader), correct / total


def validate(model, loader, criterion, device):
    model.eval()
    total_loss, correct, total = 0, 0, 0
    with torch.no_grad():
        for features, labels in loader:
            features, labels = features.squeeze(0).to(device), labels.squeeze(0).to(device)
            adj = build_adjacency(features, len(features))
            preds, _ = model(features, adj)
            loss = criterion(preds, labels)
            total_loss += loss.item()
            correct += ((preds >= 0.5).float() == labels).sum().item()
            total += labels.size(0)
    return total_loss / len(loader), correct / total


def evaluate_full(model, loader, device):
    model.eval()
    all_preds, all_scores, all_labels = [], [], []
    with torch.no_grad():
        for features, labels in loader:
            features, labels = features.squeeze(0).to(device), labels.squeeze(0).to(device)
            adj = build_adjacency(features, len(features))
            preds, _ = model(features, adj)
            all_scores.extend(preds.cpu().numpy())
            all_preds.extend((preds >= 0.5).float().cpu().numpy())
            all_labels.extend(labels.cpu().numpy())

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
    print("  RINADS - GRAPH NEURAL NETWORK (PASS 3) - AZURE")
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

    # Load data
    print("\n[1/5] LOADING FULL DATASET")
    print("-" * 50)
    t = time.time()
    train_df = pd.read_csv(os.path.join(DATA_DIR, "train.csv"), engine="python", on_bad_lines="skip")
    val_df = pd.read_csv(os.path.join(DATA_DIR, "val.csv"), engine="python", on_bad_lines="skip")
    test_df = pd.read_csv(os.path.join(DATA_DIR, "test.csv"), engine="python", on_bad_lines="skip")
    print(f"  Loaded in {time.time()-t:.0f}s")

    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [c for c in train_df.columns if c not in label_cols]

    X_train = train_df[feature_cols].values
    y_train = train_df["label_binary"].values
    X_val = val_df[feature_cols].values
    y_val = val_df["label_binary"].values
    X_test = test_df[feature_cols].values
    y_test = test_df["label_binary"].values
    del train_df, val_df, test_df

    print(f"  Train: {len(X_train):,}  Val: {len(X_val):,}  Test: {len(X_test):,}")
    print(f"  Features: {len(feature_cols)}")
    print(f"  Destination Port column index: {CONFIG['dest_port_col_idx']}")
    print(f"  Destination Port name: {feature_cols[CONFIG['dest_port_col_idx']]}")

    # Create datasets
    bs = CONFIG["batch_size"]
    train_ds = FlowGraphDataset(X_train, y_train, bs)
    val_ds = FlowGraphDataset(X_val, y_val, bs)
    test_ds = FlowGraphDataset(X_test, y_test, bs)

    train_loader = DataLoader(train_ds, batch_size=1, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=1, shuffle=False, num_workers=0)
    test_loader = DataLoader(test_ds, batch_size=1, shuffle=False, num_workers=0)
    print(f"  Mini-graphs: train={len(train_ds):,} val={len(val_ds):,} test={len(test_ds):,}")

    # Build model
    print("\n[2/5] BUILDING GNN MODEL")
    print("-" * 50)
    model = GNNDetector(CONFIG).to(device)
    params = sum(p.numel() for p in model.parameters())
    print(f"  Architecture: Input -> GAT(4 heads) -> GAT(4 heads) -> Classifier")
    print(f"  Parameters: {params:,}")

    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=CONFIG["learning_rate"],
                                 weight_decay=CONFIG["weight_decay"])

    # Train
    print(f"\n[3/5] TRAINING ({CONFIG['epochs']} epochs)")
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
            torch.save(model.state_dict(), os.path.join(RESULTS_DIR, "gnn_model.pt"))
            print(f"    -> Best model saved")

    # Evaluate
    model.load_state_dict(torch.load(os.path.join(RESULTS_DIR, "gnn_model.pt"), weights_only=True))
    print(f"\n[4/5] EVALUATING ON TEST SET")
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
    fig.suptitle("RINADS - GNN (Pass 3) - Full Dataset", fontsize=14, fontweight="bold")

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
    plt.savefig(os.path.join(RESULTS_DIR, "gnn_results.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: gnn_results.png")

    with open(os.path.join(RESULTS_DIR, "evaluation_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(RESULTS_DIR, "training_config.json"), "w") as f:
        json.dump(CONFIG, f, indent=2)
    with open(os.path.join(RESULTS_DIR, "training_history.json"), "w") as f:
        json.dump(history, f, indent=2)

    total = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"  TRAINING COMPLETE in {total:.0f}s ({total/60:.1f} min)")
    print(f"")
    print(f"  ALL 4 MODELS COMPARISON:")
    print(f"    {'Model':<20} {'Accuracy':>10} {'Recall':>10} {'FPR':>10}")
    print(f"    {'Isolation Forest':<20} {'81.6%':>10} {'54.5%':>10} {'12.9%':>10}")
    print(f"    {'LSTM+Attention':<20} {'97.9%':>10} {'96.2%':>10} {'1.8%':>10}")
    print(f"    {'GNN (GAT)':<20} {results['accuracy']*100:>9.1f}% {results['recall']*100:>9.1f}% {results['false_positive_rate']*100:>9.1f}%")
    print(f"    {'Random Forest':<20} {'99.3%':>10} {'99.3%':>10} {'0.77%':>10}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
