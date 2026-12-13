"""Offline reproduction of the order study. Use --full for inference and geometry."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def run(*args, capture=False):
    print("Running", *args, flush=True)
    task = subprocess.run([sys.executable, "-B", *args], cwd=HERE, check=True,
                          stdout=subprocess.PIPE if capture else None)
    if capture:
        return task.stdout.decode("utf-8-sig")


def compare(got, expected, label, atol=5e-11):
    if isinstance(expected, dict):
        assert got.keys() == expected.keys(), label
        for k in expected:
            compare(got[k], expected[k], label + "." + k, atol)
    elif isinstance(expected, list):
        assert isinstance(got, list) and len(got) == len(expected), label
        for i, (actual, saved) in enumerate(zip(got, expected)):
            compare(actual, saved, f"{label}[{i}]", atol)
    elif isinstance(expected, (str, int)) or expected is None:
        assert got == expected, label
    else:
        np.testing.assert_allclose(got, expected, atol=atol, rtol=1e-6, err_msg=label)


def check_json(name, atol=5e-11):
    got = json.loads(run(name + ".py", capture=True))
    saved = json.loads((HERE / (name + ".json")).read_text(encoding="utf-8-sig"))
    compare(got, saved, name, atol)
    print("Reproduced", name + ".json", flush=True)


def check_panels():
    rows = list(csv.reader(io.StringIO(run("same_cohort.py", capture=True))))
    with (HERE / "same_cohort.csv").open(encoding="utf-8-sig", newline="") as f:
        saved = list(csv.reader(f))
    assert rows[0] == saved[0] and len(rows) == len(saved) == 13
    for got, ref in zip(rows[1:], saved[1:]):
        assert got[:2] == ref[:2] and got[6:10] == ref[6:10]
        np.testing.assert_allclose(np.asarray(got, float), np.asarray(ref, float),
                                   atol=2e-5, rtol=1e-5)
    print("Reproduced same_cohort.csv", flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    for folder in ("audit", "weights"):
        for line in (HERE / folder / "SHA256SUMS.txt").read_text().splitlines():
            digest, name = line.split("  ", 1)
            assert hashlib.sha256((HERE / folder / name).read_bytes()).hexdigest() == digest, name
    run("audit/verify_tables.py")
    run("-m", "unittest", "discover", "-s", "standalone")
    run("-m", "unittest", "test_review")
    run("standalone/replay_holdout.py")
    check_json("oracle_design", 1e-12)
    check_json("matched")
    run("bridge/bridge_verify.py", "bridge")
    run("bridge/bridge_verify.py", "bridge/fresh")
    run("internal/check_tables.py")
    run("internal/theory_checks.py")
    run("internal/identification_checks.py")
    if args.full:
        run("checkpoints.py")
        check_json("geometry", 2e-5)
        check_panels()
    print("PASS", "full release" if args.full else "NumPy replay", flush=True)


if __name__ == "__main__":
    main()
