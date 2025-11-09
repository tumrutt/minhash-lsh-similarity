import time
from joblib import Parallel, delayed

from parallel import get_chunk_boundaries, parallel_worker
from lsh import LSH
from min_hash import MinHash


def main():
    n_workers = 8
    k = 5
    num_hashes = 100
    p = 2_147_483_647  # prime 2^31 - 1
    file_path = "../data/cleaned_data.csv"


    start_time = time.time()
    print(f"Starting Shingling and MinHashing")

    hash_param_a, hash_param_b = MinHash.generate_hash_parameters(num_hashes, p)
    chunk_boundaries = get_chunk_boundaries(file_path, n_workers)

    results = Parallel(n_jobs=n_workers)(
        delayed(parallel_worker) (
            process_no, file_path, chunk_boundaries, k, p, hash_param_a, hash_param_b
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
    print("Collecting the results took:", time.time() - start_time)


    # Run LSH on all collected signatures
    lsh =  LSH(10, 10)
    lsh.lsh_banding(all_signatures)
    candidates = lsh.collect_candidates()
    print("Candidate pairs:", len(candidates))
    print(candidates)



if __name__ == "__main__":
    main()
