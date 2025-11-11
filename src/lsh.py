from collections import defaultdict


class LSH:
    def __init__(self, bands, rows):
        self.bands = bands
        self.rows = rows


    def lsh_banding(self, signatures):
        bucket = defaultdict(set)

        for doc_id, sig in enumerate(signatures):
            band_tuple = tuple(sig)
            bucket_id = hash(band_tuple)
            bucket[bucket_id].add(doc_id)

        return bucket


    def collect_clusters(self, all_buckets):
        parent = {}

        def find(x):
            if parent.setdefault(x, x) != x:
                parent[x] = find(parent[x])
            return parent[x]

        def union(a, b):
            ra = find(a)
            rb = find(b)
            if ra == rb:
                return
            parent[rb] = ra

        # Union all docs that appear together in any bucket
        for band in all_buckets:
            for docs in band.values():
                if len(docs) <= 1:
                    continue
                docs_list = list(docs)
                first = docs_list[0]
                for d in docs_list[1:]:
                    union(first, d)

        # Build clusters from parents
        clusters = defaultdict(set)
        for doc in parent.keys():
            clusters[find(doc)].add(doc)

        return clusters
