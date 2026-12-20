"""End-to-end: the harness must give each bundled candidate the verdict it deserves."""
from pathlib import Path

import pytest

from codeval.runner import evaluate
from codeval.tasks import get_task

ROOT = Path(__file__).resolve().parent.parent / "candidates"

EXPECTED = {
    ("merge_intervals", "correct"): "PASS",
    ("merge_intervals", "buggy_nested"): "FAIL",
    ("merge_intervals", "slow_quadratic"): "TOO_SLOW",
    ("merge_intervals", "hardcoded"): "FAIL",
    ("merge_intervals", "forbidden_import"): "REJECTED",
    ("longest_valid_parentheses", "correct"): "PASS",
    ("longest_valid_parentheses", "buggy_counts_pairs"): "FAIL",
    ("longest_valid_parentheses", "slow_quadratic"): "TOO_SLOW",
    ("longest_valid_parentheses", "recursive"): "FAILS_AT_SCALE",
    ("top_k_frequent", "correct"): "PASS",
    ("top_k_frequent", "buggy_most_common"): "FAIL",
    ("top_k_frequent", "slow_count"): "TOO_SLOW",
    ("min_window", "correct"): "PASS",
    ("min_window", "buggy_set"): "FAIL",
    ("min_window", "slow_bruteforce"): "TOO_SLOW",
}


@pytest.mark.parametrize("task_id,name", sorted(EXPECTED))
def test_verdict(task_id, name):
    ev = evaluate(get_task(task_id), ROOT / task_id / f"{name}.py")
    assert ev.verdict == EXPECTED[(task_id, name)]


def test_hardcoded_candidate_is_flagged_statically():
    ev = evaluate(get_task("merge_intervals"), ROOT / "merge_intervals" / "hardcoded.py")
    assert any(f.code == "hardcoding" for f in ev.static.findings)


def test_every_bundled_candidate_is_covered_by_a_test():
    on_disk = {(p.parent.name, p.stem) for p in ROOT.glob("*/*.py")}
    assert on_disk == set(EXPECTED)
