# A2 :)
## Task I
General Outline:  
LSH and Min Hash are multiprocessed using joblib. The cleaned file is separated to $n$ equal chunks for $n$ = numebr of workers. The results are combined and passed into LSH for hashing. LSH is also multiprocessed, resusing the same workers from before. In LSH, each worker gets a band to process.

### Task I.1
I used Polars to clean the data and saved it as a csv file (1 line per document).  
  
For shingling, I use simple python functions like line[i:i+k] to generate shingles, but I return a generator to the minhash function instead of initializing everything.

### Task I.2
For minhashing, I used numpy arrays and operations to leverage numba njit compiler's speed. The hash parameter a and b are precomputed once.

### Task I.3
LSH banding is also implemented in a very straight-forward fashioned using a for loop. I stored {hash_value:doc_id}, the hash_value is then used to union doc_ids from different bands.

### Task I.4
1) I sampled 10,000 random lines from the cleaned files and generated an answer key file for all pairs using jaccard similarity. I applied a normal grid search to find the best parameters using f1-score and the result was `k: 2, num_hashes: 110, bands: 11`.
  
2) In an ideal S-curve, the probability of sharing an LSH bucket for every documents whose similarity $\geq$ s should be 1, and 0 otherwise. With my implementation, it was not an ideal S-curve as I had quite a bit of false negatives and false positives (~20% each) for threshold $s = 0.8$, but the precision and recall were both around 83%. Comparing it to the S-curve equation $1-(1-s^r)^b = 1-(1-0.8^{10})^{11} \approx 0.71$, I'd say that it was not that far off.

3) Using my parameters, my pipeline ran in 54s on average compared to crc32 in python that takes on average 1.5s.
