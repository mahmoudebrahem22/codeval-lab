def longest_valid_parentheses(s):
    """Elegant recursion that peels one nesting level per call (recursion-depth trap)."""
    def depth(i):
        if i >= len(s) // 2 or s[i] != "(" or s[len(s) - 1 - i] != ")":
            return i
        return depth(i + 1)

    d = depth(0)
    if d and d == len(s) // 2 and len(s) % 2 == 0:
        return len(s)
    best, stack = 0, [-1]
    for i, ch in enumerate(s):
        if ch == "(":
            stack.append(i)
        else:
            stack.pop()
            if stack:
                best = max(best, i - stack[-1])
            else:
                stack.append(i)
    return best
