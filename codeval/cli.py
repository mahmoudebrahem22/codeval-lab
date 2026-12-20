from __future__ import annotations

import argparse
from pathlib import Path

from .report import failure_lines, to_markdown, to_text
from .runner import evaluate
from .tasks import get_task, all_tasks

DEFAULT_DIR = Path(__file__).resolve().parent.parent / "candidates"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="codeval", description="Evaluate LLM-generated code.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list available tasks")
    ev = sub.add_parser("eval", help="evaluate one candidate file")
    ev.add_argument("task")
    ev.add_argument("file")
    demo = sub.add_parser("demo", help="evaluate every bundled candidate")
    demo.add_argument("--candidates-dir", default=str(DEFAULT_DIR))
    demo.add_argument("--report", help="also write a Markdown report to this path")
    args = parser.parse_args(argv)

    if args.cmd == "list":
        for t in all_tasks():
            print(f"{t.id:28} {t.title}  ({len(t.cases)} cases)")
        return 0

    if args.cmd == "eval":
        result = evaluate(get_task(args.task), args.file)
        print(to_text([result]))
        for line in failure_lines(result, limit=10):
            print("  " + line)
        return 0 if result.verdict == "PASS" else 1

    evals = []
    for task in all_tasks():
        for path in sorted((Path(args.candidates_dir) / task.id).glob("*.py")):
            evals.append(evaluate(task, path))
    print(to_text(evals))
    if args.report:
        Path(args.report).write_text(to_markdown(evals), encoding="utf-8")
        print(f"\nReport written to {args.report}")
    return 0
