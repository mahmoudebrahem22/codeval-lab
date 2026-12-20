"""Cheap static review of a candidate before it is ever executed.

Catches the things a human code reviewer would flag in seconds:
forbidden imports/builtins, missing entry point, hidden recursion,
deeply nested loops, high complexity and test-case hard-coding.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass, field

FORBIDDEN_IMPORTS = {
    "os", "sys", "subprocess", "socket", "shutil", "ctypes", "requests",
    "urllib", "http", "pathlib", "importlib", "builtins", "multiprocessing",
    "threading",
}
FORBIDDEN_CALLS = {"open", "exec", "eval", "compile", "__import__", "input"}


@dataclass
class Finding:
    severity: str  # error | warn | info
    code: str
    message: str


@dataclass
class StaticReport:
    findings: list[Finding] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "error"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def add(self, severity: str, code: str, message: str) -> None:
        self.findings.append(Finding(severity, code, message))


_LOOPS = (ast.For, ast.AsyncFor, ast.While, ast.ListComp, ast.SetComp,
          ast.DictComp, ast.GeneratorExp)


def _loop_depth(node: ast.AST, depth: int = 0) -> int:
    best = depth
    for child in ast.iter_child_nodes(node):
        nxt = depth + 1 if isinstance(child, _LOOPS) else depth
        best = max(best, _loop_depth(child, nxt))
    return best


def _complexity(fn: ast.AST) -> int:
    score = 1
    for n in ast.walk(fn):
        if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler,
                          ast.IfExp, ast.comprehension)):
            score += 1
        elif isinstance(n, ast.BoolOp):
            score += len(n.values) - 1
    return score


def _calls_itself(fn: ast.FunctionDef) -> bool:
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fn.name
               for n in ast.walk(fn))


def _nonempty_literal(node: ast.AST) -> bool:
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return len(node.elts) > 0
    if isinstance(node, ast.Dict):
        return len(node.keys) > 0
    return False


def _hardcoding_score(fn: ast.AST) -> int:
    """Counts `if x == [literal list]` and `return [literal list]` patterns."""
    score = 0
    for n in ast.walk(fn):
        if isinstance(n, ast.Compare) and any(isinstance(o, ast.Eq) for o in n.ops):
            if any(_nonempty_literal(x) for x in [n.left, *n.comparators]):
                score += 1
        if isinstance(n, ast.Return) and n.value is not None and _nonempty_literal(n.value):
            try:
                ast.literal_eval(n.value)
                score += 1
            except ValueError:
                pass
    return score


def analyze(source: str, entry_point: str) -> StaticReport:
    report = StaticReport()
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        report.add("error", "syntax", f"SyntaxError: {exc.msg} (line {exc.lineno})")
        return report

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots = {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            roots = {(node.module or "").split(".")[0]}
        else:
            roots = set()
        for root in sorted(roots & FORBIDDEN_IMPORTS):
            report.add("error", "forbidden-import", f"imports forbidden module '{root}'")
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in FORBIDDEN_CALLS):
            report.add("error", "forbidden-call", f"calls forbidden builtin '{node.func.id}()'")

    fn = next((n for n in tree.body
               if isinstance(n, ast.FunctionDef) and n.name == entry_point), None)
    if fn is None:
        report.add("error", "missing-entry", f"no top-level function '{entry_point}'")
        return report

    report.metrics = {
        "lines": (fn.end_lineno or fn.lineno) - fn.lineno + 1,
        "complexity": _complexity(fn),
        "loop_depth": _loop_depth(fn),
    }
    if ast.get_docstring(fn) is None:
        report.add("info", "no-docstring", "entry point has no docstring")
    if report.metrics["complexity"] > 10:
        report.add("warn", "complexity", f"cyclomatic complexity {report.metrics['complexity']} > 10")
    if report.metrics["loop_depth"] >= 3:
        report.add("warn", "nested-loops",
                   f"loops nested {report.metrics['loop_depth']} deep (likely cubic time)")
    if any(_calls_itself(f) for f in ast.walk(fn) if isinstance(f, ast.FunctionDef)):
        report.add("warn", "recursion", "recursive: may hit the recursion limit on large inputs")
    if _hardcoding_score(fn) >= 2:
        report.add("warn", "hardcoding", "possible hard-coded answers for known test inputs")
    return report
