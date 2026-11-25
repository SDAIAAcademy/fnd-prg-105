"""How the operations team loads model weights."""
import numpy as np


def load_weights(path):
    # every model computes in the same format, so convert on load
    return np.load(path).astype(np.float32)
