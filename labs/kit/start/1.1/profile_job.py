"""Profile the tagging job: which functions take the time, and how many times each is called.

    uv run python profile_job.py

cProfile counts every call, which slows the job down; read the shares, not the seconds. The
paths of files are cut to their names so that the table fits.
"""
import cProfile
import io
import pstats
from pathlib import Path

import tagger
from liftlab.common import data_dir, pick

notes = tagger.load_notes(data_dir() / "notes.jsonl", pick(20000, 3000))
prof = cProfile.Profile()
prof.enable()
tagger.run_serial(notes)
prof.disable()
buf = io.StringIO()
st = pstats.Stats(prof, stream=buf).strip_dirs().sort_stats("tottime")
st.print_stats(8)
text = buf.getvalue()
Path("profile.txt").write_text(text, encoding="utf-8")
print(text[text.find("ncalls") - 3:])
print(f"{len(notes):,} notes profiled; the table is saved in profile.txt")
