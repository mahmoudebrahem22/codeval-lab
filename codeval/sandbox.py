"""Run untrusted candidate code in a subprocess with a timeout.

NOTE: this is process isolation + resource limits, NOT a security sandbox.
Do not run hostile code with it; use containers/VMs for that.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_CHILD = Path(__file__).with_name("_child.py")


@dataclass
class RunOutcome:
    status: str  # ok | timeout | error | crash
    result: Any = None
    seconds: float | None = None
    detail: str = ""


def _limits(memory_mb: int, cpu_seconds: int):
    def apply() -> None:  # pragma: no cover - runs in the child (Linux only)
        import resource

        mem = memory_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))

    return apply


def run_case(
    candidate_path: str | Path,
    entry_point: str,
    args: list,
    timeout: float = 2.0,
    memory_mb: int = 1024,
) -> RunOutcome:
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
    with tempfile.TemporaryDirectory() as tmp:
        out_path = os.path.join(tmp, "out.json")
        payload_path = os.path.join(tmp, "payload.json")
        with open(payload_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "path": str(Path(candidate_path).resolve()),
                    "entry_point": entry_point,
                    "args": args,
                    "out_path": out_path,
                },
                fh,
            )
        kwargs = {}
        if sys.platform.startswith("linux"):
            kwargs["preexec_fn"] = _limits(memory_mb, int(timeout) + 2)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(_CHILD), payload_path],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmp,
                env=env,
                **kwargs,
            )
        except subprocess.TimeoutExpired:
            return RunOutcome("timeout", detail=f"exceeded {timeout:.1f}s")
        if not os.path.exists(out_path):
            tail = (proc.stderr or "").strip().splitlines()[-1:] or ["no output"]
            return RunOutcome("crash", detail=f"exit code {proc.returncode}: {tail[0][:200]}")
        with open(out_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if data["ok"]:
            return RunOutcome("ok", data["result"], data["seconds"])
        return RunOutcome("error", detail=data["error"])
