from collections import Counter


def top_k_frequent(words, k):
    """Sort distinct words by (-count, word); O(u log u)."""
    counts = Counter(words)
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]
