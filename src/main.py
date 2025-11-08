import sys

import numpy as np

from shingling import Shingling
from min_hash import MinHash
from lsh import LSH

def main():
    print("Hello from de2025t1-a2-tumrutt!")
    print("Curretly using", sys.version)
    print("GIL is enabled?", sys._is_gil_enabled())

    s = Shingling("../data/cleaned_data.csv", 5)
    mh = MinHash(100)
    lsh =  LSH(10, 10)

    signatures = []

    shingles = s.letter_shingling()

    for shingle in shingles:
        signatures.append(mh.get_signature_matrix(np.fromiter(shingle, dtype=np.uint64).reshape(-1, 1)))

    s.close_file()

    lsh.lsh_banding(signatures)
    print(lsh.collect_candidates())



if __name__ == "__main__":
    main()
