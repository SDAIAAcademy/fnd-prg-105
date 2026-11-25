"""Count parameters from a model card, turn them into memory, and find the cheapest machine.

    uv run python sizing.py
"""
from pathlib import Path

from liftlab.common import data_dir, prices, read_json, sar, write_json

BYTES = {"fp32": 4, "fp16": 2, "int8": 1, "q4": 0.5}  # q4: 4 bits; real files add a little for scales
OVERHEAD = 1.2        # working memory on top of the weights while the model runs
RUNTIME_GIB = 1.0     # the operating system and the runtime itself
HOURS_PER_NIGHT, NIGHTS = 2, 30


def count_params(card: dict) -> int:
    """Embedding (vocab x dim); per layer: attention 4 x dim x dim, feed-forward 3 x dim x ffn_hidden,
    two norms of dim; a final norm of dim; an output head of vocab x dim unless tied_embeddings."""
    d, v, f = card["dim"], card["vocab"], card["ffn_hidden"]
    per_layer = 4 * d * d + 3 * d * f + 2 * d
    head = 0 if card["tied_embeddings"] else v * d
    return v * d + card["layers"] * per_layer + d + head


def weights_mib(params: float, fmt: str) -> float:
    """The weights alone, in MiB, at a number format of BYTES."""
    return params * BYTES[fmt] / 2**20


def needed_gib(params: float, fmt: str) -> float:
    return weights_mib(params, fmt) * OVERHEAD / 1024 + RUNTIME_GIB


def cheapest_machine(gib: float) -> str | None:
    """The cheapest machine of the price sheet (processors only, not g1) whose memory holds gib."""
    vms = {k: v for k, v in prices()["vm"].items() if "accelerators" not in v}
    fits = [k for k, v in vms.items() if v["memory_gib"] >= gib]
    return min(fits, key=lambda k: vms[k]["per_hour"]) if fits else None


cards = read_json(data_dir() / "model_cards.json")
rows = []
for name in ("S", "M", "X"):
    card = cards[name]
    params = card["params_billion"] * 1e9 if "params_billion" in card else count_params(card)
    for fmt in BYTES:
        need = needed_gib(params, fmt)
        vm = cheapest_machine(need)
        month = prices()["vm"][vm]["per_hour"] * HOURS_PER_NIGHT * NIGHTS if vm else None
        rows.append({"model": name, "params": int(params), "format": fmt, "weights_mib": round(weights_mib(params, fmt), 1),
                     "needs_gib": round(need, 2), "machine": vm, "monthly_sar": None if month is None else round(month, 2)})
        print(f"{name}  {fmt:<5}{int(params):>15,} params  {weights_mib(params, fmt):10.1f} MiB  needs {need:6.2f} GiB  "
              f"-> {vm or 'none of the processor machines'}  {sar(month) + ' per month' if month else ''}")
write_json(Path("results.json"), {"rows": rows})
