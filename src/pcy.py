import argparse
import math
import itertools
from collections import Counter
import pandas as pd

def load_transactions_from_csv(path):
    df = pd.read_csv(path)
    # Build transaction ID
    df['TransID'] = df['Member_number'].astype(str) + '::' + df['Date'].astype(str)
    grouped = df.groupby('TransID')['itemDescription'].apply(lambda s: tuple(sorted(s.astype(str).str.strip())))
    transactions = [set(t) for t in grouped.tolist()]
    return transactions


def pcy(transactions, min_support_fraction, table_size, k_max, verbose=True):
    n = len(transactions)
    min_support = math.ceil(min_support_fraction * n)
    if verbose:
        print(f"Transactions: {n}; support threshold (abs): {min_support}")

    # PASS 1: count singletons and hash pairs into buckets
    freq1 = Counter()
    buckets = [0] * table_size
    for t in transactions:
        items = sorted(t)
        for it in items:
            freq1[it] += 1
        # hash unique pairs
        for a, b in itertools.combinations(items, 2):
            h = abs(hash((a, b))) % table_size
            buckets[h] += 1
    # bucket bitvector: 1 if bucket count >= min_support else 0
    bucket_bits = [1 if c >= min_support else 0 for c in buckets]

    # L1: frequent singletons
    L1 = {frozenset([item]): count for item, count in freq1.items() if count >= min_support}
    if verbose:
        print(f"L1 size: {len(L1)}")
    frequent_itemsets = {}
    frequent_itemsets[1] = L1

    # PREP L1 items for candidate generation
    L1_items = set(next(iter(s)) for s in L1.keys()) if L1 else set()

    # PASS 2: candidate pairs counted only if (a) both singletons frequent, (b) pair's bucket is frequent
    pair_counts = Counter()
    for t in transactions:
        items = sorted([it for it in t if it in L1_items])
        for a, b in itertools.combinations(items, 2):
            h = abs(hash((a, b))) % table_size
            if bucket_bits[h]:
                pair_counts[frozenset([a, b])] += 1
    L2 = {fs: cnt for fs, cnt in pair_counts.items() if cnt >= min_support}
    if verbose:
        print(f"L2 (pairs) frequent: {len(L2)}")
    if L2:
        frequent_itemsets[2] = L2

    # For k >= 3: standard Apriori-level candidate generation and counting
    k = 3
    prev_L = set(L2.keys()) if L2 else set()
    while k <= k_max and prev_L:
        # Join step: produce candidate k-itemsets from (k-1)-itemsets
        prev_list = sorted([tuple(sorted(list(x))) for x in prev_L])
        candidates = set()
        for i in range(len(prev_list)):
            for j in range(i + 1, len(prev_list)):
                A = prev_list[i]; B = prev_list[j]
                # join condition: first k-2 items equal
                if A[:k-2] == B[:k-2]:
                    union = frozenset(sorted(set(A) | set(B)))
                    if len(union) == k:
                        # prune: all (k-1)-subsets must be frequent
                        all_ok = True
                        for subset in itertools.combinations(sorted(union), k-1):
                            if frozenset(subset) not in prev_L:
                                all_ok = False
                                break
                        if all_ok:
                            candidates.add(union)
                else:
                    break
        if not candidates:
            if verbose:
                print(f"No candidates for k={k}. Stopping.")
            break

        # Count candidates
        cand_counts = Counter()
        cand_set = set(candidates)
        for t in transactions:
            if len(t) < k:
                continue
            # generate k-combinations of transaction and check membership
            for comb in itertools.combinations(sorted(t), k):
                fcomb = frozenset(comb)
                if fcomb in cand_set:
                    cand_counts[fcomb] += 1
        Lk = {c: cnt for c, cnt in cand_counts.items() if cnt >= min_support}
        if verbose:
            print(f"k={k} candidates={len(candidates)} frequent={len(Lk)}")
        if Lk:
            frequent_itemsets[k] = Lk
            prev_L = set(Lk.keys())
            k += 1
        else:
            break
    return frequent_itemsets

def generate_association_rules(freq_itemsets, min_confidence, verbose=False):
    support = {}
    for size, d in freq_itemsets.items():
        for itemset, cnt in d.items():
            support[itemset] = cnt

    rules = []
    # iterate over frequent itemsets size >= 2
    for size in sorted([k for k in freq_itemsets.keys() if k >= 2]):
        for itemset in freq_itemsets[size].keys():
            m = size
            # H1: single-item consequents
            H1 = [frozenset([x]) for x in itemset]
            H1_valid = []
            for h in H1:
                antecedent = itemset - h
                if len(antecedent) == 0:
                    continue
                conf = support[itemset] / support[antecedent]
                if conf >= min_confidence:
                    rules.append((antecedent, h, support[itemset], conf))
                    H1_valid.append(h)
            # recursively expand Hm -> Hm+1
            Hm = H1_valid
            curr_size = 1
            while Hm and curr_size < m - 1:
                candidates = []
                for i in range(len(Hm)):
                    for j in range(i + 1, len(Hm)):
                        union = Hm[i] | Hm[j]
                        if len(union) == curr_size + 1:
                            candidates.append(union)
                Hm_plus_1 = []
                for h in candidates:
                    antecedent = itemset - h
                    if len(antecedent) == 0:
                        continue
                    conf = support[itemset] / support[antecedent]
                    if conf >= min_confidence:
                        rules.append((antecedent, h, support[itemset], conf))
                        Hm_plus_1.append(h)
                Hm = Hm_plus_1
                curr_size += 1
    # sort by descending confidence, then support
    rules_sorted = sorted(rules, key=lambda r: (-r[3], -r[2], -(len(r[0]) + len(r[1]))))
    if verbose:
        print(f"Generated {len(rules_sorted)} rules meeting confidence >= {min_confidence}")
    return rules_sorted

def pretty_print_results(freq_itemsets, rules, top_n_rules=10):
    print("\nFrequent itemset counts by size:")
    for k in sorted(freq_itemsets.keys()):
        print(f"  size {k}: {len(freq_itemsets[k])}")
    # for k in sorted(freq_itemsets.keys()):
    #     print(f"\nTop frequent itemsets of size {k}:")
    #     for fs, cnt in sorted(freq_itemsets[k].items(), key=lambda x: -x[1])[:20]:
    #         print(f"  {set(fs)} : {cnt}")
    print(f"\nTop {top_n_rules} association rules by confidence:")
    for i, (ante, cons, sup, conf) in enumerate(rules[:top_n_rules], start=1):
        print(f"{i:2d}. {set(ante)} -> {set(cons)} (support={sup}, confidence={conf:.3f})")

def main():
    parser = argparse.ArgumentParser(description="PCY algorithm + association rules")
    parser.add_argument('--file', '-f', type=str, default='../data/Groceries_dataset.csv',
                        help='CSV file path (Member_number, Date, itemDescription) grouped into transactions')
    parser.add_argument('--s', type=float, default=0.001, help='min support fraction (0..1)')
    parser.add_argument('--table_size', type=int, default=20000, help='hash table size for PCY buckets')
    parser.add_argument('--kmax', type=int, default=4, help='max itemset size to explore')
    parser.add_argument('--conf', type=float, default=0.01, help='min confidence for association rules (0..1)')
    parser.add_argument('--top', type=int, default=10, help='show top-N rules')
    args = parser.parse_args()

    print(f"Loading transactions from {args.file} ...")
    transactions = load_transactions_from_csv(args.file)

    freq_itemsets = pcy(transactions, min_support_fraction=args.s, table_size=args.table_size, k_max=args.kmax, verbose=True)
    rules = generate_association_rules(freq_itemsets, min_confidence=args.conf, verbose=True)
    pretty_print_results(freq_itemsets, rules, top_n_rules=args.top)

if __name__ == '__main__':
    main()
