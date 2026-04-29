# VIVA - Part 4: Tech Stack & Key Concepts

---

## Tech Stack Questions

### Q14: What is your tech stack?

**Answer:**

| Layer      | Technology | Why This Choice |
| ---------- | ---------- | --------------- |
| ML/DL      | PyTorch, scikit-learn | PyTorch for deep learning (LSTM, GNN), scikit-learn for traditional ML (IF, RF) |
| Backend    | FastAPI, Python 3.11 | FastAPI is the fastest Python API framework, natural fit with ML |
| Frontend   | React 18 + TypeScript, D3.js | React for interactive dashboard, D3.js for real-time charts |
| Cloud      | Microsoft Azure | Student credits available, good ML Studio with GPU |
| Database   | Redis | In-memory database for real-time flow history (microsecond reads) |
| DevOps     | Docker, GitHub Actions | Containerization + automated testing on every push |

### Q15: Why Python for backend instead of Java or Node.js?

**Answer:** Imagine you're building a house and you need the kitchen next to the dining room. You wouldn't build the kitchen in Building A and the dining room in Building B, right?

Same logic here. Our ML models are in Python (PyTorch, scikit-learn). If the API was in Java, we'd need to:
1. Save model predictions to a file
2. Have Java read the file
3. Send the response

That's slow and fragile. With Python + FastAPI, the API directly calls `model.predict(data)` — no file I/O, no language bridge, no serialization overhead.

Plus, FastAPI handles 10,000+ requests/second — comparable to Node.js performance.

### Q16: What is a virtual environment and why did you use one?

**Answer:** Think of it like apartments in a building. Each apartment has its own kitchen, furniture, and rules. If Apartment A has a red couch, it doesn't affect Apartment B.

A virtual environment is a **separate Python installation** for each project:
- RINADS needs `pandas 3.0` in its apartment
- Your other project needs `pandas 1.0` in its apartment
- They don't conflict because they're isolated

Without virtual environments, installing `pandas 3.0` for RINADS would break your other project. Command: `python -m venv venv`

---

## Key Concepts (Definitions)

### What is an Intrusion Detection System (IDS)?

Think of your house security:
- **Signature-based IDS** = A guard with a "wanted list" of criminal faces. Fast but can't catch criminals not on the list (zero-day attacks).
- **Anomaly-based IDS** = A guard who knows "normal" behavior (residents come home at 6pm, mailman at 10am) and flags anything unusual (someone climbing the fence at 3am). Can catch unknown threats but might flag your neighbor who came to borrow sugar.

RINADS is **anomaly-based** — it learns what "normal" network traffic looks like and flags deviations.

### What is a network flow?

A **complete conversation** between two devices on the network. Defined by 5 things (called the "5-tuple"):
1. Source IP (who's talking)
2. Destination IP (to whom)
3. Source Port (which app on the sender)
4. Destination Port (which app on the receiver)
5. Protocol (TCP, UDP, or ICMP)

*Example:* Your laptop (192.168.1.5:52341) visiting Google (142.250.80.46:443) over TCP = one flow. All packets in both directions of this conversation are grouped into this single flow.

### What is overfitting?

Imagine a student who memorizes every answer from past exam papers word-for-word. On the exact same questions, they score 100%. But when the teacher changes the wording slightly, they fail.

**Overfitting** is when a model memorizes training data instead of learning general patterns:
- Training accuracy: 99.9% ("I memorized every sample!")
- Test accuracy: 60% ("I've never seen this before!")

How we prevent it:
- **Validation set** — acts as a practice test to detect memorization
- **max_depth limit** — stops trees from growing too deep
- **Dropout** (in neural networks) — randomly disables neurons during training

Our Random Forest has train=99.3% and test=99.3% → **no overfitting** (both scores match).

### What is a false positive in IDS context?

Your car alarm goes off because a cat walked by. That's a false positive — the alarm triggered but there was no real threat.

In IDS: Normal traffic **incorrectly flagged as an attack**. If your IDS generates 100 alerts and 35 are false, that's 35% FPR. Analysts investigate each one, wasting hours on non-issues. This leads to "alert fatigue" — they start ignoring ALL alerts, including real attacks.

RINADS target: **<15% FPR** (our Pass 4 achieved just 0.77%).

### What is MinMaxScaler?

A recipe to squeeze any number into the range [0, 1]:
```
scaled_value = (original - minimum) / (maximum - minimum)
```

*Example:*
- Packet length = 750 bytes, min=0, max=1500
- Scaled = (750 - 0) / (1500 - 0) = **0.5**

After scaling, every feature speaks the "same language" (0 to 1), so the model treats them equally.
