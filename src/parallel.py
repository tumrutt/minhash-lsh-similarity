import os
from shingling import Shingling
from min_hash import MinHash


def get_chunk_boundaries(file_path, n_chunks):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    file_size = os.path.getsize(file_path)
    if file_size == 0:
        return []

    # Calculate the ideal size for each chunk
    ideal_chunk_size = file_size / n_chunks
    chunk_boundaries = []

    current_start = 0

    with open(file_path, 'rb') as f:  # Use 'rb' for accurate byte seeking
        for i in range(n_chunks - 1):
            ideal_end = int(current_start + ideal_chunk_size)

            f.seek(min(ideal_end, file_size - 1))

            f.readline()  # Consume the remainder of the current line (if any)

            next_start = f.tell()

            # If we hit EOF, the remaining part is one large chunk
            if next_start >= file_size:
                current_end = file_size
            else:
                current_end = next_start

            chunk_boundaries.append((current_start, current_end))

            current_start = current_end

            if current_start >= file_size:
                break

    # Add the final chunk if there's any remainder left
    if current_start < file_size:
        chunk_boundaries.append((current_start, file_size))

    return chunk_boundaries


def parallel_worker(process_no, file_path, chunk_boundaries, k, m, p, hash_param_a, hash_param_b):
    print(f"Processing process no: {process_no}")

    start, end = chunk_boundaries
    s = Shingling(k, m)
    mh = MinHash(hash_param_a, hash_param_b, p)

    chunk_signature_matrix = []

    with open(file_path, 'rb') as f:
        f.seek(start)

        line_processed = 0
        while f.tell() < end:
            shingle = s.shingling(f.readline().decode('utf-8'))
            if len(shingle) == 0:
                line_processed += 1
                continue
            chunk_signature_matrix.append(mh.get_signature(shingle))

            line_processed += 1
            if line_processed % 10_000 == 0:
                print(f"Process {process_no} has processed {line_processed} lines")

    return process_no, chunk_signature_matrix
