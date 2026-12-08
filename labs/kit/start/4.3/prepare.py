"""Lab 4.3: empty the stand-in tenancy, put the night's notes in the notes bucket, push the job's
image, and add the finance team's bucket, which the job has no business reading.

    uv run python prepare.py
"""
from pathlib import Path

from liftlab import cloud
from liftlab.tenancy import prepare

here = Path(__file__).resolve().parent
prepare(here, image="tagger:1")
cloud.main(["bucket", "create", "lift-finance-a", "--region", "A"])
quote = here / "quote_sample.json"
quote.write_text('{"quote": "Q-000417", "building": "B-0217", "total_sar": 1840.00}\n', encoding="utf-8")
cloud.main(["put", "lift-finance-a", "quotes/Q-000417.json", str(quote), "--class", "restricted"])
quote.unlink()
print("ready: the notes, the image tagger:1 and the finance team's bucket; no role yet")
