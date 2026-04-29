# VIVA - Part 1: Project Overview

> **RINADS** — Recursive Intelligence Network Anomaly Detection System
> **Student:** Kartik Rajput | B.Tech CSE (Cyber Security) | Chandigarh University

---

### Q1: What is RINADS? Explain your project in brief.

**Answer:** RINADS is an ML-based Intrusion Detection System that uses **4 specialized models** instead of just one.

Think of it like a hospital diagnosis. If you go to a hospital with chest pain, they don't just do ONE test — they do a blood test, an ECG, an X-ray, and maybe an MRI. Each test looks at your body from a **different angle**. Similarly, RINADS uses 4 models that each look at network traffic differently:

1. **Isolation Forest** — "Is this flow statistically weird?" (like checking your temperature)
2. **LSTM** — "Is there a suspicious pattern over time?" (like monitoring heart rhythm)
3. **GNN** — "Are multiple flows connected in a suspicious way?" (like checking if symptoms are coordinated)
4. **Random Forest** — "Does this match a known attack signature?" (like comparing with medical records)

Each model gives a confidence score (0.0 to 1.0), and we **combine** them using weighted aggregation. The final system reduces false positives from ~35% (industry average) to below 15%.

### Q2: Why multi-pass instead of a single model?

**Answer:** Imagine you're a security guard at a mall:

- **Camera-only approach** (single model): You watch the camera and flag "suspicious" people. But you miss shoplifters who look normal, and you flag every person with a backpack — tons of false alarms.

- **Multi-layer approach** (RINADS): Camera flags someone → Floor guard observes their behavior over time → Store detective checks if items are missing → Manager makes final call. **Each layer catches what the previous one missed.**

Specific examples:
- Isolation Forest catches **obvious** anomalies but misses slow DDoS (looks normal per-flow)
- LSTM catches slow DDoS by seeing the **time pattern** but can't correlate multiple attackers
- GNN catches **coordinated DDoS** from many IPs but can't classify the attack type
- Random Forest **validates and classifies** the specific attack

No single model covers all these angles. Together, they're robust.

### Q3: What is the business value of your project?

**Answer:** In a real Security Operations Center (SOC), analysts deal with hundreds of alerts per day. If 35% are false positives (industry average), that means **35 out of every 100 alerts are wasted effort**. Analysts get tired, start ignoring alerts — this is called "alert fatigue."

RINADS reduces false positives to below 15%. Practically, this means:
- An analyst who used to waste 3 hours/day on false alarms now wastes less than 1.5 hours
- Real attacks get noticed faster because analysts aren't drowning in noise
- The company saves money on SOC staffing

**Example:** If a company has 1,000 alerts/day and each takes 5 minutes to investigate:
- At 35% FPR: 350 false alerts × 5 min = **29 wasted hours/day**
- At 15% FPR: 150 false alerts × 5 min = **12.5 wasted hours/day**
- That's **16.5 hours saved daily** — equivalent to 2 full-time analysts!

### Q4: Who are the target users?

**Answer:** Three main groups:
- **SOC Teams** — They monitor dashboards 24/7 and need fast, accurate alerts
- **Network Admins** — They need to know if their network is under attack to take action (block IPs, isolate servers)
- **Cybersecurity Teams** — They analyze attack patterns to improve defenses

Think of RINADS as the "smart alarm system" for their network — it doesn't just ring the alarm, it tells them WHAT is happening and HOW confident it is.
