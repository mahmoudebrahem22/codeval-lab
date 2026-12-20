"""Data model for an evaluation task."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class Case:
    """One test case. `args` and `expected` must be JSON-serialisable."""

    args: list
    expected: Any
    label: str
    kind: str = "basic"  # basic | edge | performance
    timeout: float = 2.0


@dataclass
class Task:
    id: str
    title: str
    entry_point: str
    prompt: str
    traps: list[str]  # why a model may get this wrong
    reference: Callable
    cases: list[Case] = field(default_factory=list)
