import numpy as np

def normalize(values: list[float]):
    arr = np.array(values, dtype=float)
    return arr.reshape(1, -1)