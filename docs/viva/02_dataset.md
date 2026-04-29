# VIVA - Part 2: Dataset (CICIDS2017)

---

### Q5: What dataset are you using and why?

**Answer:** We use **CICIDS2017** from the Canadian Institute for Cybersecurity. Here's why this dataset specifically:

Imagine you want to train a dog to detect drugs at the airport. You need:
- **Enough samples** — you can't train with just 5 packages. CICIDS has **2.83 million** flows.
- **Real scenarios** — fake drugs won't help. CICIDS was captured in a **realistic network** with actual attack tools.
- **Labeled data** — someone has to tell the dog "this IS drugs, this ISN'T." Every flow in CICIDS is **labeled** as BENIGN or a specific attack.
- **Variety** — the dog needs to recognize cocaine AND heroin AND marijuana. CICIDS has **14 different attack types**.
- **Benchmark** — other researchers use this dataset, so we can **compare** our results with published papers.

### Q6: What is the class distribution in your dataset?

**Answer:** The dataset is **imbalanced** — about **80% normal traffic and 20% attacks**.

Why? Because in real life, most network traffic IS normal! If your office network handles 1 million packets per day, maybe 999,000 are employees browsing the web, and only 1,000 are malicious. Our dataset reflects this reality.

The tricky part: **Heartbleed has only 11 samples** out of 2.83 million. That's like trying to study a rare disease when only 11 people in the entire country have it. We handle this with stratified splitting (keeping ratios the same in train/test) and class weighting (telling the model "pay extra attention to rare attacks").

### Q7: What are the 14 attack types in your dataset?

**Answer:** They fall into 5 categories:

**Denial of Service (DoS/DDoS)** — Flooding the target so it can't serve real users:
- DDoS, DoS Hulk, DoS GoldenEye, DoS Slowhttptest, DoS slowloris
- *Example:* Like 10,000 people calling a restaurant simultaneously so real customers can't get through

**Brute Force** — Guessing passwords by trying thousands of combinations:
- FTP-Patator, SSH-Patator
- *Example:* Like trying every 4-digit combination on a lock: 0000, 0001, 0002... until it opens

**Web Attacks** — Exploiting web application vulnerabilities:
- Brute Force, SQL Injection, XSS (Cross-Site Scripting)
- *Example:* Typing `' OR 1=1 --` in a login form to bypass authentication

**Reconnaissance** — Scanning to find open doors:
- PortScan
- *Example:* Like a thief checking every window and door of a house before breaking in

**Others:**
- Bot (infected computers controlled remotely), Infiltration (sneaking into the network gradually), Heartbleed (exploiting an OpenSSL vulnerability)

### Q8: How many features does each flow have?

**Answer:** **78 numeric features**, all extracted by a tool called CICFlowMeter. They capture different aspects of a network conversation:

- **"How big?"** — Packet lengths (min, max, mean, standard deviation) for both directions
- **"How fast?"** — Flow bytes/sec, packets/sec
- **"How often?"** — Inter-Arrival Time (IAT) — time between consecutive packets
  - *Example:* Normal browsing has irregular IAT (click... pause... click). DDoS has very regular IAT (packet-packet-packet-packet with millisecond gaps)
- **"What flags?"** — TCP flags like SYN, FIN, RST, PSH, ACK, URG
  - *Example:* A SYN flood attack sends thousands of SYN flags without completing the handshake
- **"How does it behave?"** — Down/Up ratio, active/idle times, subflow metrics
