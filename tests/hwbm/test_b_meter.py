"""Author B: versioned meter adapter and the seven launcher-level tests (contract section 16)."""

from __future__ import annotations

import argparse
import collections
import json
import math
import os
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "hwbm"))

import hwbm_config  # noqa: E402,F401
import hwbm_meter as hm  # noqa: E402

import controls  # noqa: E402
import k4b_meter_bind as inherited  # noqa: E402
import meter  # noqa: E402
import winjob  # noqa: E402

GIB = 1024**3
TASK = "AB" * 32
SESSION = "sess-b-0272"


# ---------------- pure adapter functions ----------------
def test_rewrite_argv_finite_replaces_both_forms():
    argv = ["--label", "x", "--max-cpu", "600", "--", "python", "j.py"]
    assert hm.rewrite_argv(argv, 5000.0) == [
        "--label", "x", "--max-cpu", "5000.0", "--max-wall", "inf", "--", "python", "j.py"]
    out = hm.rewrite_argv(["--label", "x", "--max-cpu=inf", "--max-wall=9", "--", "p"], 10.0)
    assert out.count("--max-cpu") == 1 and out.count("--max-wall") == 1
    assert not any(t.startswith(("--max-cpu=", "--max-wall=")) for t in out)
    assert out[out.index("--max-cpu") + 1] == "10.0"
    two = hm.rewrite_argv(["--max-cpu", "1", "--max-cpu", "2", "--", "p"], 7.0)
    assert two.count("--max-cpu") == 1


def test_rewrite_argv_appends_without_separator_and_does_not_mutate():
    argv = ["--label", "x"]
    out = hm.rewrite_argv(argv, 3.0)
    assert argv == ["--label", "x"]
    assert out[-4:] == ["--max-cpu", "3.0", "--max-wall", "inf"]


@pytest.mark.parametrize("bad", [math.inf, math.nan, 0.0, -5.0, -math.inf])
def test_rewrite_argv_refuses_nonfinite_or_nonpositive(bad):
    with pytest.raises(ValueError):
        hm.rewrite_argv(["--", "p"], bad)


def test_effective_args_namespace():
    args = hm.effective_args(["--label", "x", "--max-cpu", "600", "--", "python", "j.py"], 5000.0)
    assert isinstance(args, argparse.Namespace)
    assert args.max_cpu == 5000.0 and args.max_wall == math.inf and args.cmd == ["python", "j.py"]


def test_watchdog_for_table():
    f = hm.watchdog_for
    assert f("J-B1") == 5000.0 and f("O") == 12000.0 and f("J-B2") == 7500.0
    assert f("KC") == 12000.0 and f("ID+REG1") == 2500.0 and f("E1") == 15000.0
    assert f("REL") == 2500.0 and f("export") == 1000.0
    assert f("E2", 8192) == 7500.0 and f("E2", 16384) == 15000.0 and f("E2", 32768) == 30000.0
    with pytest.raises(ValueError):
        f("NOPE")
    with pytest.raises(ValueError):
        f("E2")
    with pytest.raises(ValueError):
        f("E2", 12345)


def test_classify_stop_mapping():
    assert hm.classify_stop("per-run CPU limit 5000.0", "RUN") == "VOID/WATCHDOG"
    assert hm.classify_stop("output cap 17179869184 bytes", "RUN") == "INCONCLUSIVE/RESOURCE"
    assert hm.classify_stop("memory limit", "RUN") == "INCONCLUSIVE/RESOURCE"
    assert hm.classify_stop("x", controls.STOP) == controls.STOP


def test_adapter_constants():
    assert hm.ADAPTER_VERSION == "hwbm-meter-1"
    assert hm.OUTPUT_CAP == 16 * GIB == hwbm_config.OUTPUT_CAP


# ---------------- launcher fixture ----------------
@pytest.fixture
def launcher(tmp_path, monkeypatch):
    """Fake release in a scratch store; every global the binding touches is restored."""
    store = tmp_path / "hwbm-store"
    store.mkdir()
    saved = {n: getattr(meter, n) for n in (
        "OUT", "LEDGER", "EMERGENCY", "LOCK", "ACTIVE", "LOG_DIR", "CAP_S", "STOP_NEW_S",
        "OUTPUT_CAP", "WORKER_SESSION", "limit_reason", "main", "output_bytes")}
    saved_mem, saved_job, saved_task = winjob.MEMORY_CAP, controls.JOB_ID, controls.TASK_SHA256
    for mod in (hwbm_config, hm):
        monkeypatch.setattr(mod, "STORE", store, raising=False)
    monkeypatch.setattr(hm, "STORE_TEMP", str(store), raising=False)

    def fake_verify(path, kind, task, session, freeze_path=None):
        return {"job_id": "0272-test", "task_sha256": TASK, "worker_session": SESSION,
                "kind": kind or "A"}

    for name in ("k4b_release", "hwbm_release"):
        try:
            mod = __import__(name)
            monkeypatch.setattr(mod, "verify_release", fake_verify, raising=False)
        except ImportError:
            pass
    monkeypatch.setattr(hm, "verify_release", fake_verify, raising=False)
    release = tmp_path / "release.json"
    release.write_text("{}", encoding="utf-8")
    yield collections.namedtuple("L", "store release")(store, release)
    for n, v in saved.items():
        setattr(meter, n, v)
    winjob.MEMORY_CAP, controls.JOB_ID, controls.TASK_SHA256 = saved_mem, saved_job, saved_task


def run_main(monkeypatch, L, extra, record=None):
    seen = {}

    def fake_meter_main():
        seen["args"] = meter.parse()
        seen["cap_at_launch"] = meter.OUTPUT_CAP
        return 0

    monkeypatch.setattr(meter, "main", fake_meter_main)
    argv = ["hwbm_meter", "--release", str(L.release), "--kind", "A", "--task-sha256", TASK,
            "--session", SESSION, *extra]
    monkeypatch.setattr(sys, "argv", argv)
    try:
        code = hm.main()
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 1
    return code, seen


CHILD = ["--", sys.executable, "child.py"]


# 1. effective arguments
def test_launcher_effective_arguments(launcher, monkeypatch):
    code, seen = run_main(monkeypatch, launcher, ["--label", "t", "--max-cpu", "123.5", *CHILD])
    assert code == 0
    assert seen["args"].max_cpu == 123.5 and seen["args"].max_wall == math.inf
    assert math.isfinite(seen["args"].max_cpu)
    assert seen["cap_at_launch"] == 16 * GIB


# 2. inherited rewrite is not used
def test_inherited_rewrite_gives_inf_but_launcher_finite(launcher, monkeypatch):
    base = ["--label", "t", "--max-cpu", "123.5", *CHILD]
    assert inherited.rewrite_argv(base)[inherited.rewrite_argv(base).index("--max-cpu") + 1] == "inf"
    code, seen = run_main(monkeypatch, launcher, base)
    assert code == 0 and seen["args"].max_cpu == 123.5


# 3. effective output cap, read at evaluation time
def _continue(monkeypatch):
    """The inherited limit_reason classifies the real control mailboxes (an empty list is not a
    valid input there); these tests are about the output cap, so the control state is CONTINUE."""
    monkeypatch.setattr(controls, "classify_all", lambda *a, **k: (controls.CONTINUE, "test"))


def _limit(args_cpu=math.inf):
    args = argparse.Namespace(max_cpu=args_cpu, max_wall=math.inf, mode="run")
    return meter.limit_reason({"cumulative_cpu_s": 0.0}, 0.0, args, 0.0, 0, [])


def test_bind_sets_output_cap_16gib_and_memory_cap(launcher):
    info = hm.bind("0272-test", TASK, launcher.store, SESSION, 100.0)
    assert meter.OUTPUT_CAP == 16 * GIB
    assert info["adapter"] == "hwbm-meter-1" and info["max_cpu"] == 100.0
    assert info["output_cap"] == 16 * GIB and info["memory_cap"] == 12 * GIB
    assert winjob.MEMORY_CAP == 12 * GIB and meter.CAP_S == math.inf


def test_output_cap_boundary_at_evaluation_time(launcher, monkeypatch):
    _continue(monkeypatch)
    hm.bind("0272-test", TASK, launcher.store, SESSION, 100.0)
    monkeypatch.setattr(meter, "output_bytes", lambda: 5 * GIB)  # over 4 GiB, under 16 GiB
    assert _limit()[0] is None
    monkeypatch.setattr(meter, "output_bytes", lambda: 16 * GIB + 1)
    reason, _ = _limit()
    assert reason and "output cap" in reason and str(16 * GIB) in reason
    # inherited binding would set 4 GiB; the adapter value must win after both are applied
    inherited.bind("0272-test", TASK, launcher.store, SESSION)
    assert meter.OUTPUT_CAP == 4 * GIB
    hm.bind("0272-test", TASK, launcher.store, SESSION, 100.0)
    monkeypatch.setattr(meter, "output_bytes", lambda: 5 * GIB)
    assert _limit()[0] is None


def test_launcher_main_leaves_16gib_cap_in_force(launcher, monkeypatch):
    _continue(monkeypatch)
    code, seen = run_main(monkeypatch, launcher, ["--label", "t", "--max-cpu", "9", *CHILD])
    assert code == 0 and meter.OUTPUT_CAP == 16 * GIB
    monkeypatch.setattr(meter, "output_bytes", lambda: 5 * GIB)
    assert _limit()[0] is None


# 5. missing bound refused before any child starts
@pytest.mark.parametrize("extra", [[], ["--max-cpu", "inf"], ["--max-cpu", "0"], ["--max-cpu", "nan"],
                                   ["--max-cpu", "-3"]])
def test_launcher_refuses_missing_or_infinite_bound(launcher, monkeypatch, extra):
    started = []
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: started.append(a))
    code, seen = run_main(monkeypatch, launcher, ["--label", "t", *extra, *CHILD])
    assert code not in (0, None)
    assert not seen and not started


def test_launcher_missing_bound_is_exit_2(launcher, monkeypatch):
    code, _ = run_main(monkeypatch, launcher, ["--label", "t", *CHILD])
    assert code == 2


# 6. disk and memory
def _usage(c_free, x_free):
    U = collections.namedtuple("U", "total used free")

    def usage(drive):
        return U(10**13, 0, c_free if drive.upper().startswith("C") else x_free)

    return usage


def test_disk_reason_thresholds():
    disk = getattr(hm, "disk_reason", inherited.disk_reason)
    assert disk(usage=_usage(50 * 10**9, 500 * 10**9)) is None
    assert "disk safe-STOP" in disk(usage=_usage(1_000_000_000, 500 * 10**9))
    assert "disk safe-STOP" in disk(usage=_usage(50 * 10**9, 20 * 10**9))
    assert "unreadable" in disk(usage=lambda d: (_ for _ in ()).throw(OSError("x")))


def test_limiter_stops_on_disk_at_poll_multiples(launcher):
    lim = hm.make_limiter(None, disk=lambda: "disk safe-STOP: test",
                          legacy=lambda *a: (None, "RUN"))
    args = argparse.Namespace()
    assert lim({}, 0, args, 0, 8, [])[0] == "disk safe-STOP: test"
    assert lim({}, 0, args, 0, 3, [])[0] is None
    assert hm.classify_stop("disk safe-STOP: test", "RUN") == "INCONCLUSIVE/RESOURCE"


# 7. lock identity
def test_run_lock_with_other_session_returns_3(launcher, monkeypatch):
    (launcher.store / "RUN.lock").write_text("some-other-worker-session", encoding="utf-8")
    code, seen = run_main(monkeypatch, launcher, ["--label", "t", "--max-cpu", "9", *CHILD])
    assert code == 3 and not seen


def test_run_lock_with_same_session_proceeds(launcher, monkeypatch):
    (launcher.store / "RUN.lock").write_text(SESSION, encoding="utf-8")
    code, seen = run_main(monkeypatch, launcher, ["--label", "t", "--max-cpu", "9", *CHILD])
    assert code == 0 and seen


def test_stale_lock_is_archived_not_trusted(launcher, monkeypatch):
    """No METER_ACTIVE.lock present: stale op state is archived (inherited behaviour), not reused."""
    called = []
    import op_guard

    monkeypatch.setattr(op_guard, "archive_stale", lambda out: called.append(Path(out)))
    code, _ = run_main(monkeypatch, launcher, ["--label", "t", "--max-cpu", "9", *CHILD])
    assert code == 0 and called == [launcher.store]


# 4. process-tree watchdog through the actual launcher (real subprocess, real meter)
RUNAWAY = textwrap.dedent('''
    import subprocess, sys, time
    from pathlib import Path
    here = Path(__file__).parent
    code = "import os,time;open(r'%s','w').write(str(os.getpid()))\\nwhile True: pass" % (here / "grandchild.pid")
    subprocess.Popen([sys.executable, "-c", code])
    while True:
        pass
''')

WRAPPER = textwrap.dedent('''
    import sys
    sys.path.insert(0, r"{tools}")
    import hwbm_config, hwbm_meter
    from pathlib import Path
    store = Path(r"{store}")
    for m in (hwbm_config, hwbm_meter):
        m.STORE = store
    hwbm_meter.STORE_TEMP = str(store)
    import controls  # the real control mailboxes are not this test's subject
    controls.classify_all = lambda *a, **k: (controls.CONTINUE, "test")
    def fake(path, kind, task, session, freeze_path=None):
        return {{"job_id": "0272-wd", "task_sha256": "{task}", "worker_session": "{sess}", "kind": kind or "A"}}
    import k4b_release
    k4b_release.verify_release = fake
    hwbm_meter.verify_release = fake
    sys.exit(hwbm_meter.main())
''')


def _alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    return str(pid) in out


@pytest.mark.skipif(os.name != "nt", reason="job-object metering is Windows-only")
def test_runaway_process_tree_is_killed_with_void_watchdog(tmp_path):
    store = tmp_path / "hwbm-store"
    store.mkdir()
    # the inherited meter needs the pre-created ledger and the lock owned by the worker session
    (store / "cpu_ledger.json").write_text(json.dumps(
        {"schema": "x4-oracle-profile-ledger-v1", "cumulative_cpu_s": 0.0,
         "cumulative_measured_cpu_s": 0.0, "cumulative_tail_allowance_s": 0.0, "entries": []}),
        encoding="utf-8")
    (store / "RUN.lock").write_text(json.dumps({"session": SESSION}), encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir()
    (work / "runaway.py").write_text(RUNAWAY, encoding="utf-8")
    wrapper = work / "wrapper.py"
    tools = ROOT / "tools" / "hwbm"
    wrapper.write_text(WRAPPER.format(tools=tools, store=store, task=TASK, sess=SESSION), encoding="utf-8")
    release = work / "release.json"
    release.write_text("{}", encoding="utf-8")
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    t0 = time.time()
    proc = subprocess.run(
        [sys.executable, str(wrapper), "--release", str(release), "--kind", "A", "--task-sha256", TASK,
         "--session", SESSION, "--label", "wd", "--max-cpu", "3", "--",
         sys.executable, str(work / "runaway.py")],
        cwd=work, env=env, capture_output=True, text=True, timeout=120)
    assert time.time() - t0 < 100
    ledger = store / "cpu_ledger.json"
    assert ledger.exists(), proc.stderr
    text = ledger.read_text(encoding="utf-8")
    assert "per-run CPU limit" in text, (proc.stdout, proc.stderr)
    assert hm.classify_stop("per-run CPU limit 3.0", "RUN") == "VOID/WATCHDOG"
    assert not list(store.rglob("STAGE_COMPLETE.json"))
    pidfile = work / "grandchild.pid"
    if pidfile.exists():
        time.sleep(1.0)
        assert not _alive(int(pidfile.read_text()))
