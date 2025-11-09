import xxhash
import numpy as np


class Shingling:
    def __init__(self, k):
        self.k = k


    def letter_shingling(self, line):
        return np.fromiter((xxhash.xxh3_64_intdigest(line[i:i + self.k]) for i in range(len(line) - self.k))
                           , dtype=np.uint64).reshape(-1, 1)


    # def word_shingling(self):
    #     with open(self.file_path) as f:
    #         return ((xxhash.xxh3_64_intdigest(line[i:i + self.k]) for i in range(len(line) - self.k)) for line in f)
