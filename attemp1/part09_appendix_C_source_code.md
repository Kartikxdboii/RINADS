# APPENDIX C

# SOURCE CODE LISTINGS

This appendix contains annotated listings of the critical source code modules that constitute the RINADS system.

---

## C.1 Detection Pipeline Core — `pipeline/detection_pipeline.py` (Key Excerpts)

### C.1.1 Pipeline Initialization and Model Loading

```python
class RINADSPipeline:
    """
    RINADS Multi-Pass Detection Pipeline.
    
    Combines four specialized ML models for comprehensive
    network intrusion detection:
      Pass 1: Isolation Forest (Statistical Anomaly)
      Pass 2: LSTM + Attention (Temporal Patterns)
      Pass 3: GNN/GAT (Graph-based Coordination)
      Pass 4: Random Forest (Supervised Classification)
    """
    
    MODEL_WEIGHTS = {
        "isolation_forest": 0.10,
        "lstm": 0.25,
        "gnn": 0.30,
        "random_forest": 0.35,
    }
    
    LABEL_MAP = {
        0: "BENIGN", 1: "Bot", 2: "DDoS",
        3: "DoS GoldenEye", 4: "DoS Hulk",
        5: "DoS Slowhttptest", 6: "DoS Slowloris",
        7: "FTP-Patator", 8: "Heartbleed",
        9: "Infiltration", 10: "PortScan",
        11: "SSH-Patator",
        12: "Web Attack - Brute Force",
        13: "Web Attack - SQL Injection",
        14: "Web Attack - XSS",
    }
    
    def load_models(self):
        """Load all trained models from disk."""
        # Isolation Forest (scikit-learn joblib)
        self.if_model = joblib.load(
            "models/isolation_forest/isolation_forest_model.joblib"
        )
        
        # LSTM (PyTorch)
        self.lstm_model = LSTMAttentionNet(
            input_size=78, hidden_size=64,
            num_layers=2, dropout=0.3
        )
        self.lstm_model.load_state_dict(
            torch.load("models/lstm/lstm_model.pt",
                        map_location="cpu")
        )
        self.lstm_model.eval()
        
        # GNN (PyTorch)
        self.gnn_model = FlowGATNet(
            input_dim=78, hidden_dim=64,
            num_heads=4, dropout=0.3
        )
        self.gnn_model.load_state_dict(
            torch.load("models/gnn/gnn_model.pt",
                        map_location="cpu")
        )
        self.gnn_model.eval()
        
        # Random Forest (scikit-learn joblib)
        self.rf_model = joblib.load(
            "models/random_forest/random_forest_model.joblib"
        )
```

### C.1.2 Weighted Score Aggregation

```python
def predict(self, X):
    """
    Run all 4 passes and combine scores.
    
    Args:
        X: numpy array of shape (n_flows, 78), normalized [0,1]
    
    Returns:
        dict with is_attack, final_scores, per_model_scores,
        attack_types, confidences
    """
    # Pass 1: Isolation Forest
    raw_if = self.if_model.decision_function(X)
    scores_if = 1 - self._normalize_scores(raw_if)
    
    # Pass 2: LSTM with Attention
    scores_lstm = self._predict_lstm(X)
    
    # Pass 3: GNN (GAT)
    scores_gnn = self._predict_gnn(X)
    
    # Pass 4: Random Forest
    rf_proba = self.rf_model.predict_proba(X)
    scores_rf = 1 - rf_proba[:, 0]  # 1 - P(BENIGN)
    rf_classes = self.rf_model.predict(X)
    
    # Weighted combination
    final_scores = (
        self.MODEL_WEIGHTS["isolation_forest"] * scores_if +
        self.MODEL_WEIGHTS["lstm"] * scores_lstm +
        self.MODEL_WEIGHTS["gnn"] * scores_gnn +
        self.MODEL_WEIGHTS["random_forest"] * scores_rf
    )
    
    # Threshold
    is_attack = (final_scores >= 0.5).astype(int)
    
    return {
        "is_attack": is_attack,
        "final_scores": final_scores,
        "per_model_scores": {
            "isolation_forest": scores_if,
            "lstm": scores_lstm,
            "gnn": scores_gnn,
            "random_forest": scores_rf,
        },
        "attack_types": [self.LABEL_MAP.get(c, "Unknown")
                         for c in rf_classes],
    }
```

---

## C.2 LSTM with Attention — Model Architecture

```python
class LSTMAttentionNet(nn.Module):
    """
    LSTM with self-attention for temporal flow analysis.
    
    Architecture:
        Input (batch, seq_len=10, features=78)
        → 2-layer LSTM (hidden=64, dropout=0.3)
        → Self-Attention (weighted sum of hidden states)
        → Linear(64 → 32) → ReLU → Dropout
        → Linear(32 → 1) → Sigmoid
    """
    
    def __init__(self, input_size=78, hidden_size=64,
                 num_layers=2, dropout=0.3):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout
        )
        # Attention mechanism
        self.attention = nn.Linear(hidden_size, 1)
        
        # Classifier
        self.classifier = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        # x shape: (batch, seq_len, 78)
        lstm_out, _ = self.lstm(x)
        # lstm_out shape: (batch, seq_len, 64)
        
        # Self-attention
        attn_weights = torch.softmax(
            self.attention(lstm_out).squeeze(-1), dim=1
        )
        # attn_weights shape: (batch, seq_len)
        
        # Weighted sum
        context = torch.sum(
            lstm_out * attn_weights.unsqueeze(-1), dim=1
        )
        # context shape: (batch, 64)
        
        output = self.classifier(context)
        return output.squeeze(-1), attn_weights
```

---

## C.3 Graph Attention Network — Model Architecture

```python
class GraphAttentionLayer(nn.Module):
    """
    Single Graph Attention Layer (GAT).
    
    Implements additive attention:
        score(i,j) = LeakyReLU(a_L · h_i + a_R · h_j)
        α_ij = softmax_j(score(i,j))
        h_i' = σ(Σ_j α_ij · W · h_j)
    """
    
    def __init__(self, in_features, out_features, n_heads=4,
                 dropout=0.3, concat=True):
        super().__init__()
        self.n_heads = n_heads
        self.head_dim = out_features // n_heads
        
        # Shared weight matrix
        self.W = nn.Linear(in_features, out_features, bias=False)
        
        # Attention parameters (per head)
        self.a_left = nn.Parameter(
            torch.randn(n_heads, self.head_dim)
        )
        self.a_right = nn.Parameter(
            torch.randn(n_heads, self.head_dim)
        )
        
        self.leaky_relu = nn.LeakyReLU(0.2)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x, adj):
        """
        Args:
            x: Node features (N, in_features)
            adj: Adjacency matrix (N, N)
        Returns:
            Updated node features (N, out_features)
        """
        h = self.W(x)  # (N, out_features)
        N = h.size(0)
        
        # Reshape for multi-head
        h = h.view(N, self.n_heads, self.head_dim)
        
        # Compute attention scores
        scores_l = (h * self.a_left).sum(-1)  # (N, n_heads)
        scores_r = (h * self.a_right).sum(-1)
        
        # Pairwise scores
        attn = scores_l.unsqueeze(1) + scores_r.unsqueeze(0)
        attn = self.leaky_relu(attn)  # (N, N, n_heads)
        
        # Mask with adjacency
        mask = (adj == 0).unsqueeze(-1).expand_as(attn)
        attn = attn.masked_fill(mask, float('-inf'))
        
        # Softmax over neighbors
        attn = F.softmax(attn, dim=1)
        attn = self.dropout(attn)
        
        # Aggregate
        out = torch.bmm(
            attn.permute(2, 0, 1),
            h.permute(1, 0, 2)
        )  # (n_heads, N, head_dim)
        
        out = out.permute(1, 0, 2).contiguous()
        out = out.view(N, -1)  # (N, out_features)
        
        return out


class FlowGATNet(nn.Module):
    """
    Complete GNN model for flow-level intrusion detection.
    
    Architecture:
        Input Projection: Linear(78 → 64) + ReLU
        GAT Layer 1: 4-head attention + LayerNorm + Residual
        GAT Layer 2: 4-head attention + LayerNorm + Residual
        Classifier: Linear(64 → 32) → ReLU → Dropout → Linear(32 → 1) → Sigmoid
    """
    
    def __init__(self, input_dim=78, hidden_dim=64,
                 num_heads=4, dropout=0.3):
        super().__init__()
        self.input_proj = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU()
        )
        self.gat1 = GraphAttentionLayer(
            hidden_dim, hidden_dim, num_heads, dropout
        )
        self.gat2 = GraphAttentionLayer(
            hidden_dim, hidden_dim, num_heads, dropout
        )
        self.norm1 = nn.LayerNorm(hidden_dim)
        self.norm2 = nn.LayerNorm(hidden_dim)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x, adj):
        h = self.input_proj(x)
        
        # GAT Layer 1 + Residual + LayerNorm
        h1 = self.gat1(h, adj)
        h = self.norm1(h + h1)
        
        # GAT Layer 2 + Residual + LayerNorm
        h2 = self.gat2(h, adj)
        h = self.norm2(h + h2)
        
        return self.classifier(h).squeeze(-1)
```

---

## C.4 Data Pipeline — Key Functions

```python
def clean_data(df):
    """
    Clean the raw CIC-IDS2017 data.
    
    Steps:
    1. Strip whitespace from column names
    2. Remove rows with NaN values
    3. Remove rows with Infinity values
    4. Remove duplicate rows
    """
    # Strip column name whitespace
    df.columns = df.columns.str.strip()
    
    # Remove NaN
    nan_count = df.isnull().sum().sum()
    df = df.dropna()
    
    # Remove Infinity
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    inf_mask = np.isinf(df[numeric_cols]).any(axis=1)
    df = df[~inf_mask]
    
    # Remove duplicates
    df = df.drop_duplicates()
    
    return df


def normalize_features(X_train, X_val, X_test, feature_columns):
    """
    MinMaxScaler normalization to [0, 1] range.
    
    Fit on training data only, transform all splits.
    Save min/max values for inference normalization.
    """
    scaler = MinMaxScaler()
    X_train_norm = scaler.fit_transform(X_train)
    X_val_norm = scaler.transform(X_val)
    X_test_norm = scaler.transform(X_test)
    
    # Save statistics for live inference
    stats = {
        "feature_columns": list(feature_columns),
        "min_values": dict(zip(feature_columns,
                              scaler.data_min_.tolist())),
        "max_values": dict(zip(feature_columns,
                              scaler.data_max_.tolist())),
    }
    with open("data/processed/feature_stats.json", "w") as f:
        json.dump(stats, f, indent=2)
    
    return X_train_norm, X_val_norm, X_test_norm


def split_data(X, y_encoded, y_binary, test_size=0.15,
               val_size=0.15, random_state=42):
    """
    Stratified train/validation/test split.
    
    Preserves class proportions across all splits.
    """
    # First split: train+val vs test
    X_trainval, X_test, y_trainval, y_test = train_test_split(
        X, y_encoded,
        test_size=test_size,
        random_state=random_state,
        stratify=y_encoded  # Stratify on multi-class labels
    )
    
    # Second split: train vs val
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_trainval, y_trainval,
        test_size=val_ratio,
        random_state=random_state,
        stratify=y_trainval
    )
    
    return X_train, X_val, X_test, y_train, y_val, y_test
```

---

## C.5 Live Capture — Feature Extraction (Key Excerpt)

```python
class Flow:
    """
    Tracks a bidirectional network flow.
    Computes all 78 CIC-IDS2017 features from raw packets.
    """
    
    def extract_features(self):
        """Compute all 78 CIC-IDS2017 features."""
        dur = self.duration_us
        dur_s = dur / 1e6 if dur > 0 else 1e-6
        
        fwd_lens = [p[1] for p in self.fwd_packets]
        bwd_lens = [p[1] for p in self.bwd_packets]
        all_lens = fwd_lens + bwd_lens
        
        features = {
            "Destination Port": self.dst_port,
            "Flow Duration": dur,
            "Total Fwd Packets": len(self.fwd_packets),
            "Total Backward Packets": len(self.bwd_packets),
            "Total Length of Fwd Packets": sum(fwd_lens),
            "Total Length of Bwd Packets": sum(bwd_lens),
            "Fwd Packet Length Max": max(fwd_lens) if fwd_lens else 0,
            "Fwd Packet Length Min": min(fwd_lens) if fwd_lens else 0,
            "Fwd Packet Length Mean": self._mean(fwd_lens),
            "Fwd Packet Length Std": self._std(fwd_lens),
            # ... (remaining 68 features computed similarly)
            "Flow Bytes/s": total_bytes / dur_s,
            "Flow Packets/s": total_pkts / dur_s,
            "Flow IAT Mean": self._mean(flow_iats),
            # ... TCP flags, header lengths, active/idle stats
        }
        return features  # Dict of 78 features


class FeatureNormalizer:
    """Normalizes features using min/max from training data."""
    
    def __init__(self, stats_path):
        with open(stats_path) as f:
            stats = json.load(f)
        self.feature_columns = stats["feature_columns"]
        self.min_values = stats["min_values"]
        self.max_values = stats["max_values"]
    
    def normalize(self, features_dict):
        """
        Normalize a feature dict to [0,1] using
        saved training min/max values.
        """
        result = []
        for col in self.feature_columns:
            raw = features_dict.get(col, 0.0)
            min_v = self.min_values[col]
            max_v = self.max_values[col]
            
            if max_v == min_v:
                normalized = 0.0
            else:
                normalized = (raw - min_v) / (max_v - min_v)
            
            normalized = max(0.0, min(1.0, normalized))
            
            if not np.isfinite(normalized):
                normalized = 0.0
            
            result.append(float(normalized))
        
        return result  # List of 78 floats, [0,1]
```

---

## C.6 Project Directory Structure

```
RINADS/
├── api/
│   ├── __init__.py
│   └── server.py                    # FastAPI backend (595 lines)
├── dashboard/
│   ├── src/
│   │   ├── App.jsx                  # React dashboard (787 lines)
│   │   ├── index.css                # Dark theme design system (18 KB)
│   │   └── main.jsx                 # Entry point
│   ├── package.json                 # React 19 + Vite 7 + Recharts 3
│   └── vite.config.js               # Vite configuration
├── data/
│   ├── raw/                         # CIC-IDS2017 CSV files
│   └── processed/
│       ├── train.csv                # Training set (70%)
│       ├── val.csv                  # Validation set (15%)
│       ├── test.csv                 # Test set (15%)
│       └── feature_stats.json       # Min/max normalization stats
├── docs/
│   ├── VIVA_PREP.md                 # 68 viva Q&A pairs
│   ├── PPT_CONTENT.md              # Presentation content
│   └── PROJECT_WALKTHROUGH.md      # Architecture walkthrough
├── models/
│   ├── isolation_forest/
│   │   ├── train.py                 # IF training script (15 KB)
│   │   └── isolation_forest_model.joblib  # Saved model (1.5 MB)
│   ├── lstm/
│   │   ├── train.py                 # LSTM training script (25 KB)
│   │   ├── train_lstm_azure.py      # Azure GPU training variant
│   │   └── lstm_model.pt            # Saved model (535 KB)
│   ├── gnn/
│   │   ├── train_gnn_azure.py       # GNN Azure training (22 KB)
│   │   └── gnn_model.pt             # Saved model (70 KB)
│   └── random_forest/
│       ├── train.py                 # RF training script (17 KB)
│       └── random_forest_model.joblib  # Saved model (91 MB)
├── pipeline/
│   ├── detection_pipeline.py        # Core 4-pass pipeline (559 lines)
│   ├── test_cross_dataset.py        # Cross-dataset test (606 lines)
│   └── results/                     # Pipeline evaluation outputs
├── scripts/
│   ├── live_capture.py              # Scapy capture engine (724 lines)
│   ├── simulate_attacks.py          # 5-scenario demo (404 lines)
│   ├── syn_flood.py                 # SYN Flood simulation
│   ├── port_scan.py                 # Port Scan simulation
│   ├── ssh_brute.py                 # SSH Brute Force simulation
│   └── normal_traffic.py            # Benign traffic generator
├── utils/
│   └── data_pipeline.py             # Data preprocessing (490 lines)
├── presentation/                    # Report format templates
├── requirements.txt                 # Python dependencies
├── README.md                        # Project overview
└── attemp1/                         # This report (you are here)
```

---

**END OF APPENDICES**
