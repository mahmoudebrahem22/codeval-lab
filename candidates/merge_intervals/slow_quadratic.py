def merge_intervals(intervals):
    """Correct, but scans every already-merged interval for each new one: O(n^2)."""
    result = []
    for start, end in sorted(intervals):
        for r in result:
            if start <= r[1] and end >= r[0]:
                r[0] = min(r[0], start)
                r[1] = max(r[1], end)
                break
        else:
            result.append([start, end])
    return result
