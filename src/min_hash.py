import random
import numpy as np


class MinHash:
    p = 2_147_483_647  # prime 2^31 - 1

    def __init__(self, num_hash_functions):
        self.num_hash_functions = num_hash_functions

        # 'a' is in the range [1, p-1]
        self.hash_parameter_a = np.fromiter((random.randint(1, self.p - 1) for _ in range(self.num_hash_functions))
                                           , dtype=np.uint64).reshape(1, -1)

        # 'b' is in the range [0, p-1]
        self.hash_parameter_b = np.fromiter((random.randint(0, self.p - 1) for _ in range(self.num_hash_functions))
                                           , dtype=np.uint64).reshape(1, -1)


    def get_signature_matrix(self, shingles_array: np.ndarray):
        s = shingles_array * self.hash_parameter_a + self.hash_parameter_b % self.p
        return np.min(s, axis=0)

