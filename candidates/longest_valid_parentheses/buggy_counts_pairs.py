def longest_valid_parentheses(s):
    """Counts matched pairs overall, which is not the same as a contiguous substring."""
    open_count = pairs = 0
    for ch in s:
        if ch == "(":
            open_count += 1
        elif open_count:
            open_count -= 1
            pairs += 1
    return pairs * 2
