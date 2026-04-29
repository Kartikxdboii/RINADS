# VIVA - Part 10: ML Fundamentals & Metrics

> These are basics that any examiner will expect you to know.

---

### Q56: What is the difference between supervised and unsupervised learning?

**Answer:**
- **Supervised** = You give the model labeled data ("this is normal, this is attack"). It learns the mapping. Example: Random Forest, LSTM, GNN.
- **Unsupervised** = No labels. The model finds patterns on its own. Example: Isolation Forest (finds "outliers" without being told what an attack is).

In RINADS, we use BOTH — Isolation Forest catches anomalies without labels, while RF/LSTM/GNN learn from labeled CIC-IDS2017 data.

### Q57: Explain Accuracy, Precision, Recall, and F1-Score.

| Metric | Formula | What It Means | RINADS Example |
|--------|---------|---------------|----------------|
| **Accuracy** | (TP+TN) / Total | % of correct predictions overall | 99.74% — out of 50K flows, only 130 wrong |
| **Precision** | TP / (TP+FP) | When we say "attack," how often are we right? | 99.32% — very few false alarms |
| **Recall** | TP / (TP+FN) | Of all real attacks, how many did we catch? | 99.14% — missed only 73 |
| **F1-Score** | 2×P×R / (P+R) | Balance between precision and recall | 0.9923 |

**Simple analogy:**
- **Precision** = "Of everyone I arrested, how many were actually guilty?"
- **Recall** = "Of all the criminals, how many did I catch?"

### Q58: What is a Confusion Matrix?

**Answer:** A 2×2 table showing all possible outcomes:

```
                    Predicted Normal   Predicted Attack
Actual Normal       TN (correct ✅)    FP (false alarm ❌)
Actual Attack       FN (missed ❌)     TP (caught! ✅)
```

In RINADS pipeline: TN=41,488 | FP=57 | FN=73 | TP=8,382

### Q59: What is ROC-AUC and why is it important?

**Answer:** ROC (Receiver Operating Characteristic) curve plots **recall vs false positive rate** at different thresholds. AUC (Area Under Curve) measures how well the model separates classes.

- AUC = 0.5 → random guessing (useless)
- AUC = 1.0 → perfect separation
- **RINADS pipeline AUC = 0.9999** → near-perfect

Why it matters: Accuracy can be misleading with imbalanced data (83% normal vs 17% attack). A model that always says "normal" gets 83% accuracy but catches zero attacks. ROC-AUC captures the full picture.

### Q60: What is False Positive Rate (FPR) and why does it matter?

**Answer:** FPR = FP / (FP + TN) — % of normal flows incorrectly flagged as attacks.

In a real network with millions of flows per day:
- FPR of 10% = 100,000 false alarms per day → analyst fatigue
- FPR of 0.14% = only 1,400 false alarms → manageable

Our pipeline FPR = 0.14% — the lowest because GNN (0.6% FPR) and RF working together reduce false positives.

### Q61: What is overfitting and how do you prevent it?

**Answer:** Overfitting = model memorizes training data instead of learning general patterns. Like a student who memorizes answers but can't solve new problems.

**Signs:** Train accuracy >> Validation accuracy.

**How we prevent it in RINADS:**
- **Train/Val/Test split** (70/15/15) — test on unseen data
- **Dropout** (30%) — randomly "turns off" neurons during training
- **Early stopping** — save best model, stop if val loss increases
- **Regularization** (weight decay) — penalizes overly complex models

### Q62: Why split data into train, validation, and test sets?

**Answer:**
- **Train (70%)** = Model learns from this (1.76M flows)
- **Validation (15%)** = Tune hyperparameters, save best model (378K flows)
- **Test (15%)** = Final evaluation, NEVER seen during training (378K flows)

If you test on training data, you measure memorization, not learning. The test set is like a final exam with questions the student has never seen.

### Q63: What is a loss function?

**Answer:** A number that measures HOW WRONG the model's predictions are. Training = minimizing this number.

- **BCE (Binary Cross-Entropy)** — used for LSTM and GNN (binary: attack/normal)
- The model predicts 0.8, the answer is 1.0 → loss is small
- The model predicts 0.2, the answer is 1.0 → loss is large

### Q64: What is learning rate?

**Answer:** How big the steps are when the model adjusts its weights. Think of it as walking down a hill blindfolded:

- **Too big** (lr=1.0) → you overshoot and miss the bottom
- **Too small** (lr=0.00001) → takes forever to reach the bottom
- **Just right** (lr=0.001) → steady progress ← what we use

### Q65: What is an epoch vs a batch?

**Answer:**
- **Epoch** = one complete pass through ALL training data
- **Batch** = a small chunk processed at once (256 flows in our case)

We train for 15 epochs × 3,447 batches = 51,705 weight updates per model.

### Q66: What is the difference between classification and anomaly detection?

**Answer:**
- **Classification** = assign a label from known categories. RF classifies into 15 classes (DDoS, Bot, PortScan...).
- **Anomaly detection** = find things that are "different" from normal. IF doesn't know what an attack looks like — it finds statistical outliers.

RINADS uses BOTH: IF for anomaly detection, RF for classification.

### Q67: Why use CIC-IDS2017 dataset?

**Answer:** It's a benchmark dataset from the Canadian Institute for Cybersecurity containing:
- **2.83M flows** from a realistic network
- **15 attack types** (DDoS, brute force, web attacks, etc.)
- **78 features** per flow (packet sizes, durations, flags, etc.)
- Used by hundreds of research papers → our results are comparable

### Q68: What is ensemble learning?

**Answer:** Combining multiple models for better predictions than any single model. Like asking 4 doctors instead of 1.

Types:
- **Bagging** (Random Forest) — many trees vote → reduces variance
- **Boosting** — models learn from each other's mistakes
- **Stacking** — our pipeline! Combine different model types with weights
