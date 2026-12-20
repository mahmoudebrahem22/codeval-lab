from collections import Counter


def min_window(s, t):
    """Correct brute force: try every window size, smallest first."""
    if not t or len(t) > len(s):
        return ""
    need = Counter(t)
    for size in range(len(t), len(s) + 1):
        for i in range(len(s) - size + 1):
            if not need - Counter(s[i:i + size]):
                return s[i:i + size]
    return ""
