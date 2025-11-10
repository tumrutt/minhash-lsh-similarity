from collections import defaultdict
from itertools import combinations

class LSH:
    def __init__(self, bands, rows):
        self.bands = bands
        self.rows = rows


    def lsh_banding(self, signatures, b):
        print(f"Processing band {b}...")

        bucket = defaultdict(set)

        for doc_id, sig in enumerate(signatures):
            band_tuple = tuple(sig)
            bucket_id = hash(band_tuple)
            bucket[bucket_id].add(doc_id)

        return bucket


    def collect_candidates(self, all_buckets):
        # collect candidate pairs (those that share a bucket)
        candidates = set()
        for band in all_buckets:
            for docs_in_bucket in band.values():
                if len(docs_in_bucket) > 1:
                    for d1, d2 in combinations(docs_in_bucket, 2):
                        candidates.add((d1, d2))
        return candidates
