"""Lab 4.1: empty the stand-in tenancy, put the night's notes in the notes bucket, create the
role the platform engineer gave the job for today, and lay out the job's folder as a colleague
left it.

    uv run python prepare.py
"""
import shutil
from pathlib import Path

from liftlab.common import data_dir, workspace
from liftlab.tenancy import prepare

here = Path(__file__).resolve().parent
prepare(here, role=("tagger-role", here / "role_policy.json"))
# what a colleague left in the folder while testing: a copy of the notes and the workspace's .env
(here / "job" / "data").mkdir(exist_ok=True)
shutil.copy2(data_dir() / "notes.jsonl", here / "job" / "data" / "notes_copy.jsonl")
shutil.copy2(workspace() / ".env.example", here / "job" / ".env")
print("job/ is ready as your colleague left it; next: complete job/Containerfile")
