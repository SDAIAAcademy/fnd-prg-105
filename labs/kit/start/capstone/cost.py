"""The measured cost of the run, from run_summary.json, the tenancy's records and the price
sheet, set against the estimate in your sizing note. Yours to write (AI-full); defend each line.

    uv run python cost.py
"""
from liftlab.common import prices, read_json, sar  # noqa: F401


def measured_cost() -> dict:
    """Return the machine's cost, the storage, any rehearsal runs, and the total, in SAR."""
    raise NotImplementedError("write measured_cost")


if __name__ == "__main__":
    print(measured_cost())
