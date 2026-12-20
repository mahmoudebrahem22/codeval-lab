"""Evaluation tasks.

Each task has: a prompt, the traps that usually fool models, a trusted
reference solution, and cases split into basic / edge / performance.
Performance cases compute their expected output with the reference solution.
"""
from __future__ import annotations

import random
from collections import Counter
from functools import lru_cache

from .task import Case, Task


# --------------------------------------------------------------------------
# Reference solutions
# --------------------------------------------------------------------------
def _merge_intervals(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def _longest_valid_parentheses(s):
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


def _top_k_frequent(words, k):
    counts = Counter(words)
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]


def _min_window(s, t):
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


# --------------------------------------------------------------------------
# Task builders
# --------------------------------------------------------------------------
def _merge_task() -> Task:
    rng = random.Random(7)
    big = []
    for _ in range(200_000):
        s = rng.randint(0, 10_000_000)
        big.append([s, s + rng.randint(0, 50)])
    return Task(
        id="merge_intervals",
        title="Merge overlapping closed intervals",
        entry_point="merge_intervals",
        prompt=("Write merge_intervals(intervals) that merges all overlapping closed integer "
                "intervals [start, end] and returns them sorted. Intervals that only touch "
                "(e.g. [1,4] and [4,5]) must be merged. Input may be unsorted and must not "
                "be mutated."),
        traps=["forgetting to sort", "using < instead of <= for touching intervals",
               "overwriting end instead of max() for nested intervals",
               "O(n^2) merging that times out on 200k intervals"],
        reference=_merge_intervals,
        cases=[
            Case([[[1, 3], [2, 6], [8, 10], [15, 18]]], [[1, 6], [8, 10], [15, 18]], "textbook example"),
            Case([[]], [], "empty input", "edge"),
            Case([[[1, 4], [4, 5]]], [[1, 5]], "touching intervals merge", "edge"),
            Case([[[1, 10], [2, 3], [4, 5]]], [[1, 10]], "nested intervals", "edge"),
            Case([[[5, 6], [1, 2], [2, 3]]], [[1, 3], [5, 6]], "unsorted input", "edge"),
            Case([[[-5, -1], [-2, 3]]], [[-5, 3]], "negative numbers", "edge"),
            Case([[[2, 2], [2, 2]]], [[2, 2]], "zero-length intervals", "edge"),
            Case([big], _merge_intervals(big), "200k random intervals", "performance"),
        ],
    )


def _parens_task() -> Task:
    rng = random.Random(11)
    rand = "".join(rng.choice("()") for _ in range(200_000))
    return Task(
        id="longest_valid_parentheses",
        title="Longest valid parentheses substring",
        entry_point="longest_valid_parentheses",
        prompt=("Write longest_valid_parentheses(s) returning the length of the longest "
                "contiguous substring of '(' and ')' that is a well-formed parentheses string."),
        traps=["counting matched pairs instead of a contiguous substring",
               "O(n^2)/O(n^3) brute force", "recursion depth on '(' * 100000 + ')' * 100000"],
        reference=_longest_valid_parentheses,
        cases=[
            Case(["(()"], 2, "textbook 1"),
            Case([")()())"], 4, "textbook 2"),
            Case([""], 0, "empty string", "edge"),
            Case([")("], 0, "inverted pair", "edge"),
            Case(["()(()"], 2, "unmatched opener splits the run", "edge"),
            Case(["()(())"], 6, "whole string valid", "edge"),
            Case(["())((())"], 4, "reset after unmatched closer", "edge"),
            Case(["(()(((()"], 2, "many openers", "edge"),
            Case(["(" * 100_000 + ")" * 100_000], 200_000, "deeply nested (recursion trap)", "performance", 3.0),
            Case(["()" * 100_000], 200_000, "long alternating run", "performance", 3.0),
            Case([rand], _longest_valid_parentheses(rand), "200k random characters", "performance", 3.0),
        ],
    )


def _topk_task() -> Task:
    rng = random.Random(3)
    words = [f"w{rng.randint(0, 100_000)}" for _ in range(300_000)]
    return Task(
        id="top_k_frequent",
        title="Top-K frequent words with deterministic ties",
        entry_point="top_k_frequent",
        prompt=("Write top_k_frequent(words, k) returning the k most frequent words, ordered by "
                "frequency (descending) and, for equal frequency, by plain string order "
                "(ascending, case-sensitive). If k exceeds the number of distinct words, "
                "return all of them."),
        traps=["Counter.most_common breaks ties by insertion order, not alphabetically",
               "case-sensitivity ('B' < 'a')", "list.count() in a loop is O(n * distinct)"],
        reference=_top_k_frequent,
        cases=[
            Case([["i", "love", "leetcode", "i", "love", "coding"], 2], ["i", "love"], "textbook example"),
            Case([["the", "day", "is", "sunny", "the", "the", "the", "sunny", "is", "is"], 4],
                 ["the", "is", "sunny", "day"], "frequency ordering"),
            Case([["b", "a", "c"], 2], ["a", "b"], "all ties -> alphabetical", "edge"),
            Case([["x", "y", "x"], 10], ["x", "y"], "k larger than distinct words", "edge"),
            Case([[], 3], [], "empty input", "edge"),
            Case([["B", "a", "a", "B"], 2], ["B", "a"], "case-sensitive tie-break", "edge"),
            Case([["a", "b"], 0], [], "k = 0", "edge"),
            Case([words, 50], _top_k_frequent(words, 50), "300k words, 100k distinct", "performance"),
        ],
    )


def _window_task() -> Task:
    rng = random.Random(5)
    big = "".join(rng.choice("abcdefghij") for _ in range(200_000))
    need = "jjjiiihhhgggfffeee"
    huge_s = "a" * 60_000 + "c" * 80_000 + "b"
    huge_t = "a" * 60_000 + "b"
    return Task(
        id="min_window",
        title="Minimum window substring (with multiplicity)",
        entry_point="min_window",
        prompt=("Write min_window(s, t) returning the shortest substring of s that contains every "
                "character of t, including duplicates (t='aa' needs two 'a'). Return the leftmost "
                "such window on ties and '' if none exists or t is empty."),
        traps=["treating t as a set (ignores duplicate characters)", "wrong tie-break (not leftmost)",
               "brute force over all windows is far too slow"],
        reference=_min_window,
        cases=[
            Case(["ADOBECODEBANC", "ABC"], "BANC", "textbook example"),
            Case(["a", "a"], "a", "single character"),
            Case(["a", "aa"], "", "t longer than s", "edge"),
            Case(["aa", "aa"], "aa", "duplicates required", "edge"),
            Case(["bbaa", "aba"], "baa", "multiplicity matters", "edge"),
            Case(["abdcab", "ab"], "ab", "leftmost on ties", "edge"),
            Case(["abc", ""], "", "empty t", "edge"),
            Case(["xyz", "a"], "", "character absent", "edge"),
            Case(["ab" * 100_000 + "c", "abc"], "abc", "long string, tiny answer", "performance"),
            Case([big, need], _min_window(big, need), "200k random letters", "performance"),
            Case([huge_s, huge_t], _min_window(huge_s, huge_t), "answer is the whole 140k string", "performance"),
        ],
    )


@lru_cache(maxsize=1)
def all_tasks() -> tuple[Task, ...]:
    return (_merge_task(), _parens_task(), _topk_task(), _window_task())


def get_task(task_id: str) -> Task:
    for task in all_tasks():
        if task.id == task_id:
            return task
    raise KeyError(f"unknown task '{task_id}'. Available: {[t.id for t in all_tasks()]}")
