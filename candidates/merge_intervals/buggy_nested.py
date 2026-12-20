def merge_intervals(intervals):
    """Looks right on the happy path but overwrites the end of nested intervals."""
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = end  # BUG: should be max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged
