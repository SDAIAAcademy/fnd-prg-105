"""The team's first refresh script, as received: no timeout, no retries, no look at the status.

    uv run python naive.py --self-serve

(--self-serve starts the flaky mock inside this process; or start it in a second terminal with
--profile flaky and leave --self-serve out.) Run it once and read what happens. Do not fix it:
client.py is where the fix goes.
"""
import argparse
import contextlib
import time

from liftlab.mockapi import serve
from liftlab.webcall import api_key, get_json
from refresh import night_list


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--self-serve", action="store_true")
    a = ap.parse_args()
    if not api_key():
        raise SystemExit("no LIFTLAB_API_KEY: copy .env.example to .env in the workspace")
    prices, t0, part = {}, time.perf_counter(), None
    ctx = serve("flaky", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
    with ctx as (port, _):
        try:
            for part in night_list():
                t = time.perf_counter()
                _, _, body = get_json(port, f"/v1/parts/{part}/price")  # no timeout: waits as long as it takes
                prices[part] = body.get("price_sar")
                if time.perf_counter() - t > 1:
                    print(f"{part}: waited {time.perf_counter() - t:.1f} s")
        except Exception as e:  # the script as received simply died here; this line says why
            print(f"the run stopped at {part} after {len(prices)} parts and {time.perf_counter() - t0:.1f} s: "
                  f"{type(e).__name__}")
            raise SystemExit(1)
    missing = [p for p, v in prices.items() if v is None]
    print(f"{len(prices)} parts in {time.perf_counter() - t0:.1f} s; {len(missing)} without a price")


if __name__ == "__main__":
    main()
