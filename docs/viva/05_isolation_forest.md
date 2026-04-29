# VIVA - Part 5: Isolation Forest (Pass 1)

> **Code:** `models/isolation_forest/train.py`
> **Model:** `models/isolation_forest/isolation_forest_model.joblib`
> **Results:** `models/isolation_forest/results/evaluation_results.json`
> **Charts:** `models/isolation_forest/results/isolation_forest_results.png`

---

### Q17: What is Isolation Forest and how does it work?

**Answer:** Imagine you're in a room with 100 people — 98 wearing office clothes and 2 wearing clown costumes. If I asked you to play "20 questions" to isolate one person, the clowns would be separated in 1-2 questions ("Are you wearing a red nose?"), while separating one specific office worker might take 15+ questions.

**That's exactly how Isolation Forest works!**

It builds random binary trees by:
1. Pick a random feature (say, Packet Length)
2. Pick a random split value (say, 0.65)
3. Split: left side < 0.65, right side >= 0.65
4. Repeat until every point is alone

**Anomalies** (attacks) have unusual feature values, so they get isolated in **fewer splits** (short path). **Normal** data blends in with the crowd and needs **many splits** (long path).

```
Anomaly Score = 1 / average_path_length
Short path → high score → likely attack
Long path  → low score  → probably normal
```

### Q18: Why is Isolation Forest the first pass in your pipeline?

**Answer:** Think of airport security:

1. **Metal detector** (Isolation Forest) — Everyone walks through. Takes 2 seconds. Catches obvious threats.
2. **Bag scanner** (LSTM) — Suspicious bags get scanned. Takes 30 seconds.
3. **Explosive trace detection** (GNN) — Flagged items get chemical analysis. Takes 2 minutes.
4. **Security officer interview** (Random Forest) — Final assessment with full context.

If you did step 4 for EVERY person, the line would be 10 hours. The metal detector (Isolation Forest) filters ~80% as safe, so expensive checks only happen on the ~20% that triggered the alarm.

In RINADS: Isolation Forest processes **500+ flows/second** because it's simple math. LSTM would take hours on all 2.83M flows, but only needs to analyze the ~20% flagged by IF.

### Q19: What were your Isolation Forest results?

**Answer:** Trained with 200 trees on 1.76M flows in just **84 seconds**.

| Metric | Value | What It Means |
|--------|-------|---------------|
| Accuracy | 81.6% | Got 4 out of 5 flows correct |
| ROC-AUC | 0.73 | Decent but not great (perfect = 1.0, coin flip = 0.5) |
| Recall | 54.5% | Catches about half the attacks — misses the other half |
| Precision | 46.1% | For every 2 "attack" alerts, 1 is actually normal (false alarm) |
| FPR | **12.9%** | Already below our 15% target! |

**Confusion Matrix — what actually happened:**
```
                    Predicted Normal   Predicted Attack
Actual Normal          273,547            40,712    ← 40K false alarms
Actual Attack           29,059            34,802    ← 29K missed attacks
```

### Q20: Is 54.5% recall acceptable? Why or why not?

**Answer:** If Isolation Forest was our ONLY model — absolutely not. Missing 45% of attacks would be a disaster.

But it's **Pass 1 of 4**. Think of a fishing net:
- The first net (Isolation Forest) has big holes — catches big fish, small fish slip through
- The second net (LSTM) catches the medium fish that slipped through
- The third net (GNN) catches fish swimming in groups
- The fourth net (Random Forest) is a fine mesh catching everything left

Together, very little escapes. The 29,059 attacks that IF missed will be caught by LSTM (temporal patterns), GNN (correlation), and RF (learned signatures).

### Q21: What is ROC-AUC and why do you use it?

**Answer:** Imagine you're adjusting the sensitivity of a smoke detector:
- **Too sensitive** → catches all fires but also triggers on burnt toast (high recall, high FPR)
- **Not sensitive enough** → never bothers you but might miss a real fire (low recall, low FPR)

The **ROC curve** plots ALL possible sensitivity levels at once. The **AUC** (Area Under Curve) summarizes it:
- **AUC = 1.0** → Perfect detector (catches all fires, never triggers on toast)
- **AUC = 0.5** → Random (the detector is flipping a coin)
- **AUC = 0.73 (ours)** → Better than random, but there's significant overlap between normal and attack scores

We use ROC-AUC because it evaluates the model across ALL thresholds — important because different SOC teams may want different sensitivity levels.

### Q22: What hyperparameters did you use and why?

**Answer:**
- **n_estimators = 200** — 200 trees. More trees = more stable (like asking more people for directions — the average is more reliable). 200 is the sweet spot between accuracy and speed.
- **contamination = 0.20** — "Expect ~20% of the data to be anomalies." We know our dataset is ~20% attacks, so this matches reality.
- **max_samples = "auto"** — Each tree sees only 256 random samples. Why so few? Because each tree seeing different samples creates DIVERSITY. If all trees saw everything, they'd give the same answer — no point having 200 copies.
- **n_jobs = -1** — Use all CPU cores. My laptop has 8 cores, so 8 trees train simultaneously.

### Q23: What is the difference between precision and recall? Which matters more in IDS?

**Answer:** Imagine you're a doctor diagnosing cancer:

- **Precision:** "Of all patients I diagnosed with cancer, how many actually have it?"
  - If I diagnose 100 patients with cancer and 90 actually have it → 90% precision
  - Low precision = patients panic unnecessarily (false alarms)

- **Recall:** "Of all patients who actually have cancer, how many did I catch?"
  - If 100 patients have cancer and I correctly identify 95 → 95% recall
  - Low recall = patients with cancer go undiagnosed (missed attacks)

**In IDS, recall > precision because:**
- False positive (FP) = analyst spends 5 minutes investigating a false alarm → **annoying**
- False negative (FN) = real attack goes undetected → **data breach, company loses millions**

It's the same reason airport security has high sensitivity — a false alarm means an extra bag check (annoying), but missing a real threat means... catastrophe.
