from collections import Counter


def top_k_frequent(words, k):
    """most_common() breaks ties by first-seen order, not alphabetically."""
    return [w for w, _ in Counter(words).most_common(k)]
