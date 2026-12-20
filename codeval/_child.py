"""Child process: loads a candidate file and runs ONE call.

Runs in a separate interpreter (`python -I`) so a crash, an infinite loop or
a huge allocation in the candidate cannot take the evaluator down.
The result is written to a file, so stray `print()` calls in the candidate
cannot corrupt it.
"""
import importlib.util
import json
import sys
import time


def main() -> None:
    payload = json.load(open(sys.argv[1], encoding="utf-8"))
    out = {"ok": False, "error": "unknown"}
    try:
        spec = importlib.util.spec_from_file_location("candidate", payload["path"])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        fn = getattr(module, payload["entry_point"])
        start = time.perf_counter()
        result = fn(*payload["args"])
        seconds = time.perf_counter() - start
        json.dumps(result)  # make sure it is serialisable
        out = {"ok": True, "result": result, "seconds": seconds}
    except BaseException as exc:  # noqa: BLE001 - we want everything
        out = {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
    with open(payload["out_path"], "w", encoding="utf-8") as fh:
        json.dump(out, fh)


if __name__ == "__main__":
    main()
