"""Console and Markdown reports."""
from __future__ import annotations

from .runner import Evaluation


def short(value, limit: int = 90) -> str:
    text = repr(value)
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _notes(ev: Evaluation) -> str:
    notes = [f.code for f in ev.static.findings if f.severity in ("warn", "error")]
    return ", ".join(notes) or "-"


def failure_lines(ev: Evaluation, limit: int = 3) -> list[str]:
    lines = []
    for r in ev.failures[:limit]:
        head = f"[{r.case.kind}] {r.case.label}: {r.status.upper()}"
        if r.status == "wrong":
            lines.append(f"{head} -> expected {short(r.case.expected)}, got {short(r.got)}")
        else:
            lines.append(f"{head} -> {r.detail}")
    if len(ev.failures) > limit:
        lines.append(f"... and {len(ev.failures) - limit} more failing case(s)")
    return lines


def to_text(evals: list[Evaluation]) -> str:
    rows = [("TASK", "CANDIDATE", "VERDICT", "SCORE", "STATIC NOTES")]
    rows += [(e.task.id, e.candidate, e.verdict, f"{e.score:.0f}", _notes(e)) for e in evals]
    widths = [max(len(r[i]) for r in rows) for i in range(5)]
    return "\n".join("  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip() for r in rows)


def to_markdown(evals: list[Evaluation]) -> str:
    out = ["# codeval-lab report", "", "| Task | Candidate | Verdict | Score | Static notes |",
           "|---|---|---|---|---|"]
    for e in evals:
        out.append(f"| {e.task.id} | {e.candidate} | **{e.verdict}** | {e.score:.0f} | {_notes(e)} |")
    bad = [e for e in evals if e.verdict != "PASS"]
    if bad:
        out += ["", "## Why candidates failed", ""]
        for e in bad:
            out.append(f"### {e.task.id} / {e.candidate} ({e.verdict})")
            for f in e.static.findings:
                if f.severity in ("warn", "error"):
                    out.append(f"- static ({f.severity}): {f.message}")
            out += [f"- {line}" for line in failure_lines(e)]
            out.append("")
    return "\n".join(out) + "\n"
