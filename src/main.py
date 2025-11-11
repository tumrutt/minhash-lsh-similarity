import time
import numpy as np
from joblib import Parallel, delayed
import argparse

from parallel import get_chunk_boundaries, parallel_worker
from lsh import LSH
from min_hash import MinHash


def main():
    parser = argparse.ArgumentParser(description="Parallel MinHash + LSH pipeline")
    parser.add_argument("--workers", type=int, default=8, help="Number of parallel workers")
    parser.add_argument("--k", type=int, default=5, help="Shingle size (k)")
    parser.add_argument("--num-hashes", type=int, default=100, help="Number of MinHash functions")
    parser.add_argument("--file", type=str, default="../data/cleaned_data.csv", help="Input file path")
    parser.add_argument("--bands", type=int, default=10, help="Number of bands for LSH")
    parser.add_argument("--mode", type=str, default='w', help="Shingling mode word or character (w/c)")
    args = parser.parse_args()

    n_workers = args.workers
    k = args.k
    m = args.mode
    num_hashes = args.num_hashes
    p = 2_147_483_647  # prime 2^31 - 1
    file_path = args.file
    bands = args.bands
    rows = num_hashes // bands

    if bands * rows != num_hashes:
        raise ValueError(f"bands * rows must be equal to num_hashes ({num_hashes})")

    print(f"Running with: workers={n_workers}, mode={m}, k={k}, num_hashes={num_hashes}, "
          f"bands={bands}, rows={rows}")


    start_time = time.time()
    print(f"Starting Shingling and MinHashing")

    hash_param_a, hash_param_b = MinHash.generate_hash_parameters(num_hashes, p)
    chunk_boundaries = get_chunk_boundaries(file_path, n_workers)

    with Parallel(n_jobs=n_workers) as parallel:  # make joblib reuse workers
        results = parallel(
            delayed(parallel_worker) (
                process_no, file_path, chunk_boundaries, k, m, p, hash_param_a, hash_param_b
            ) for process_no, chunk_boundaries in enumerate(chunk_boundaries)
        )
    
        print("Shingle + MinHash took:", time.time() - start_time)
    
    
        start_time = time.time()
        all_signatures = []
        i = 0
        while i < n_workers:
            for process_no, data in results:
                if process_no == i:
                    all_signatures.extend(data)
                    i += 1
    
        all_signatures = np.array(all_signatures)
        print(all_signatures.shape)
        n_docs, num_hashes = all_signatures.shape
        banded_signatures = all_signatures.reshape(n_docs, bands, rows)
        print("Collecting the results took:", time.time() - start_time)
    
        start = time.time()
    
        # Run LSH on all collected signatures
        lsh =  LSH(bands, rows)
        lsh_results = parallel(
            delayed(lsh.lsh_banding)(
                banded_signatures[:, b, :]
            ) for b in range(bands)
        )
    
        all_buckets = []
        for bucket in lsh_results:
            all_buckets.append(bucket)

    candidates = lsh.collect_candidates(all_buckets)
    print("Candidate pairs:", len(candidates))  # 4620564

    print("LSH took:", time.time() - start)


if __name__ == "__main__":
    start = time.time()
    main()
    print("Total time taken: ", time.time() - start)
