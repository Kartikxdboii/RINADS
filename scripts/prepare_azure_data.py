"""Create smaller data files for Azure ML upload."""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import pandas as pd

SPLITS_DIR = r"d:\RINADS\data\splits"
OUTPUT_DIR = r"d:\RINADS\data\azure_upload"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Loading train.csv...")
train = pd.read_csv(os.path.join(SPLITS_DIR, "train.csv"), engine="python", on_bad_lines="skip")
train_small = train.iloc[:300000]
out = os.path.join(OUTPUT_DIR, "train_small.csv")
train_small.to_csv(out, index=False)
print(f"  Saved {len(train_small):,} rows -> {os.path.getsize(out)/1024/1024:.1f} MB")

print("Loading val.csv...")
val = pd.read_csv(os.path.join(SPLITS_DIR, "val.csv"), engine="python", on_bad_lines="skip")
val_small = val.iloc[:60000]
out = os.path.join(OUTPUT_DIR, "val_small.csv")
val_small.to_csv(out, index=False)
print(f"  Saved {len(val_small):,} rows -> {os.path.getsize(out)/1024/1024:.1f} MB")

print("Loading test.csv...")
test = pd.read_csv(os.path.join(SPLITS_DIR, "test.csv"), engine="python", on_bad_lines="skip")
test_small = test.iloc[:60000]
out = os.path.join(OUTPUT_DIR, "test_small.csv")
test_small.to_csv(out, index=False)
print(f"  Saved {len(test_small):,} rows -> {os.path.getsize(out)/1024/1024:.1f} MB")

print("DONE!")
