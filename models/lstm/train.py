"""
RINADS - LSTM with Attention Training Script (Pass 2)
=======================================================

WHAT IS AN LSTM?
    LSTM = Long Short-Term Memory. It's a type of Recurrent Neural Network
    (RNN) designed to learn patterns in SEQUENCES of data.

    Think of reading a mystery novel: you remember clues from chapter 1
    that only make sense in chapter 10. A regular neural network reads
    each page independently and forgets everything. An LSTM reads
    page by page but REMEMBERS important details across the story.

    In RINADS, each "page" is a network flow. The LSTM reads sequences
    of 10 consecutive flows and learns:
    - "This pattern of flows over time indicates an SSH brute force"
    - "These gradually increasing packet sizes suggest a slow DDoS"
    - "This sudden behavioral change means possible infiltration"

HOW LSTM CELLS WORK (3 Gates):
    Every LSTM cell has 3 "gates" that control memory:

    1. FORGET GATE: "Should I forget old info?"
       - Reads current input + previous memory
       - Outputs 0 (forget) to 1 (keep) for each memory slot
       - Example: "That benign flow from 9 steps ago? Not important anymore."

    2. INPUT GATE: "What new info should I store?"
       - Decides which parts of the new input are worth remembering
       - Example: "This flow has unusual packet size — remember this!"

    3. OUTPUT GATE: "What should I report right now?"
       - Based on current memory, decides what to output
       - Example: "Based on the last 10 flows, anomaly score = 0.87"

WHAT IS ATTENTION?
    Attention lets the model FOCUS on the most important flows in a sequence.

    Example: In a sequence of 10 flows, flows 1-7 might be normal and
    flows 8-10 might show attack patterns. Without attention, the model
    gives equal weight to all 10. With attention, it learns: "Flow 8-10
    are the important ones — pay attention to THOSE!"

    It's like a highlighter for the LSTM — marking which parts of the
    sequence matter most for the final decision.

TRAINING APPROACH:
    We use a SAMPLED subset for CPU training efficiency:
    - 300K training sequences (from 1.76M flows)
    - 60K validation sequences
    - Full test set evaluation
    This keeps training under 30 minutes on CPU while still learning
    meaningful patterns. For production, you'd train on GPU with full data.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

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
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
    roc_curve,
)


# ============================================================
# CONFIGURATION
# ============================================================

SPLITS_DIR = r"d:\RINADS\data\splits"
MODEL_DIR = r"d:\RINADS\models\lstm"
RESULTS_DIR = os.path.join(MODEL_DIR, "results")

CONFIG = {
    # Sequence parameters
    "seq_length": 10,           # Number of consecutive flows per sequence
    "train_sample_size": 300000,  # Subsample for CPU training speed
    "val_sample_size": 60000,

    # Model architecture
    "input_size": 78,           # Number of features per flow
    "hidden_size": 64,          # LSTM hidden state size
    "num_layers": 2,            # Stacked LSTM layers (deeper = more abstract)
    "dropout": 0.3,             # Regularization (randomly disable 30% neurons)
    "use_attention": True,      # Enable attention mechanism

    # Training parameters
    "batch_size": 256,          # Samples per gradient update
    "epochs": 15,               # Full passes through the training data
    "learning_rate": 0.001,     # Step size for gradient descent
    "weight_decay": 1e-5,       # L2 regularization

    "random_seed": 42,
}


# ============================================================
# DATASET CLASS
# ============================================================

class FlowSequenceDataset(Dataset):
    """
    Converts flat flow data into sequences for LSTM.

    HOW SEQUENCES ARE CREATED (Sliding Window):
    Given flows: [F1, F2, F3, F4, F5, F6, F7, F8 ...]

    With seq_length=4:
        Sequence 1: [F1, F2, F3, F4] -> label of F4
        Sequence 2: [F2, F3, F4, F5] -> label of F5
        Sequence 3: [F3, F4, F5, F6] -> label of F6

    The sliding window moves 1 step at a time. Each sequence
    represents the "recent history" of a flow. The label comes
    from the LAST flow in the sequence (we're predicting the
    current flow based on its recent context).

    WHY THIS WORKS:
    A single SSH brute force attempt looks normal. But a sequence
    of [login, login, login, login, login] clearly shows brute
    force. The LSTM sees this PATTERN.
    """

    def __init__(self, features, labels, seq_length):
        self.seq_length = seq_length

        # Create sequences using sliding window
        n_sequences = len(features) - seq_length + 1
        self.sequences = []
        self.labels = []

        for i in range(n_sequences):
            seq = features[i : i + seq_length]
            label = labels[i + seq_length - 1]  # Label of last flow
            self.sequences.append(seq)
            self.labels.append(label)

        self.sequences = np.array(self.sequences, dtype=np.float32)
        self.labels = np.array(self.labels, dtype=np.float32)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return (
            torch.tensor(self.sequences[idx]),
            torch.tensor(self.labels[idx]),
        )


# ============================================================
# ATTENTION MECHANISM
# ============================================================

class Attention(nn.Module):
    """
    Attention mechanism for LSTM output.

    WITHOUT ATTENTION:
        LSTM outputs a hidden state for each of 10 time steps.
        We'd just use the LAST hidden state for prediction.
        Problem: early important flows get "forgotten."

    WITH ATTENTION:
        We compute a WEIGHT for each time step based on importance.
        The final representation is a WEIGHTED SUM of all hidden states.
        Important flows get high weights, irrelevant ones get low weights.

    HOW IT WORKS:
        1. Each hidden state goes through a small neural network
        2. This produces an "attention score" (how important is this step?)
        3. Scores are normalized with softmax (all sum to 1.0)
        4. Final output = weighted sum of hidden states

    EXAMPLE (sequence of 10 flows):
        Flows 1-7: normal traffic   -> attention weights: [0.02, 0.02, ...]
        Flows 8-10: attack begins   -> attention weights: [0.15, 0.25, 0.30]
        The model "focuses" on flows 8-10 for its decision.
    """

    def __init__(self, hidden_size):
        super().__init__()
        self.attention_linear = nn.Linear(hidden_size, 1)

    def forward(self, lstm_output):
        # lstm_output shape: (batch, seq_length, hidden_size)
        scores = self.attention_linear(lstm_output)  # (batch, seq, 1)
        weights = torch.softmax(scores, dim=1)       # Normalize across time
        # Weighted sum of all hidden states
        context = torch.sum(weights * lstm_output, dim=1)  # (batch, hidden)
        return context, weights.squeeze(-1)


# ============================================================
# LSTM MODEL
# ============================================================

class LSTMDetector(nn.Module):
    """
    LSTM + Attention binary anomaly detector.

    ARCHITECTURE:
        Input (78 features per flow)
          |
        LSTM Layer 1 (hidden_size=64)
          |  (captures low-level temporal patterns)
        LSTM Layer 2 (hidden_size=64)
          |  (captures high-level temporal patterns)
        Dropout (30% regularization)
          |
        Attention Layer (focus on important flows)
          |
        Fully Connected Layer (64 -> 32)
          |
        ReLU Activation (non-linearity)
          |
        Output Layer (32 -> 1) + Sigmoid
          |
        Anomaly Score (0.0 to 1.0)

    WHY 2 LSTM LAYERS?
        Layer 1 learns basic patterns: "packet size increasing"
        Layer 2 learns abstract patterns: "the PATTERN of increase
        matches DDoS ramp-up behavior"
        Like how in image recognition, layer 1 detects edges and
        layer 2 combines edges into shapes.
    """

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
            nn.Sigmoid(),  # Output between 0 and 1
        )

    def forward(self, x):
        # x shape: (batch_size, seq_length, input_size)
        lstm_out, _ = self.lstm(x)
        # lstm_out shape: (batch_size, seq_length, hidden_size)

        if self.attention:
            context, attn_weights = self.attention(lstm_out)
        else:
            context = lstm_out[:, -1, :]  # Use last time step
            attn_weights = None

        output = self.classifier(context)
        return output.squeeze(-1), attn_weights


# ============================================================
# DATA LOADING
# ============================================================

def load_and_prepare_data():
    """
    Load data and create sequence datasets.

    We subsample for CPU training:
    - Takes a contiguous block of flows (preserving temporal order!)
    - Creates sliding window sequences
    - Converts to PyTorch DataLoaders for batched training

    WHY CONTIGUOUS BLOCKS, NOT RANDOM SAMPLING?
    Because LSTM learns TEMPORAL patterns. If we randomly select
    flows, we destroy the time order. It would be like shuffling
    pages of a book — the story makes no sense.
    """
    print("\n[1/5] LOADING & PREPARING DATA")
    print("-" * 50)

    train_df = pd.read_csv(os.path.join(SPLITS_DIR, "train.csv"))
    val_df = pd.read_csv(os.path.join(SPLITS_DIR, "val.csv"))
    test_df = pd.read_csv(os.path.join(SPLITS_DIR, "test.csv"))

    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [c for c in train_df.columns if c not in label_cols]

    # Subsample for CPU training (take contiguous blocks)
    train_n = min(CONFIG["train_sample_size"], len(train_df))
    val_n = min(CONFIG["val_sample_size"], len(val_df))

    X_train = train_df[feature_cols].values[:train_n]
    y_train = train_df["label_binary"].values[:train_n]

    X_val = val_df[feature_cols].values[:val_n]
    y_val = val_df["label_binary"].values[:val_n]

    # Full test set for final evaluation
    X_test = test_df[feature_cols].values
    y_test = test_df["label_binary"].values

    print(f"  Train subset: {train_n:,} flows -> {train_n - CONFIG['seq_length'] + 1:,} sequences")
    print(f"  Val subset:   {val_n:,} flows -> {val_n - CONFIG['seq_length'] + 1:,} sequences")
    print(f"  Test (full):  {len(X_test):,} flows -> {len(X_test) - CONFIG['seq_length'] + 1:,} sequences")
    print(f"  Attack ratio (train): {y_train.mean()*100:.1f}%")

    # Create datasets
    print("  Creating sequences (sliding window)...")
    train_dataset = FlowSequenceDataset(X_train, y_train, CONFIG["seq_length"])
    val_dataset = FlowSequenceDataset(X_val, y_val, CONFIG["seq_length"])
    test_dataset = FlowSequenceDataset(X_test, y_test, CONFIG["seq_length"])

    # Create DataLoaders (handles batching and shuffling)
    train_loader = DataLoader(train_dataset, batch_size=CONFIG["batch_size"],
                              shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=CONFIG["batch_size"],
                            shuffle=False, num_workers=0)
    test_loader = DataLoader(test_dataset, batch_size=CONFIG["batch_size"],
                             shuffle=False, num_workers=0)

    print(f"  Train batches: {len(train_loader)}")
    print("  Data preparation complete!")

    return train_loader, val_loader, test_loader, len(test_dataset)


# ============================================================
# TRAINING LOOP
# ============================================================

def train_one_epoch(model, train_loader, criterion, optimizer, device, epoch):
    """
    Train for one epoch (one full pass through training data).

    WHAT HAPPENS IN EACH BATCH:
    1. FORWARD PASS:  Input flows -> Model predicts anomaly score
    2. LOSS:          Compare prediction vs true label (how wrong are we?)
    3. BACKWARD PASS: Calculate gradients (which weights caused the error?)
    4. UPDATE:        Adjust weights to reduce the error (gradient descent)
    5. REPEAT:        Next batch...

    After all batches = one epoch. We do 15 epochs total.
    Think of it like a student reviewing the textbook 15 times —
    each pass deepens understanding.
    """
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    for batch_idx, (sequences, labels) in enumerate(train_loader):
        sequences = sequences.to(device)
        labels = labels.to(device)

        # Forward pass
        predictions, _ = model(sequences)
        loss = criterion(predictions, labels)

        # Backward pass + optimize
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        # Track metrics
        total_loss += loss.item()
        predicted = (predictions >= 0.5).float()
        correct += (predicted == labels).sum().item()
        total += labels.size(0)

        if batch_idx % 200 == 0 and batch_idx > 0:
            print(f"    Batch {batch_idx}/{len(train_loader)}, "
                  f"Loss: {loss.item():.4f}, "
                  f"Acc: {correct/total*100:.1f}%")

    avg_loss = total_loss / len(train_loader)
    accuracy = correct / total
    return avg_loss, accuracy


def validate(model, val_loader, criterion, device):
    """Evaluate on validation set WITHOUT training (no gradient updates)."""
    model.eval()
    total_loss = 0
    correct = 0
    total = 0

    with torch.no_grad():  # Disable gradients for speed
        for sequences, labels in val_loader:
            sequences = sequences.to(device)
            labels = labels.to(device)

            predictions, _ = model(sequences)
            loss = criterion(predictions, labels)

            total_loss += loss.item()
            predicted = (predictions >= 0.5).float()
            correct += (predicted == labels).sum().item()
            total += labels.size(0)

    avg_loss = total_loss / len(val_loader)
    accuracy = correct / total
    return avg_loss, accuracy


# ============================================================
# EVALUATION
# ============================================================

def evaluate_full(model, test_loader, device):
    """Full evaluation with all metrics on the test set."""
    model.eval()
    all_preds = []
    all_scores = []
    all_labels = []

    with torch.no_grad():
        for sequences, labels in test_loader:
            sequences = sequences.to(device)
            predictions, _ = model(sequences)

            all_scores.extend(predictions.cpu().numpy())
            all_preds.extend((predictions >= 0.5).float().cpu().numpy())
            all_labels.extend(labels.numpy())

    y_true = np.array(all_labels)
    y_pred = np.array(all_preds)
    y_scores = np.array(all_scores)

    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_true, y_scores)

    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0

    results = {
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
        "total_samples": len(y_true),
    }

    return results, y_true, y_pred, y_scores


# ============================================================
# VISUALIZATION
# ============================================================

def create_visualizations(y_true, y_scores, y_pred, train_history, results):
    """Create 3 visualization panels."""
    os.makedirs(RESULTS_DIR, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("RINADS - LSTM with Attention (Pass 2) Results",
                 fontsize=14, fontweight="bold")

    # Plot 1: Training & Validation Loss over epochs
    epochs = range(1, len(train_history["train_loss"]) + 1)
    axes[0].plot(epochs, train_history["train_loss"], "b-o", label="Train Loss", markersize=3)
    axes[0].plot(epochs, train_history["val_loss"], "r-o", label="Val Loss", markersize=3)
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].set_title("Training Progress")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Plot 2: ROC Curve
    fpr_curve, tpr_curve, _ = roc_curve(y_true, y_scores)
    axes[1].plot(fpr_curve, tpr_curve, color="darkorange", lw=2,
                 label=f"ROC (AUC = {results['roc_auc']:.4f})")
    axes[1].plot([0, 1], [0, 1], "k--", lw=1, label="Random (AUC = 0.5)")
    axes[1].set_xlabel("False Positive Rate")
    axes[1].set_ylabel("True Positive Rate")
    axes[1].set_title("ROC Curve")
    axes[1].legend(loc="lower right")
    axes[1].grid(True, alpha=0.3)

    # Plot 3: Confusion Matrix
    cm = confusion_matrix(y_true, y_pred)
    sns.heatmap(cm, annot=True, fmt=",", cmap="Blues", ax=axes[2],
                xticklabels=["Normal", "Attack"],
                yticklabels=["Normal", "Attack"])
    axes[2].set_xlabel("Predicted")
    axes[2].set_ylabel("Actual")
    axes[2].set_title("Confusion Matrix")

    plt.tight_layout()
    plot_path = os.path.join(RESULTS_DIR, "lstm_results.png")
    plt.savefig(plot_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {plot_path}")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print("  RINADS - LSTM WITH ATTENTION TRAINING (PASS 2)")
    print("=" * 60)
    overall_start = time.time()

    # Set random seeds for reproducibility
    torch.manual_seed(CONFIG["random_seed"])
    np.random.seed(CONFIG["random_seed"])

    device = torch.device("cpu")  # CPU training
    print(f"  Device: {device}")

    # Step 1: Load and prepare data
    train_loader, val_loader, test_loader, test_size = load_and_prepare_data()

    # Step 2: Build model
    print("\n[2/5] BUILDING LSTM MODEL")
    print("-" * 50)
    model = LSTMDetector(CONFIG).to(device)

    # Count parameters
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  Architecture: LSTM ({CONFIG['num_layers']} layers) + Attention + Classifier")
    print(f"  Hidden size: {CONFIG['hidden_size']}")
    print(f"  Total parameters: {total_params:,}")
    print(f"  Trainable parameters: {trainable_params:,}")

    # Loss function and optimizer
    # BCELoss = Binary Cross Entropy -> for binary classification (normal vs attack)
    # We use pos_weight to handle class imbalance (like class_weight in RF)
    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=CONFIG["learning_rate"],
        weight_decay=CONFIG["weight_decay"],
    )

    # Step 3: Train
    print(f"\n[3/5] TRAINING ({CONFIG['epochs']} epochs)")
    print("-" * 50)

    train_history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
    best_val_loss = float("inf")

    for epoch in range(1, CONFIG["epochs"] + 1):
        epoch_start = time.time()

        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer, device, epoch)
        val_loss, val_acc = validate(model, val_loader, criterion, device)

        train_history["train_loss"].append(train_loss)
        train_history["val_loss"].append(val_loss)
        train_history["train_acc"].append(train_acc)
        train_history["val_acc"].append(val_acc)

        elapsed = time.time() - epoch_start

        print(f"  Epoch {epoch:2d}/{CONFIG['epochs']} | "
              f"Train Loss: {train_loss:.4f} Acc: {train_acc:.3f} | "
              f"Val Loss: {val_loss:.4f} Acc: {val_acc:.3f} | "
              f"Time: {elapsed:.0f}s")

        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            os.makedirs(MODEL_DIR, exist_ok=True)
            torch.save(model.state_dict(), os.path.join(MODEL_DIR, "lstm_model.pt"))
            print(f"    -> New best model saved (val_loss: {val_loss:.4f})")

    # Load best model for evaluation
    model.load_state_dict(torch.load(os.path.join(MODEL_DIR, "lstm_model.pt"), weights_only=True))

    # Step 4: Evaluate
    print(f"\n[4/5] EVALUATING ON TEST SET ({test_size:,} sequences)")
    print("-" * 50)

    results, y_true, y_pred, y_scores = evaluate_full(model, test_loader, device)

    print(f"  Accuracy:  {results['accuracy']*100:.1f}%")
    print(f"  Precision: {results['precision']*100:.1f}%")
    print(f"  Recall:    {results['recall']*100:.1f}%")
    print(f"  F1-Score:  {results['f1_score']:.4f}")
    print(f"  ROC-AUC:   {results['roc_auc']:.4f}")
    print(f"  FPR:       {results['false_positive_rate']*100:.1f}%")
    print(f"\n  Confusion Matrix:")
    print(f"                    Predicted Normal  Predicted Attack")
    print(f"  Actual Normal     {results['true_negatives']:>14,}  {results['false_positives']:>16,}")
    print(f"  Actual Attack     {results['false_negatives']:>14,}  {results['true_positives']:>16,}")

    # Step 5: Visualize & Save
    print(f"\n[5/5] SAVING RESULTS")
    print("-" * 50)

    create_visualizations(y_true, y_scores, y_pred, train_history, results)

    os.makedirs(RESULTS_DIR, exist_ok=True)
    results_path = os.path.join(RESULTS_DIR, "evaluation_results.json")
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Results saved: {results_path}")

    config_path = os.path.join(RESULTS_DIR, "training_config.json")
    with open(config_path, "w") as f:
        json.dump(CONFIG, f, indent=2)
    print(f"  Config saved: {config_path}")

    history_path = os.path.join(RESULTS_DIR, "training_history.json")
    with open(history_path, "w") as f:
        json.dump(train_history, f, indent=2)
    print(f"  History saved: {history_path}")

    elapsed = time.time() - overall_start
    print(f"\n{'=' * 60}")
    print(f"  TRAINING COMPLETE in {elapsed:.1f} seconds ({elapsed/60:.1f} min)")
    print(f"")
    print(f"  COMPARISON:")
    print(f"    {'Model':<20} {'Accuracy':>10} {'Recall':>10} {'FPR':>10}")
    print(f"    {'Isolation Forest':<20} {'81.6%':>10} {'54.5%':>10} {'12.9%':>10}")
    print(f"    {'Random Forest':<20} {'99.3%':>10} {'99.3%':>10} {'0.77%':>10}")
    print(f"    {'LSTM+Attention':<20} {results['accuracy']*100:>9.1f}% {results['recall']*100:>9.1f}% {results['false_positive_rate']*100:>9.1f}%")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
