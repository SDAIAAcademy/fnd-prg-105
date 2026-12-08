"""Write random weights for the synthetic models at fp32 and fp16 into weights/.

    uv run python make_weights.py

Nothing is downloaded: the numbers are random (seed 105), shaped like the model cards. Model M is
written in full mode only. Each file is one flat array saved with numpy (a small header, then the
numbers).
"""
from pathlib import Path

import numpy as np

from liftlab.common import data_dir, pick, read_json


def count(card: dict) -> int:
    d, v, f = card["dim"], card["vocab"], card["ffn_hidden"]
    return v * d + card["layers"] * (4 * d * d + 3 * d * f + 2 * d) + d + (0 if card["tied_embeddings"] else v * d)


cards = read_json(data_dir() / "model_cards.json")
out = Path("weights")
out.mkdir(exist_ok=True)
rng = np.random.default_rng(105)
for name in pick(["S", "M"], ["S"]):
    n = count(cards[name])
    w = rng.standard_normal(n, dtype=np.float32) * 0.02
    for fmt, dtype in (("fp32", np.float32), ("fp16", np.float16)):
        path = out / f"{name}_{fmt}.npy"
        np.save(path, w.astype(dtype))
        print(f"{path.name:<12}{n:>12,} numbers  {path.stat().st_size / 2**20:8.1f} MiB")
    del w
