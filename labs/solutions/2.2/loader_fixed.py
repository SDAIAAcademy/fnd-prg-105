"""How the operations team loads model weights (fixed: keep the format the file was stored in)."""
import numpy as np


def load_weights(path):
    # convert only where a computation needs it, never the whole model on load
    return np.load(path)
