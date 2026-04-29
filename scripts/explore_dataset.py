"""
RINADS - Dataset Explorer
============================
PURPOSE: Explore the CICIDS2017 dataset to understand:
  1. How many rows and columns do we have?
  2. What are the labels (BENIGN vs attack types)?
  3. Are there any data quality issues (NaN, Infinity, duplicates)?

WHY THIS MATTERS:
  Before building any ML model, you MUST understand your data.
  Garbage in = garbage out. This script reveals:
  - Class imbalance (most traffic is benign - this affects model training)
  - Data quality issues (NaN/Inf values will crash ML models)
  - Feature types (numeric vs categorical - determines preprocessing)
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pandas as pd
import numpy as np
import os


def explore_dataset():
    data_dir = r"d:\RINADS\MachineLearningCSV"
    files = sorted(os.listdir(data_dir))

    total_rows = 0
    label_counts = {}
    all_nan_counts = 0
    all_inf_counts = 0
    all_dup_counts = 0

    print("=" * 70)
    print("  RINADS — CICIDS2017 DATASET EXPLORATION")
    print("=" * 70)

    for f in files:
        if not f.endswith(".csv"):
            continue

        path = os.path.join(data_dir, f)
        df = pd.read_csv(path)

        n = len(df)
        total_rows += n

        # Strip whitespace from column names (CICIDS2017 has leading spaces)
        df.columns = df.columns.str.strip()

        # Count labels
        short = f.replace(".pcap_ISCX.csv", "")
        labels = df["Label"].value_counts()
        print(f"\n--- {short} ({n:,} rows) ---")
        for label, count in labels.items():
            clean = label.strip()
            pct = count / n * 100
            print(f"   {clean:30s} -> {count:>8,}  ({pct:.1f}%)")
            label_counts[clean] = label_counts.get(clean, 0) + count

        # Data quality checks
        numeric_df = df.select_dtypes(include=[np.number])
        nan_count = numeric_df.isna().sum().sum()
        inf_count = np.isinf(numeric_df.values).sum()
        dup_count = df.duplicated().sum()

        all_nan_counts += nan_count
        all_inf_counts += inf_count
        all_dup_counts += dup_count

        if nan_count > 0 or inf_count > 0:
            print(f"   [!] NaN values: {nan_count:,}  |  Inf values: {inf_count:,}  |  Duplicates: {dup_count:,}")

    # Overall summary
    print("\n" + "=" * 70)
    print(f"  TOTAL ROWS: {total_rows:,}")
    print("=" * 70)

    print("\n  OVERALL LABEL DISTRIBUTION:")
    for label, count in sorted(label_counts.items(), key=lambda x: -x[1]):
        pct = count / total_rows * 100
        bar = "*" * int(pct / 2)
        print(f"   {label:30s} -> {count:>9,}  ({pct:5.2f}%)  {bar}")

    print(f"\n  DATA QUALITY:")
    print(f"   Total NaN values:    {all_nan_counts:,}")
    print(f"   Total Inf values:    {all_inf_counts:,}")
    print(f"   Total Duplicates:    {all_dup_counts:,}")
    print(f"   Total Columns:       79 (78 features + 1 label)")

    benign = label_counts.get("BENIGN", 0)
    attack = total_rows - benign
    print(f"\n  CLASS BALANCE:")
    print(f"   BENIGN (normal):     {benign:>9,}  ({benign/total_rows*100:.1f}%)")
    print(f"   ATTACK (all types):  {attack:>9,}  ({attack/total_rows*100:.1f}%)")
    print(f"   Ratio:               1 attack : {benign/max(attack,1):.1f} benign")


if __name__ == "__main__":
    explore_dataset()
