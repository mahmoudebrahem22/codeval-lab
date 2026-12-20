from codeval.static_checks import analyze


def codes(src, entry="f"):
    return {f.code for f in analyze(src, entry).findings}


def test_syntax_error_is_reported():
    assert "syntax" in codes("def f(:\n  pass")


def test_missing_entry_point():
    assert "missing-entry" in codes("def g():\n    pass")


def test_forbidden_import_and_call():
    assert "forbidden-import" in codes("import os\ndef f():\n    pass")
    assert "forbidden-import" in codes("from subprocess import run\ndef f():\n    pass")
    assert "forbidden-call" in codes("def f():\n    return eval('1')")


def test_recursion_detected_even_in_inner_function():
    src = "def f(n):\n    def g(i):\n        return g(i + 1)\n    return g(0)"
    assert "recursion" in codes(src)


def test_nested_loops_flagged():
    src = ("def f(n):\n    for a in range(n):\n        for b in range(n):\n"
           "            for c in range(n):\n                pass")
    assert "nested-loops" in codes(src)


def test_hardcoding_flagged():
    src = ("def f(x):\n    if x == [1, 2]:\n        return [3]\n"
           "    if x == [4]:\n        return [5]\n    return x")
    assert "hardcoding" in codes(src)


def test_clean_code_has_no_warnings():
    src = 'def f(x):\n    """ok"""\n    return sorted(x)'
    assert not [f for f in analyze(src, "f").findings if f.severity != "info"]
