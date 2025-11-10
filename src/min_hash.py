import numpy as np
import random
from numba import njit, prange


class MinHash:
    def __init__(self, hash_parameter_a, hash_parameter_b, p):
        self.hash_parameter_a = hash_parameter_a
        self.hash_parameter_b = hash_parameter_b
        self.p = p


    @staticmethod
    def generate_hash_parameters(num_hash_functions, p):
        hash_a = np.fromiter((random.randint(1, p - 1) for _ in range(num_hash_functions)), dtype=np.uint64)
        hash_b = np.fromiter((random.randint(0, p - 1) for _ in range(num_hash_functions)), dtype=np.uint64)

        return hash_a, hash_b


    def get_signature(self, shingles: set):
        # shingles: 1D array of integers
        shingles = np.fromiter(shingles, dtype=np.uint64).reshape(-1, 1)

        return _numba_get_signature(shingles, self.hash_parameter_a, self.hash_parameter_b, self.p)


@njit(cache=True)
def _numba_get_signature(shingles_array, hash_parameter_a, hash_parameter_b, p):
    a = hash_parameter_a
    b = hash_parameter_b

    num_shingles = shingles_array.shape[0]
    num_hash_functions = a.size

    # Initialize signature array to max value (2^64 - 1)
    sig = np.full(num_hash_functions, np.uint64(2 ** 64 - 1), dtype=np.uint64)

    # Iterate over the shingles array (rows)
    for i in range(num_shingles):
        x = shingles_array[i, 0]  # Get the shingle value

        # Calculate the hash for this shingle against all 'K' functions
        for j in range(num_hash_functions):
            current_hash = (x * a[j] + b[j]) % p

            if current_hash < sig[j]:
                sig[j] = current_hash

    return sig
