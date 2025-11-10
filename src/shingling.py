import xxhash
import numpy as np


class Shingling:
    def __init__(self, k, mode):
        self.k = k
        self.mode = mode


    def _letter_shingling(self, line):
        return set((xxhash.xxh3_64_intdigest(line[i:i + self.k]) for i in range(len(line) - self.k)))


    def _word_shingling(self, line):
        words = line.split()

        if len(words) < self.k:
            return np.array([])

        return set((xxhash.xxh3_64_intdigest(''.join(words[i:i + self.k])) for i in range(len(words) - self.k+1)))


    def shingling(self, line):
        if self.mode == 'c':
            return self._letter_shingling(line)
        elif self.mode == 'w':
            return self._word_shingling(line)
        else:
            raise ValueError
