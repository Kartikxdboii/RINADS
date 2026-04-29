"""Quick LSTM retrain on small subset for pipeline integration."""
import os, sys, io, time, numpy as np, pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import torch, torch.nn as nn
from torch.utils.data import Dataset, DataLoader

SPLITS_DIR = r"d:\RINADS\data\splits"
SAVE_PATH = r"d:\RINADS\models\lstm\results\lstm_model.pt"

class Attention(nn.Module):
    def __init__(self, h): super().__init__(); self.l = nn.Linear(h, 1)
    def forward(self, x):
        w = torch.softmax(self.l(x), dim=1)
        return torch.sum(w * x, dim=1), w.squeeze(-1)

class LSTMDetector(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(78, 64, 2, batch_first=True, dropout=0.3)
        self.attention = Attention(64)
        self.classifier = nn.Sequential(
            nn.Linear(64, 32), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(32, 1), nn.Sigmoid())
    def forward(self, x):
        out, _ = self.lstm(x)
        ctx, w = self.attention(out)
        return self.classifier(ctx).squeeze(-1), w

class SeqDS(Dataset):
    def __init__(self, X, y, sl=10):
        n = len(X) - sl + 1
        self.s = np.array([X[i:i+sl] for i in range(n)], dtype=np.float32)
        self.l = y[sl-1:].astype(np.float32)
    def __len__(self): return len(self.l)
    def __getitem__(self, i): return torch.tensor(self.s[i]), torch.tensor(self.l[i])

print("Loading data (50K subset)...")
df = pd.read_csv(os.path.join(SPLITS_DIR, "train.csv"), engine="python", on_bad_lines="skip", nrows=50000)
lc = ["Label","label_encoded","label_binary"]
fc = [c for c in df.columns if c not in lc]
X, y = df[fc].values[:50000], df["label_binary"].values[:50000]
print(f"  Samples: {len(X):,} | Attack: {y.mean()*100:.1f}%")

ds = SeqDS(X, y)
loader = DataLoader(ds, batch_size=256, shuffle=True, num_workers=0)
model = LSTMDetector()
opt = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-5)
crit = nn.BCELoss()

print(f"Training 5 epochs...")
for ep in range(1, 6):
    t = time.time()
    model.train(); total_loss, correct, total = 0, 0, 0
    for seq, lab in loader:
        pred, _ = model(seq)
        loss = crit(pred, lab)
        opt.zero_grad(); loss.backward(); opt.step()
        total_loss += loss.item()
        correct += ((pred >= 0.5).float() == lab).sum().item()
        total += lab.size(0)
    print(f"  Epoch {ep}/5 | Loss:{total_loss/len(loader):.4f} Acc:{correct/total*100:.1f}% | {time.time()-t:.0f}s")

torch.save(model.state_dict(), SAVE_PATH)
print(f"\nSaved to {SAVE_PATH}")
print(f"File size: {os.path.getsize(SAVE_PATH):,} bytes")
