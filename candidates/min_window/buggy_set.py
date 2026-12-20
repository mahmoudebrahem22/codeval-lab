from collections import defaultdict


def min_window(s, t):
    """Fast sliding window, but treats t as a set so duplicates in t are ignored."""
    if not t:
        return ""
    need = set(t)
    have = defaultdict(int)
    formed, left, best = 0, 0, ""
    for right, ch in enumerate(s):
        if ch in need:
            have[ch] += 1
            if have[ch] == 1:
                formed += 1
        while formed == len(need):
            if not best or right - left + 1 < len(best):
                best = s[left:right + 1]
            c = s[left]
            if c in need:
                have[c] -= 1
                if have[c] == 0:
                    formed -= 1
            left += 1
    return best
