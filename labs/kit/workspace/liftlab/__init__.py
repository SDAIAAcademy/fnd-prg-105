"""The lab package of FND-PRG-105: the tagging job, a resource monitor, the mock parts API and a
local stand-in of the training cloud tenancy. Everything here is synthetic and runs on a laptop."""
import sys

_previous_hook = sys.excepthook


def _friendly(kind, value, tb):
    # an exercise not written yet is a step to do, not a crash: say which one and stop
    if issubclass(kind, NotImplementedError):
        print(f"not written yet: {value}. Write it, then run this again.", file=sys.stderr)
        return
    if issubclass(kind, FileNotFoundError) and getattr(value, "filename", None):
        print(f"missing file: {value.filename}. Run the step that writes it first.", file=sys.stderr)
        return
    _previous_hook(kind, value, tb)


sys.excepthook = _friendly
