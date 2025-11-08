import xxhash


class Shingling:
    def __init__(self, file_path, k):
        self.k = k
        self.f = open(file_path, 'r')


    def letter_shingling(self):
        return ((xxhash.xxh3_64_intdigest(line[i:i + self.k]) for i in range(len(line) - self.k)) for line in self.f)


    def close_file(self):
        self.f.close()

    # def word_shingling(self):
    #     with open(self.file_path) as f:
    #         return ((xxhash.xxh3_64_intdigest(line[i:i + self.k]) for i in range(len(line) - self.k)) for line in f)
