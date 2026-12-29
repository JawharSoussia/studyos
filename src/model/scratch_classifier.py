"""Train a small bag-of-words topic classifier with an explicit PyTorch loop."""
from __future__ import annotations

import json
import random
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data/processed/documents.parquet"
OUTPUT_PATH = ROOT / "experiments/text_classifier.pt"


def tokenize(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", str(text).casefold(), flags=re.UNICODE)


class CourseDataset(Dataset):
    def __init__(self, rows, vocab, max_len: int = 200):
        self.rows, self.vocab, self.max_len = rows, vocab, max_len

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        text, label = self.rows[index]
        ids = [self.vocab.get(word, 1) for word in tokenize(text)[: self.max_len]]
        ids = ids or [1]
        return torch.tensor(ids, dtype=torch.long), torch.tensor(label, dtype=torch.long)


def collate_batch(batch):
    sequences, labels = zip(*batch)
    padded = nn.utils.rnn.pad_sequence(sequences, batch_first=True, padding_value=0)
    return padded, torch.stack(labels)


class TextClassifier(nn.Module):
    def __init__(self, vocab_size: int, n_classes: int, embed_dim: int = 64):
        super().__init__()
        self.embedding = nn.EmbeddingBag(vocab_size, embed_dim, padding_idx=0, mode="mean")
        self.hidden = nn.Linear(embed_dim, 64)
        self.dropout = nn.Dropout(0.25)
        self.output = nn.Linear(64, n_classes)

    def forward(self, token_ids):
        values = self.embedding(token_ids)
        return self.output(self.dropout(torch.relu(self.hidden(values))))


def prepare_data(path: Path = DATA_PATH, seed: int = 42):
    frame = pd.read_parquet(path).dropna(subset=["source_file", "text"])
    frame["label"] = frame["source_file"].map(lambda name: Path(str(name)).stem)
    frame["text"] = frame["text"].astype(str)
    rows = list(zip(frame["text"].tolist(), frame["label"].tolist()))
    labels = sorted(set(label for _, label in rows))
    label_to_id = {label: index for index, label in enumerate(labels)}
    counts = Counter(label for _, label in rows)
    # Deterministic per-class split; keep at least one example in training.
    rng = random.Random(seed)
    train, valid = [], []
    for label in labels:
        group = [row for row in rows if row[1] == label]
        rng.shuffle(group)
        n_valid = min(max(1, round(len(group) * 0.2)), max(0, len(group) - 1))
        valid.extend(group[:n_valid])
        train.extend(group[n_valid:])
    rng.shuffle(train)
    rng.shuffle(valid)
    vocab_counts = Counter(word for text, _ in train for word in tokenize(text))
    vocab = {"<pad>": 0, "<unk>": 1}
    for word, frequency in vocab_counts.most_common(5000):
        if frequency >= 2 and word not in vocab:
            vocab[word] = len(vocab)
    encode = lambda group: [(text, label_to_id[label]) for text, label in group]
    return encode(train), encode(valid), vocab, labels, counts


def train(epochs: int = 12, seed: int = 42) -> dict[str, Any]:
    if epochs < 1:
        raise ValueError("epochs must be positive")
    torch.manual_seed(seed)
    train_rows, valid_rows, vocab, labels, counts = prepare_data(seed=seed)
    if not valid_rows:
        raise ValueError("Need at least two examples per source label for validation")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_loader = DataLoader(CourseDataset(train_rows, vocab), batch_size=16, shuffle=True, collate_fn=collate_batch)
    valid_loader = DataLoader(CourseDataset(valid_rows, vocab), batch_size=32, collate_fn=collate_batch)
    model = TextClassifier(len(vocab), len(labels)).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
    criterion = nn.CrossEntropyLoss()
    history = []
    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for token_ids, target in train_loader:
            token_ids, target = token_ids.to(device), target.to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(token_ids)
            loss = criterion(logits, target)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * target.size(0)
        model.eval()
        correct = total = 0
        with torch.no_grad():
            for token_ids, target in valid_loader:
                logits = model(token_ids.to(device))
                correct += int((logits.argmax(dim=1).cpu() == target).sum())
                total += target.numel()
        row = {"epoch": epoch + 1, "train_loss": total_loss / len(train_rows), "val_accuracy": correct / total}
        history.append(row)
        print(f"epoch {row['epoch']:02}: loss={row['train_loss']:.4f} val_accuracy={row['val_accuracy']:.3f}")
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.cpu().state_dict(), "vocab": vocab, "labels": labels, "history": history}, OUTPUT_PATH)
    print(f"Saved model to {OUTPUT_PATH}; source counts={dict(counts)}; device={device}")
    return {"history": history, "labels": labels, "source_counts": dict(counts), "device": str(device), "model_path": str(OUTPUT_PATH)}


if __name__ == "__main__":
    print(json.dumps(train(), ensure_ascii=False, indent=2))
