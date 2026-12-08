"""What the placements cost a month, from placed.json and the price sheet.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json


def month_sar(n_bytes: int, region: str) -> float:
    """One month of n_bytes in object storage: GiB x object_storage_per_gib_month x the region's
    factor, plus one upload at put_per_1000."""
    raise NotImplementedError("write month_sar")


rows = [r for r in read_json(Path("placed.json")) if r["status"] == "placed"]
res = {r["dataset"]: round(month_sar(r["bytes"], r["region"]), 8) for r in rows}
for k, v in res.items():
    print(f"{k:<26} {v:.6f} SAR a month")
res["total"] = round(sum(res.values()), 8)
print(f"total {sar(res['total'])} a month; the tenancy's meter for this lab: {sar(read_json(Path('teardown.json'))['total_cost_sar'])}")
write_json(Path("results.json"), res)
