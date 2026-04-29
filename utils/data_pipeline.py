"""
RINADS - Data Loading & Preprocessing Pipeline
=================================================

PURPOSE:
    Load the CICIDS2017 dataset, clean it, and prepare it for ML training.
    This is the FIRST step in any ML project - if your data is bad, your
    models will be bad too (garbage in = garbage out).

WHAT THIS SCRIPT DOES (5 Steps):
    1. LOAD     - Read all 8 CSV files into one DataFrame
    2. CLEAN    - Fix column names, remove NaN/Inf, handle duplicates
    3. ENCODE   - Convert text labels to numbers for ML models
    4. NORMALIZE- Scale features to [0,1] range (ML models need this)
    5. SPLIT    - Create train/validation/test sets (70/15/15)

WHY EACH STEP MATTERS:
    - LOAD: We have 8 separate CSV files (one per day of network capture).
      We combine them into one dataset so models learn from ALL traffic patterns.

    - CLEAN: Raw data has problems:
      * Column names have leading spaces (" Flow Duration" instead of "Flow Duration")
      * Some values are NaN (Not a Number) - missing data
      * Some values are Infinity - division by zero in feature extraction
      * Duplicates waste memory and bias the model
      ML models CRASH on NaN/Inf, so we MUST fix these.

    - ENCODE: ML models only understand numbers, not text like "BENIGN".
      We convert labels: BENIGN -> 0, DDoS -> 1, PortScan -> 2, etc.

    - NORMALIZE: Features have wildly different scales:
      * Packet length: 0-1500 bytes
      * Flow duration: 0-120,000,000 microseconds
      * Flow rate: 0-1,000,000 packets/sec
      Without normalization, large-scale features dominate and small ones are ignored.
      We use MinMaxScaler to squeeze everything to [0, 1].

    - SPLIT: We need 3 sets:
      * TRAIN (70%): Model learns from this
      * VALIDATION (15%): Tune hyperparameters, prevent overfitting
      * TEST (15%): Final evaluation (model NEVER sees this during training)
      Using stratified splitting to keep attack type ratios consistent.

KEY CONCEPT - STRATIFIED SPLITTING:
    If our data is 80% benign and 20% attack, we want each split to
    maintain this ratio. Random splitting might accidentally put all
    rare attacks (like Heartbleed with only 11 samples) into one split.
    Stratified splitting prevents this.

USAGE:
    python utils/data_pipeline.py

OUTPUT:
    data/processed/cicids2017_cleaned.csv
    data/splits/train.csv
    data/splits/val.csv
    data/splits/test.csv
    data/processed/label_mapping.json
    data/processed/feature_stats.json
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import os
import json
import time
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler


# ============================================================
# CONFIGURATION
# ============================================================
# Keeping config at the top makes it easy to change paths later
# without hunting through the code.

RAW_DATA_DIR = r"d:\RINADS\MachineLearningCSV"
PROCESSED_DIR = r"d:\RINADS\data\processed"
SPLITS_DIR = r"d:\RINADS\data\splits"

# Split ratios (must sum to 1.0)
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# Random seed for reproducibility
# WHY: Using a fixed seed means you get the SAME splits every time
# you run the script. This is crucial for:
# 1. Debugging - you can reproduce exact results
# 2. Comparisons - different models trained on same data
# 3. Paper/report - others can verify your results
RANDOM_SEED = 42


def load_all_csvs(data_dir: str) -> pd.DataFrame:
    """
    Load all CSV files from the dataset directory into one DataFrame.

    WHY combine all files?
    Each CSV represents one day of network traffic. Different attacks
    happened on different days:
    - Monday: Only normal traffic (baseline)
    - Tuesday: Brute force attacks
    - Wednesday: DoS attacks
    - Thursday: Web attacks + Infiltration
    - Friday: Bot + PortScan + DDoS

    We need ALL days for the model to learn ALL attack patterns.

    Args:
        data_dir: Path to folder containing CSV files

    Returns:
        Combined DataFrame with all network flows
    """
    print("\n[STEP 1/5] LOADING DATA")
    print("-" * 50)

    csv_files = sorted([f for f in os.listdir(data_dir) if f.endswith(".csv")])
    print(f"  Found {len(csv_files)} CSV files")

    dfs = []
    for f in csv_files:
        path = os.path.join(data_dir, f)
        start = time.time()
        df = pd.read_csv(path)
        elapsed = time.time() - start

        short_name = f.replace(".pcap_ISCX.csv", "")
        print(f"  Loaded: {short_name:45s} | {len(df):>9,} rows | {elapsed:.1f}s")
        dfs.append(df)

    # pd.concat joins all DataFrames vertically (stacking rows)
    # ignore_index=True resets row numbers to 0,1,2,...
    combined = pd.concat(dfs, ignore_index=True)
    print(f"\n  TOTAL: {len(combined):,} rows x {len(combined.columns)} columns")

    return combined


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the raw dataset by fixing common data quality issues.

    ISSUES WE FIX:
    1. Column names have leading spaces -> strip them
    2. NaN values (missing data) -> remove those rows
    3. Infinity values (division by zero) -> remove those rows
    4. Duplicate rows -> remove them (saves memory, prevents bias)

    WHY NOT fill NaN/Inf instead of removing?
    In network traffic data, NaN/Inf usually means the flow was
    incomplete or malformed. These aren't "normal" flows we can
    meaningfully impute. Removing them is safer for IDS.
    With ~2.8M rows, losing a few thousand won't hurt.

    Args:
        df: Raw combined DataFrame

    Returns:
        Cleaned DataFrame
    """
    print("\n[STEP 2/5] CLEANING DATA")
    print("-" * 50)
    original_rows = len(df)

    # Fix 1: Strip whitespace from column names
    # The CICIDS2017 dataset has leading spaces in column names
    # like " Flow Duration" instead of "Flow Duration"
    df.columns = df.columns.str.strip()
    print(f"  Fixed column names (stripped whitespace)")

    # Fix 2: Remove NaN values
    nan_before = df.isna().sum().sum()
    nan_cols = df.columns[df.isna().any()].tolist()
    df = df.dropna()
    nan_removed = original_rows - len(df)
    print(f"  Removed {nan_removed:,} rows with NaN values")
    if nan_cols:
        print(f"    NaN found in columns: {nan_cols}")

    # Fix 3: Remove Infinity values
    # np.isinf() checks for both +inf and -inf
    # We only check numeric columns (text columns can't be inf)
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    inf_mask = np.isinf(df[numeric_cols]).any(axis=1)
    inf_count = inf_mask.sum()
    df = df[~inf_mask]
    print(f"  Removed {inf_count:,} rows with Infinity values")

    # Fix 4: Remove exact duplicate rows
    dup_count = df.duplicated().sum()
    df = df.drop_duplicates()
    print(f"  Removed {dup_count:,} duplicate rows")

    # Reset index after removing rows
    df = df.reset_index(drop=True)

    final_rows = len(df)
    removed_total = original_rows - final_rows
    print(f"\n  Result: {original_rows:,} -> {final_rows:,} rows")
    print(f"  Removed: {removed_total:,} rows ({removed_total/original_rows*100:.2f}%)")

    return df


def encode_labels(df: pd.DataFrame) -> tuple:
    """
    Convert text labels to numeric values for ML models.

    WHY?
    ML algorithms work with numbers. "BENIGN" means nothing to a
    neural network. We map each label to a unique integer:
      BENIGN -> 0
      DDoS   -> 1
      PortScan -> 2
      ... etc

    We also save the mapping to a JSON file so we can convert
    predictions BACK to text labels later (for the dashboard).

    IMPORTANT: We also create a BINARY label:
      0 = Normal (BENIGN)
      1 = Attack (any attack type)
    This is useful for the first model (Isolation Forest) which
    only needs to know "normal vs anomaly".

    Args:
        df: Cleaned DataFrame with "Label" column

    Returns:
        tuple: (DataFrame with encoded labels, label_mapping dict)
    """
    print("\n[STEP 3/5] ENCODING LABELS")
    print("-" * 50)

    # Clean label values (strip whitespace)
    df["Label"] = df["Label"].str.strip()

    # Show distribution BEFORE encoding
    label_dist = df["Label"].value_counts()
    print("  Label distribution:")
    total = len(df)
    for label, count in label_dist.items():
        pct = count / total * 100
        print(f"    {label:30s} -> {count:>9,}  ({pct:5.2f}%)")

    # Create label mapping: text -> integer
    unique_labels = sorted(df["Label"].unique())
    label_mapping = {label: idx for idx, label in enumerate(unique_labels)}

    # Make sure BENIGN is always 0 (convention in IDS research)
    if "BENIGN" in label_mapping:
        # Swap so BENIGN = 0
        benign_idx = label_mapping["BENIGN"]
        if benign_idx != 0:
            # Find what currently has index 0 and swap
            for k, v in label_mapping.items():
                if v == 0:
                    label_mapping[k] = benign_idx
                    break
            label_mapping["BENIGN"] = 0

    print(f"\n  Label mapping:")
    for label, idx in sorted(label_mapping.items(), key=lambda x: x[1]):
        print(f"    {idx:2d} = {label}")

    # Apply mapping: create numeric label column
    df["label_encoded"] = df["Label"].map(label_mapping)

    # Create binary label: 0 = normal, 1 = attack
    # This is for Pass 1 (Isolation Forest) which only does binary detection
    df["label_binary"] = (df["Label"] != "BENIGN").astype(int)

    attack_count = df["label_binary"].sum()
    normal_count = len(df) - attack_count
    print(f"\n  Binary labels:")
    print(f"    Normal (0): {normal_count:>9,}  ({normal_count/total*100:.1f}%)")
    print(f"    Attack (1): {attack_count:>9,}  ({attack_count/total*100:.1f}%)")

    return df, label_mapping


def normalize_features(df: pd.DataFrame) -> tuple:
    """
    Scale all numeric features to [0, 1] range using MinMaxScaler.

    WHY NORMALIZE?
    Imagine two features:
      - Packet length: ranges from 0 to 1,500
      - Flow duration: ranges from 0 to 120,000,000

    Without normalization, the flow duration DOMINATES because its
    values are much larger. The model thinks duration is "more important"
    just because the numbers are bigger. That's wrong!

    MinMaxScaler formula:
      X_normalized = (X - X_min) / (X_max - X_min)

    This squeezes every feature into [0, 1], so they're all equally
    weighted and the model judges by PATTERNS, not scale.

    We save the scaler statistics (min/max for each feature) so we
    can apply THE SAME normalization to new data during prediction.

    Args:
        df: DataFrame with encoded labels

    Returns:
        tuple: (DataFrame with normalized features, feature_stats dict)
    """
    print("\n[STEP 4/5] NORMALIZING FEATURES")
    print("-" * 50)

    # Separate features from labels
    # We normalize ONLY the features, NOT the labels
    label_cols = ["Label", "label_encoded", "label_binary"]
    feature_cols = [col for col in df.columns if col not in label_cols]

    print(f"  Feature columns: {len(feature_cols)}")
    print(f"  Label columns: {label_cols}")

    # Fit MinMaxScaler on features
    scaler = MinMaxScaler()
    df[feature_cols] = scaler.fit_transform(df[feature_cols])

    # Save feature statistics for later use (during prediction)
    feature_stats = {
        "feature_columns": feature_cols,
        "min_values": dict(zip(feature_cols, scaler.data_min_.tolist())),
        "max_values": dict(zip(feature_cols, scaler.data_max_.tolist())),
        "n_features": len(feature_cols),
    }

    # Verify normalization worked
    print(f"  All features scaled to [0, 1]")
    print(f"  Min value across all features: {df[feature_cols].min().min():.4f}")
    print(f"  Max value across all features: {df[feature_cols].max().max():.4f}")

    return df, feature_stats


def split_data(df: pd.DataFrame) -> tuple:
    """
    Split data into train/validation/test sets with STRATIFIED sampling.

    WHY 3 SETS (not just train/test)?
    - TRAIN (70%): Model learns patterns from this data
    - VALIDATION (15%): Used DURING training to tune hyperparameters
      and check for overfitting (model memorizing instead of learning)
    - TEST (15%): Used ONLY ONCE at the very end for final evaluation
      This gives an honest estimate of real-world performance

    WHY STRATIFIED?
    Some attacks are very rare (Heartbleed has only 11 samples!).
    Random splitting might put ALL 11 into the training set and ZERO
    into the test set. Then we can't evaluate Heartbleed detection!
    Stratified splitting ensures each set has the same PROPORTION
    of each attack type.

    Args:
        df: Normalized DataFrame with labels

    Returns:
        tuple: (train_df, val_df, test_df)
    """
    print("\n[STEP 5/5] SPLITTING DATA (70/15/15)")
    print("-" * 50)

    # Features (X) and labels (y)
    # We use label_encoded for stratification because it has
    # the most detail (all 15 attack types vs just binary)
    y = df["label_encoded"]

    # First split: 70% train, 30% temp (which becomes 15% val + 15% test)
    train_df, temp_df = train_test_split(
        df,
        test_size=(1 - TRAIN_RATIO),  # 0.30
        random_state=RANDOM_SEED,
        stratify=y,  # Keep class proportions
    )

    # Second split: Split the 30% into 50/50 (= 15% val + 15% test)
    y_temp = temp_df["label_encoded"]
    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.5,  # 50% of 30% = 15% of total
        random_state=RANDOM_SEED,
        stratify=y_temp,
    )

    # Reset indices
    train_df = train_df.reset_index(drop=True)
    val_df = val_df.reset_index(drop=True)
    test_df = test_df.reset_index(drop=True)

    total = len(df)
    print(f"  Train: {len(train_df):>9,} rows ({len(train_df)/total*100:.1f}%)")
    print(f"  Val:   {len(val_df):>9,} rows ({len(val_df)/total*100:.1f}%)")
    print(f"  Test:  {len(test_df):>9,} rows ({len(test_df)/total*100:.1f}%)")

    # Verify stratification: check binary label ratio in each split
    print(f"\n  Attack ratio verification (should be ~same in all splits):")
    for name, split_df in [("Train", train_df), ("Val", val_df), ("Test", test_df)]:
        ratio = split_df["label_binary"].mean() * 100
        print(f"    {name}: {ratio:.2f}% attack")

    return train_df, val_df, test_df


def save_outputs(train_df, val_df, test_df, label_mapping, feature_stats):
    """Save all processed data and metadata to disk."""
    print("\n[SAVING OUTPUTS]")
    print("-" * 50)

    # Ensure output directories exist
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(SPLITS_DIR, exist_ok=True)

    # Save splits as CSV
    train_df.to_csv(os.path.join(SPLITS_DIR, "train.csv"), index=False)
    val_df.to_csv(os.path.join(SPLITS_DIR, "val.csv"), index=False)
    test_df.to_csv(os.path.join(SPLITS_DIR, "test.csv"), index=False)
    print(f"  Saved train.csv ({len(train_df):,} rows)")
    print(f"  Saved val.csv ({len(val_df):,} rows)")
    print(f"  Saved test.csv ({len(test_df):,} rows)")

    # Save label mapping as JSON
    # This lets us convert numeric predictions back to text labels
    mapping_path = os.path.join(PROCESSED_DIR, "label_mapping.json")
    with open(mapping_path, "w") as f:
        json.dump(label_mapping, f, indent=2)
    print(f"  Saved label_mapping.json")

    # Save feature statistics as JSON
    # This is needed to normalize new data during prediction
    stats_path = os.path.join(PROCESSED_DIR, "feature_stats.json")
    with open(stats_path, "w") as f:
        json.dump(feature_stats, f, indent=2)
    print(f"  Saved feature_stats.json")


def main():
    """
    Main pipeline: Load -> Clean -> Encode -> Normalize -> Split -> Save

    This is the complete data preprocessing pipeline for RINADS.
    Run this ONCE to prepare the dataset, then use the splits
    directly in model training scripts.
    """
    print("=" * 60)
    print("  RINADS - DATA PREPROCESSING PIPELINE")
    print("=" * 60)
    start_time = time.time()

    # Step 1: Load all CSV files
    df = load_all_csvs(RAW_DATA_DIR)

    # Step 2: Clean the data
    df = clean_data(df)

    # Step 3: Encode text labels to numbers
    df, label_mapping = encode_labels(df)

    # Step 4: Normalize features to [0, 1]
    df, feature_stats = normalize_features(df)

    # Step 5: Split into train/val/test
    train_df, val_df, test_df = split_data(df)

    # Save everything
    save_outputs(train_df, val_df, test_df, label_mapping, feature_stats)

    elapsed = time.time() - start_time
    print(f"\n{'=' * 60}")
    print(f"  PIPELINE COMPLETE in {elapsed:.1f} seconds")
    print(f"  Output: {SPLITS_DIR}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
