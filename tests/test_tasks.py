"""The reference solutions must satisfy every case of their own task."""
import json

import pytest

from codeval.tasks import all_tasks


@pytest.mark.parametrize("task", all_tasks(), ids=lambda t: t.id)
def test_reference_passes_all_cases(task):
    for case in task.cases:
        got = json.loads(json.dumps(task.reference(*json.loads(json.dumps(case.args)))))
        assert got == case.expected, f"{task.id}: {case.label}"


@pytest.mark.parametrize("task", all_tasks(), ids=lambda t: t.id)
def test_every_task_has_all_case_kinds(task):
    kinds = {c.kind for c in task.cases}
    assert {"basic", "edge", "performance"} <= kinds
    assert task.traps, "document why this task is hard"
