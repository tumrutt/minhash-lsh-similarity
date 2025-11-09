import numpy as np
import random


class MinHash:
    def __init__(self, hash_parameter_a, hash_parameter_b, p):
        self.hash_parameter_a = hash_parameter_a
        self.hash_parameter_b = hash_parameter_b
        self.p = p


    @staticmethod
    def generate_hash_parameters(num_hash_functions, p):
        hash_a = np.fromiter((random.randint(1, p - 1) for _ in range(num_hash_functions)), dtype=np.uint64).reshape(1, -1)
        hash_b = np.fromiter((random.randint(0, p - 1) for _ in range(num_hash_functions)), dtype=np.uint64).reshape(1, -1)

        return hash_a, hash_b


    def get_signature_matrix(self, shingles_array: np.ndarray):
        s = (shingles_array * self.hash_parameter_a + self.hash_parameter_b) % self.p
        return np.min(s, axis=0)

