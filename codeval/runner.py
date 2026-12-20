"""Evaluate one candidate file against one task."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .sandbox import run_case
from .static_checks import StaticReport, analyze
from .task import Case, Task

WEIGHTS = {"basic": 1, "edge": 2, "performance": 2}


@dataclass
class CaseResult:
    case: Case
    status: str  # pass | wrong | timeout | error | crash
    got: Any = None
    seconds: float | None = None
    detail: str = ""


@dataclass
class Evaluation:
    task: Task
    candidate: str
    static: StaticReport
    results: list[CaseResult] = field(default_factory=list)

    @property
    def failures(self) -> list[CaseResult]:
        return [r for r in self.results if r.status != "pass"]

    @property
    def verdict(self) -> str:
        if not self.static.ok:
            return "REJECTED"
        if not self.failures:
            return "PASS"
        if all(r.case.kind == "performance" for r in self.failures):
            # correct on small inputs; distinguish "slow" from "breaks at scale"
            if all(r.status == "timeout" for r in self.failures):
                return "TOO_SLOW"
            return "FAILS_AT_SCALE"
        return "FAIL"

    @property
    def score(self) -> float:
        if not self.static.ok or not self.results:
            return 0.0
        total = sum(WEIGHTS[r.case.kind] for r in self.results)
        earned = sum(WEIGHTS[r.case.kind] for r in self.results if r.status == "pass")
        return round(100 * earned / total, 1)


def evaluate(task: Task, candidate_path: str | Path, timeout_scale: float = 1.0) -> Evaluation:
    path = Path(candidate_path)
    static = analyze(path.read_text(encoding="utf-8"), task.entry_point)
    ev = Evaluation(task=task, candidate=path.stem, static=static)
    if not static.ok:
        return ev  # never execute code that failed the static gate
    for case in task.cases:
        out = run_case(path, task.entry_point, case.args, timeout=case.timeout * timeout_scale)
        if out.status == "ok":
            status = "pass" if out.result == case.expected else "wrong"
            ev.results.append(CaseResult(case, status, out.result, out.seconds))
        else:
            ev.results.append(CaseResult(case, out.status, detail=out.detail))
    return ev
