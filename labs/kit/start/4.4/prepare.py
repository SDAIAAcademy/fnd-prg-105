"""Lab 4.4: the tenancy as you find it tonight: what an earlier project left behind, the night's
notes, the job's image and its minimal role.

    uv run python prepare.py
"""
from pathlib import Path

from liftlab.tenancy import prepare

here = Path(__file__).resolve().parent
prepare(here, idle=True, image="tagger:1", role=("tagger-role", here / "role_policy.json"))
print("ready: run 'uv run liftcloud inventory' and 'uv run liftcloud meter'")
