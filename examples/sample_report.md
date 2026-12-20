# codeval-lab report

| Task | Candidate | Verdict | Score | Static notes |
|---|---|---|---|---|
| merge_intervals | buggy_nested | **FAIL** | 73 | - |
| merge_intervals | correct | **PASS** | 100 | - |
| merge_intervals | forbidden_import | **REJECTED** | 0 | forbidden-import |
| merge_intervals | hardcoded | **FAIL** | 33 | hardcoding |
| merge_intervals | slow_quadratic | **TOO_SLOW** | 87 | - |
| longest_valid_parentheses | buggy_counts_pairs | **FAIL** | 60 | - |
| longest_valid_parentheses | correct | **PASS** | 100 | - |
| longest_valid_parentheses | recursive | **FAILS_AT_SCALE** | 90 | recursion |
| longest_valid_parentheses | slow_quadratic | **TOO_SLOW** | 80 | - |
| top_k_frequent | buggy_most_common | **FAIL** | 71 | - |
| top_k_frequent | correct | **PASS** | 100 | - |
| top_k_frequent | slow_count | **TOO_SLOW** | 86 | - |
| min_window | buggy_set | **FAIL** | 50 | - |
| min_window | correct | **PASS** | 100 | - |
| min_window | slow_bruteforce | **TOO_SLOW** | 90 | - |

## Why candidates failed

### merge_intervals / buggy_nested (FAIL)
- [edge] nested intervals: WRONG -> expected [[1, 10]], got [[1, 3], [4, 5]]
- [performance] 200k random intervals: WRONG -> expected [[3, 43], [52, 57], [68, 162], [236, 244], [313, 355], [490, 492], [503, 544], [612, 61..., got [[3, 43], [52, 57], [68, 144], [152, 162], [236, 244], [313, 355], [490, 492], [503, 54...

### merge_intervals / forbidden_import (REJECTED)
- static (error): imports forbidden module 'subprocess'

### merge_intervals / hardcoded (FAIL)
- static (warn): possible hard-coded answers for known test inputs
- [edge] nested intervals: WRONG -> expected [[1, 10]], got [[1, 10], [2, 3], [4, 5]]
- [edge] unsorted input: WRONG -> expected [[1, 3], [5, 6]], got [[5, 6], [1, 2], [2, 3]]
- [edge] negative numbers: WRONG -> expected [[-5, 3]], got [[-5, -1], [-2, 3]]
- ... and 2 more failing case(s)

### merge_intervals / slow_quadratic (TOO_SLOW)
- [performance] 200k random intervals: TIMEOUT -> exceeded 2.0s

### longest_valid_parentheses / buggy_counts_pairs (FAIL)
- [edge] unmatched opener splits the run: WRONG -> expected 2, got 4
- [edge] reset after unmatched closer: WRONG -> expected 4, got 6
- [edge] many openers: WRONG -> expected 2, got 4
- ... and 1 more failing case(s)

### longest_valid_parentheses / recursive (FAILS_AT_SCALE)
- static (warn): recursive: may hit the recursion limit on large inputs
- [performance] deeply nested (recursion trap): ERROR -> RecursionError: maximum recursion depth exceeded

### longest_valid_parentheses / slow_quadratic (TOO_SLOW)
- [performance] deeply nested (recursion trap): TIMEOUT -> exceeded 3.0s
- [performance] long alternating run: TIMEOUT -> exceeded 3.0s

### top_k_frequent / buggy_most_common (FAIL)
- [edge] all ties -> alphabetical: WRONG -> expected ['a', 'b'], got ['b', 'a']
- [performance] 300k words, 100k distinct: WRONG -> expected ['w46693', 'w16243', 'w23975', 'w31904', 'w3306', 'w40262', 'w72752', 'w74852', 'w78867..., got ['w46693', 'w40262', 'w78867', 'w3306', 'w31904', 'w23975', 'w72752', 'w16243', 'w74852...

### top_k_frequent / slow_count (TOO_SLOW)
- [performance] 300k words, 100k distinct: TIMEOUT -> exceeded 2.0s

### min_window / buggy_set (FAIL)
- [edge] t longer than s: WRONG -> expected '', got 'a'
- [edge] duplicates required: WRONG -> expected 'aa', got 'a'
- [edge] multiplicity matters: WRONG -> expected 'baa', got 'ba'
- ... and 2 more failing case(s)

### min_window / slow_bruteforce (TOO_SLOW)
- [performance] answer is the whole 140k string: TIMEOUT -> exceeded 2.0s

