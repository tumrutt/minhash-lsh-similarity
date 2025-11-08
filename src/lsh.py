from collections import defaultdict
from itertools import combinations

class LSH:
    def __init__(self, bands, rows):
        self.bands = bands
        self.rows = rows
        self.buckets = [defaultdict(set) for _ in range(self.bands)]


    def lsh_banding(self, signatures):
        print(len(signatures[0]))
        assert len(signatures[0]) == self.bands * self.rows

        for doc_id, sig in enumerate(signatures):
            for b in range(self.bands):
                start = b * self.rows
                end = start + self.rows
                band_tuple = tuple(sig[start:end])
                bucket_id = hash(band_tuple)
                self.buckets[b][bucket_id].add(doc_id)


    def collect_candidates(self):
        # collect candidate pairs (those that share a bucket)
        candidates = set()
        for band in self.buckets:
            for docs_in_bucket in band.values():
                if len(docs_in_bucket) > 1:
                    for d1, d2 in combinations(docs_in_bucket, 2):
                        candidates.add((d1, d2))
        return candidates
