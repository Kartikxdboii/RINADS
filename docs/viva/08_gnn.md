# VIVA - Part 8: Graph Neural Network (Pass 3)

> **Code:** `models/gnn/train_gnn_azure.py`
> **Model:** `models/gnn/results/gnn_model.pt`
> **Results:** `models/gnn/results/evaluation_results.json`
> **Trained on:** Azure ML Studio (Standard_F16s_v2, 16 CPU cores, East Asia)

---

### Q42: What is a GNN and what problem does it solve that LSTM can't?

**Answer:** GNN = Graph Neural Network. It analyzes **relationships** between data points.

Think of investigating a crime ring:
- **LSTM** is like reviewing each suspect's activity timeline — one at a time
- **GNN** is like mapping out who talks to whom — revealing the entire network

In RINADS, GNN connects flows that target the **same destination port**. If 100 flows all target port 80, GNN sees them as a cluster and asks: "Is this a coordinated DDoS?"

LSTM sees flows **over time** (sequential). GNN sees flows **across connections** (relational). Neither can replace the other.

### Q43: How did you build the graph? What are nodes and edges?

**Answer:**
- **Nodes** = Individual network flows (each with 78 features)
- **Edges** = Two flows are connected if they share the **same destination port**

```
              Port 80 Cluster          Port 22 Cluster
              ┌─────────────┐          ┌──────────┐
              │ F1 ─── F2   │          │ F5 ── F6 │
              │  │     │    │          │     │    │
              │ F3 ─── F4   │          │    F7    │
              └─────────────┘          └──────────┘
```

Flows in the same cluster can "talk" to each other via message passing. F1 learns that F2, F3, F4 are all targeting port 80 — that's coordination information no individual flow has alone.

### Q44: What is Graph Attention (GAT) and how does it differ from regular attention?

**Answer:** Regular attention (in LSTM) computes attention across TIME steps. GAT computes attention across GRAPH NEIGHBORS.

Each flow asks its neighbors: "How relevant are you to me?"

**Additive attention formula:**
```
score(i, j) = LeakyReLU(a_left^T · h_i + a_right^T · h_j)
```

We use **4 attention heads** — each head focuses on different aspects (packet size, duration, flags, timing). This is the same concept as Transformer multi-head attention, applied to graphs instead of sequences.

### Q45: What are your GNN results?

**Answer:**

| Metric | Isolation Forest | LSTM | **GNN** | Random Forest |
|--------|-----------------|------|---------|---------------|
| Accuracy | 81.6% | 97.9% | **98.4%** | 99.3% |
| Recall | 54.5% | 96.2% | **93.7%** | 99.3% |
| Precision | 46.1% | 91.6% | **96.8%** | 99.8% |
| FPR | 12.9% | 1.8% | **0.6%** | 0.77% |
| ROC-AUC | 0.73 | 0.9975 | **0.9989** | — |

**Standout metrics:**
- **FPR = 0.6%** — the LOWEST of all 4 models (even lower than RF's 0.77%!)
- **ROC-AUC = 0.9989** — the HIGHEST of all models
- **Precision = 96.8%** — when GNN says "attack," it's almost always right

### Q46: Why does GNN have the lowest FPR?

**Answer:** Because the graph structure provides **context**. A single flow with unusual features might trigger a false positive in LSTM. But in GNN, that flow's neighbors are all normal → the graph context says "this is just normal traffic on a busy port." The neighborhood information **reduces false alarms**.

Think of it as checking someone's friends before accusing them — context changes your judgment.

### Q47: What is message passing in GNN?

**Answer:** Each flow SENDS its features to its neighbors and RECEIVES features from them. After message passing, each flow's representation includes information from its neighbors.

```
Before message passing:  F1 knows only about itself
After 1 round:          F1 knows about its direct neighbors
After 2 rounds:         F1 knows about neighbors-of-neighbors
```

We use 2 GAT layers = 2 rounds of message passing. This gives each flow a "2-hop" view of its graph neighborhood, enough to detect coordinated attack patterns.

### Q48: What are residual connections and why are they needed?

**Answer:** After message passing, all nodes tend to become similar (they keep averaging each other's features). This is called **over-smoothing** — like mixing paint until everything becomes the same gray.

Residual connections fix this: `output = GAT(input) + input`

By adding the original representation back, each node retains its unique identity while still incorporating neighbor information.
