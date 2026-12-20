def top_k_frequent(words, k):
    """Correct ordering, but list membership + list.count make it O(n * distinct)."""
    distinct = []
    for w in words:
        if w not in distinct:
            distinct.append(w)
    counts = {w: words.count(w) for w in distinct}
    return sorted(distinct, key=lambda w: (-counts[w], w))[:k]
