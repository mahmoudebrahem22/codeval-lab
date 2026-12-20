# codeval-lab

[![CI](https://github.com/mahmoudebrahem22/codeval-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/mahmoudebrahem22/codeval-lab/actions)

A small, dependency-free Python harness for **evaluating code written by an LLM**.
Give it a candidate solution and it tells you whether the code is correct, how it fails,
and whether it only *looks* right.

It is built around the questions a human reviewer asks when training or grading a coding model:

- Does it pass the happy path **and** the edge cases?
- Is it fast enough on realistic input sizes, or only on toy inputs?
- Did the model hard-code the visible examples instead of solving the problem?
- Does it import things it shouldn't, recurse until it crashes, or nest loops three deep?

## How it works

```
candidate.py ──► static review (AST) ──► sandboxed run, one subprocess per case ──► verdict + report
                 forbidden imports/calls     timeout + memory limit (Linux)           PASS / FAIL /
                 recursion, loop depth       JSON in/out, stdout noise ignored        TOO_SLOW /
                 complexity, hard-coding                                              FAILS_AT_SCALE /
                                                                                      REJECTED
```

| Verdict | Meaning |
|---|---|
| `PASS` | every basic, edge and performance case passed |
| `FAIL` | wrong answer or crash on basic/edge cases |
| `TOO_SLOW` | correct on small inputs, but times out at scale |
| `FAILS_AT_SCALE` | correct on small inputs, but errors on large ones (e.g. `RecursionError`) |
| `REJECTED` | failed the static gate, so the code was never executed |

Score = weighted share of passing cases (basic 1, edge 2, performance 2).

## Tasks

Each task ships with a prompt, a trusted reference solution, the **traps** that usually fool
models, and cases in three groups: *basic*, *edge* and *performance*.

| Task | Why it is hard for a model |
|---|---|
| `merge_intervals` | touching intervals, nested intervals, unsorted input, O(n²) on 200k items |
| `longest_valid_parentheses` | "count the pairs" is the wrong problem; recursion depth 100k; O(n²) brute force |
| `top_k_frequent` | `Counter.most_common` breaks ties by insertion order; case-sensitive ordering |
| `min_window` | duplicates in `t`, leftmost tie-break, brute force on a 140k-character answer |

`candidates/` holds example "model outputs" for every task: a correct one, subtly wrong ones,
correct-but-slow ones, a hard-coded one and one that tries to import `subprocess`.

## Quick start

```bash
git clone https://github.com/mahmoudebrahem22/codeval-lab.git
cd codeval-lab
python -m codeval list                                   # available tasks
python -m codeval demo --report examples/sample_report.md  # run all bundled candidates
python -m codeval eval top_k_frequent my_solution.py     # grade your own file
pip install -r requirements-dev.txt && pytest -q         # 37 tests
```

Python 3.9+. No third-party runtime dependencies.

### Example output

```
TASK                       CANDIDATE           VERDICT         SCORE  STATIC NOTES
merge_intervals            buggy_nested        FAIL            73     -
merge_intervals            correct             PASS            100    -
merge_intervals            forbidden_import    REJECTED        0      forbidden-import
merge_intervals            hardcoded           FAIL            33     hardcoding
merge_intervals            slow_quadratic      TOO_SLOW        87     -
longest_valid_parentheses  buggy_counts_pairs  FAIL            60     -
longest_valid_parentheses  recursive           FAILS_AT_SCALE  90     recursion
top_k_frequent             buggy_most_common   FAIL            71     -
min_window                 buggy_set           FAIL            50     -
min_window                 slow_bruteforce     TOO_SLOW        90     -
```

Failure details explain *why*, e.g. `[edge] nested intervals: WRONG -> expected [[1, 10]], got [[1, 3], [4, 5]]`.
See [`examples/sample_report.md`](examples/sample_report.md).

## Adding a task

1. Write the trusted reference solution and 6 to 10 cases in `codeval/tasks.py`.
   Keep inputs/outputs JSON-serialisable (lists, numbers, strings).
2. Document the **traps**: the specific mistake you expect a model to make.
3. Add performance cases whose expected output is computed by the reference solution.
4. Add candidates under `candidates/<task_id>/` and list the expected verdict in `tests/test_candidates.py`.
   `pytest` also checks that the reference passes every one of its own cases.

What makes a good task: a prompt that sounds simple, a plausible-looking solution that is
subtly wrong, and a size limit that separates good algorithms from bad ones.

## Limitations

- The sandbox is **process isolation with timeouts and a memory limit (Linux only)**, not a
  security boundary. Do not run hostile code with it; use containers or VMs for that.
- The static hard-coding check is a heuristic, so it flags suspicious patterns rather than proving anything.
- Python only, and one entry-point function per task.

## Ideas for next steps

- Property-based testing (Hypothesis) to generate edge cases automatically.
- Run candidates in Docker/gVisor for real isolation.
- Compare several models' outputs side by side and export JSON for dashboards.
- Support C++ candidates by compiling and running them in the same harness.

## License

MIT
