# VIVA - Part 9: Multi-Pass Pipeline + FastAPI Backend

> **Pipeline:** `pipeline/detection_pipeline.py`
> **API:** `api/server.py`
> **Results:** `pipeline/results/pipeline_results.json`

---

### Q49: What is the multi-pass pipeline and why combine 4 models?

**Answer:** The pipeline runs ALL 4 models on every flow and combines their scores with a weighted average. Think of it as a **panel of 4 expert judges** — each examines the same evidence from a different angle, then they vote.

Why not just use Random Forest (99.3%)? Because each model catches DIFFERENT attacks:
- RF misses some temporal attacks → LSTM catches those
- LSTM misses some coordinated attacks → GNN catches those
- Together, missed attacks drop from 212 → **73** (65% fewer misses)

### Q50: How does weighted aggregation work?

**Answer:**
```
Final Score = 0.10 × IF_score + 0.25 × LSTM_score + 0.30 × GNN_score + 0.35 × RF_score
```

Weights are based on each model's performance — RF (highest accuracy) gets the most weight, IF (lowest) gets the least. If the final score ≥ 0.5, it's an attack.

### Q51: What are the pipeline results?

| Metric | Best Individual Model | Pipeline |
|--------|----------------------|----------|
| Accuracy | 99.3% (RF) | **99.74%** |
| Recall | 99.3% (RF) | **99.14%** |
| FPR | 0.6% (GNN) | **0.14%** |
| ROC-AUC | 0.9989 (GNN) | **0.9999** |
| Missed attacks | — | Only **73** out of 8,455 |

### Q52: What is FastAPI and why use it?

**Answer:** FastAPI is a modern Python web framework for building REST APIs. It's the **bridge** between our ML models and the React dashboard.

Without FastAPI → you run Python scripts manually
With FastAPI → any app sends HTTP requests and gets predictions back in real-time

Key features: automatic Swagger docs at `/docs`, input validation via Pydantic, async support, CORS for browser access.

### Q53: What are the API endpoints?

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Server status check |
| `/stats` | GET | Model info + detection counts |
| `/models` | GET | Architecture details + weights |
| `/detect` | POST | Analyze one flow |
| `/detect/batch` | POST | Analyze many flows at once |

### Q54: What is CORS and why do we need it?

**Answer:** CORS (Cross-Origin Resource Sharing) allows the React dashboard (running on port 3000) to talk to the FastAPI backend (running on port 8000). Without CORS, the browser blocks the request because they're on different "origins."

### Q55: How does the /detect endpoint work internally?

**Answer:**
1. Dashboard sends POST with 78 features as JSON
2. FastAPI validates input with Pydantic schema
3. Pipeline runs all 4 models on the flow
4. Weighted scores are combined → final verdict
5. JSON response: `{is_attack, confidence, attack_type, per_model_scores}`
