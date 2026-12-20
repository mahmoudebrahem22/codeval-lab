from collections import Counter


def min_window(s, t):
    """Sliding window with a 'missing' counter: O(len(s) + len(t))."""
    if not t or len(t) > len(s):
        return ""
    need, missing = Counter(t), len(t)
    best_len, best, left = len(s) + 1, (0, 0), 0
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        if missing == 0:
            while need[s[left]] < 0:
                need[s[left]] += 1
                left += 1
            if right - left + 1 < best_len:
                best_len, best = right - left + 1, (left, right + 1)
            need[s[left]] += 1
            missing += 1
            left += 1
    return s[best[0]:best[1]] if best_len <= len(s) else ""
