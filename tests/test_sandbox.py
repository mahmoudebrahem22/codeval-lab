from codeval.sandbox import run_case


def write(tmp_path, body):
    path = tmp_path / "cand.py"
    path.write_text(body, encoding="utf-8")
    return path


def test_ok(tmp_path):
    out = run_case(write(tmp_path, "def f(a, b):\n    return a + b"), "f", [1, 2])
    assert out.status == "ok" and out.result == 3


def test_timeout(tmp_path):
    out = run_case(write(tmp_path, "def f():\n    while True:\n        pass"), "f", [], timeout=0.5)
    assert out.status == "timeout"


def test_exception_is_reported(tmp_path):
    out = run_case(write(tmp_path, "def f():\n    raise ValueError('boom')"), "f", [])
    assert out.status == "error" and "ValueError" in out.detail


def test_stdout_noise_does_not_corrupt_result(tmp_path):
    out = run_case(write(tmp_path, "def f():\n    print('noise' * 100)\n    return 7"), "f", [])
    assert out.status == "ok" and out.result == 7


def test_non_serialisable_result_is_an_error(tmp_path):
    out = run_case(write(tmp_path, "def f():\n    return {1, 2}"), "f", [])
    assert out.status == "error"
