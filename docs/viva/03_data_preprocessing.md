# VIVA - Part 3: Data Preprocessing

> **Code:** `utils/data_pipeline.py`
> **Output:** `data/splits/train.csv`, `data/splits/val.csv`, `data/splits/test.csv`

---

### Q9: What preprocessing steps did you perform and why?

**Answer:** We built a 5-step pipeline. Think of it like preparing ingredients before cooking — you can't throw raw, dirty vegetables into a dish and expect it to taste good.

**Step 1: Loading** — Combined 8 CSV files into one. Why? Each CSV is one day of traffic. Monday had only normal traffic, Wednesday had DoS attacks, Friday had DDoS. If we trained on just Monday, the model would never learn what DDoS looks like!

**Step 2: Cleaning** — Removed bad data:
- **NaN values** — Imagine a form where someone left the "age" field blank. If you try to calculate the average age, Python returns NaN (Not a Number). ML models literally crash when they encounter NaN. We found ~1,358 rows with NaN and removed them.
- **Infinity values** — When Flow Duration is 0 and you calculate bytes/second = bytes/0 = Infinity. Again, models crash.
- **Duplicates** — Same flow recorded twice wastes memory and biases the model (it "learns" that flow is extra important).

**Step 3: Label Encoding** — Models understand numbers, not text. We mapped: BENIGN → 0, Bot → 1, DDoS → 2, etc. Also created a binary label (0=Normal, 1=Attack) because Isolation Forest only needs binary.

**Step 4: Normalization** — Scaled everything to [0, 1]. (More in Q10)

**Step 5: Stratified Splitting** — Split into Train/Val/Test. (More in Q11-Q12)

### Q10: Why did you normalize the features? What method did you use?

**Answer:** Imagine two students applying for a job:
- Student A scored **950/1000** in an exam
- Student B has **4 years experience**

Without normalization, the model thinks A is "better" because 950 > 4. But that's comparing apples to oranges!

Same problem in our data:
- `Flow Duration` can be 120,000,000 (microseconds)
- `FIN Flag Count` is usually 0 or 1

Without normalization, the model ignores the tiny flag count and only looks at duration — simply because the number is bigger.

**MinMaxScaler** fixes this:
```
X_normalized = (X - X_min) / (X_max - X_min)
```

After normalization:
- Duration of 60,000,000 becomes 0.5 (midpoint)
- Flag count of 1 becomes 1.0 (max)

Now both features are on the SAME SCALE and the model judges by **patterns**, not numbers.

We save the min/max values to `feature_stats.json` because during real-time prediction, we must apply THE EXACT SAME normalization. If training used min=0, max=100 but prediction used min=0, max=200, the scores would be completely wrong.

### Q11: Why 70/15/15 split? Why not 80/20?

**Answer:** Think of studying for an exam:

- **Training set (70%)** = Your textbook. You study and learn from it.
- **Validation set (15%)** = Practice tests. You check how well you're doing and adjust your study method. You might realize "I'm too focused on chapter 3" and rebalance.
- **Test set (15%)** = The FINAL exam. You take it ONCE. No going back.

If you only had textbook + final exam (80/20), you'd have no way to check your progress during studying. You'd walk into the exam blind.

The validation set prevents **overfitting** — if your textbook score is 98% but practice test score is 60%, you've been memorizing, not learning. Time to change strategy.

### Q12: What is stratified splitting and why is it important?

**Answer:** Imagine a class of 100 students: 90 boys, 10 girls. You randomly pick 20 for a group project. There's a chance you pick 20 boys and 0 girls — that group doesn't represent the class.

**Stratified splitting** ensures proportional representation. If the full dataset is 80% BENIGN and 20% attack, then each split will also be ~80/20.

This is CRITICAL for rare attacks. **Heartbleed has only 11 samples**. Without stratification:
- All 11 might end up in training → test set has 0 Heartbleed → we can NEVER evaluate Heartbleed detection
- Or all 11 in test → training never sees Heartbleed → model doesn't learn to detect it

Stratification distributes them proportionally: ~8 in training, ~1-2 in validation, ~1-2 in test.

### Q13: Why did you remove NaN/Inf rows instead of filling them?

**Answer:** Two approaches exist:
- **Imputation** = Fill missing values (e.g., use the average). Good when data is "accidentally missing" like a survey where someone skipped a question.
- **Removal** = Delete the row entirely.

We chose removal because in network traffic, NaN/Inf means the flow is **fundamentally broken** — like a phone call that connected but nobody spoke. There's no meaningful value to guess.

With 2.83 million total rows, removing ~1,358 (0.05%) is like losing one grain of sand from a beach. Zero impact on model performance.
