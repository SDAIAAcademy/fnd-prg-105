# The lab workspace of FND-PRG-105

One folder per lab (`1.1` to `4.4`), the capstone folder, the synthetic data of the lift
maintenance company in `data/`, and the lab package `liftlab`.

```
copy .env.example .env        (macOS and Linux: cp .env.example .env)
uv sync
uv run lab.py list
uv run lab.py machine
```

Each lab page says which commands to run inside its folder. `uv run lab.py check <id>` checks
what a lab asks for; it never prints an answer. `LIFTLAB_QUICK=1` makes every lab use the small
sizes. The prices in `data/price_sheet.json` are the course's own illustrative training prices,
not any provider's.
