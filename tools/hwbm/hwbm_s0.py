"""HWBM gate S0, dispatch BINDING (job 0286; design HWBM-DESIGN-v1 section 8, line 135).

(a) the protocol and request files on disk hash to the freeze; (b) the freeze h_exec to the
working tree differs only under tools/hwbm, tests/hwbm, docs/code_index and the tree is clean;
(c) the reused files (everything outside tools/hwbm that tools/hwbm imports, transitively inside
the repo) hash to the freeze table, and the table lists exactly the current imports; (d) the
runtime globals (torch threads, OMP/MKL/OPENBLAS threads, torch default dtype, python/numpy/torch
versions) equal the freeze environment or the registered values. Any defect is
INVALID. `stub_git` (dry runs only) skips (b)."""

from __future__ import annotations  # noqa: I001

import ast
import hashlib
import importlib
import importlib.util
import json
import subprocess
from pathlib import Path

import hwbm_config as cfg  # noqa: F401  first: the sys.path convention

# isort: split
from c1_records import C1GateFailure

INVALID = "INVALID"
THREAD_ENV = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")
REGISTERED_GLOBALS = {"torch_num_threads": 1, "thread_env": dict.fromkeys(THREAD_ENV, "1"),
                      "torch_default_dtype": "torch.float32"}
ALLOWED = ("tools/hwbm/", "tests/hwbm/", "docs/code_index/")
HERE = Path(__file__).resolve().parent


def _sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _imported_names(path: Path) -> set:
    names = set()
    for node in ast.walk(ast.parse(path.read_bytes())):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{a.name}" for a in node.names)
    return names


def _origin(name: str):
    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError, AttributeError):
        return None
    return Path(spec.origin).resolve() if spec and spec.origin and spec.has_location else None


def reuse_files(repo=None) -> list:
    """Sorted repo-relative posix paths of every file outside tools/hwbm that tools/hwbm imports,
    transitively within the repo (static imports, resolved on the sys.path hwbm_config builds,
    function-level imports included; parent package __init__ files included)."""
    repo = Path(repo or cfg.REPO).resolve()
    own = (repo / "tools" / "hwbm").resolve()
    for f in sorted(own.glob("hwbm_*.py")):  # run sys.path edits of the reused modules
        importlib.import_module(f.stem)
    todo, seen, out = sorted(own.glob("*.py")), set(), set()
    while todo:
        cur = todo.pop()
        if cur in seen:
            continue
        seen.add(cur)
        for name in _imported_names(cur):
            for k in range(1, name.count(".") + 2):  # parents first: a.b.c -> a, a.b, a.b.c
                o = _origin(".".join(name.split(".")[:k]))
                if o and o.suffix == ".py" and repo in o.parents and own not in o.parents:
                    out.add(o.relative_to(repo).as_posix())
                    todo.append(o)
    return sorted(out)


def reuse_table(repo, paths, rev=None) -> dict:
    repo = Path(repo)
    if rev is None:
        return {p: _sha(repo / p) for p in paths}
    return {p: hashlib.sha256(subprocess.run(["git", "show", f"{rev}:{p}"], cwd=repo,
            capture_output=True, check=True).stdout).hexdigest() for p in paths}


def _git_lines(repo, *args) -> list:
    out = subprocess.run(["git", *args], cwd=repo, capture_output=True, check=True).stdout
    return [ln for ln in out.decode("utf-8").splitlines() if ln]


def runtime_globals() -> dict:
    """The live process globals S0(d) audits (versions as hwsc_records.environment reports)."""
    import os
    import sys

    import numpy
    import torch

    return {"torch_num_threads": torch.get_num_threads(),
            "thread_env": {k: os.environ.get(k) for k in THREAD_ENV},
            "torch_default_dtype": str(torch.get_default_dtype()),
            "python": sys.version, "numpy": numpy.__version__, "torch": torch.__version__}


def audit_globals(fz: dict, live: dict) -> list:
    """Mismatches between the live globals and the registered values / the freeze environment."""
    reg, env, bad = fz.get("registered_globals") or REGISTERED_GLOBALS, fz.get("environment"), []
    for k in ("torch_num_threads", "torch_default_dtype"):
        if live.get(k) != reg.get(k):
            bad.append(f"{k} is {live.get(k)!r}, registered {reg.get(k)!r}")
    for k, want in (reg.get("thread_env") or {}).items():
        if (live.get("thread_env") or {}).get(k) != want:
            bad.append(f"{k} is {(live.get('thread_env') or {}).get(k)!r}, registered {want!r}")
    for k in ("python", "numpy", "torch"):
        if not isinstance(env, dict) or live.get(k) != env.get(k):
            bad.append(f"{k} version differs from the freeze environment")
    return bad


def s0(release: dict, repo=None, stub_git: bool = False, current_reuse=None,
       live_globals=None) -> dict:
    repo = Path(repo or cfg.REPO)
    try:
        fz_path = Path(release["freeze_path"])
        raw = fz_path.read_bytes()
        fz = json.loads(raw.decode("utf-8"))
    except (KeyError, OSError, ValueError) as exc:
        raise C1GateFailure(INVALID, f"S0: freeze unreadable: {exc!r}") from exc
    bad = []
    if hashlib.sha256(raw).hexdigest() != release.get("freeze_sha256"):
        bad.append("freeze sha256 differs from the release")
    for label in ("protocol", "request"):  # (a)
        try:
            if _sha(fz[f"{label}_path"]) != fz[f"{label}_sha256"]:
                bad.append(f"{label} file sha256 differs from the freeze")
        except (KeyError, OSError):
            bad.append(f"{label} path or sha256 missing or unreadable")
    if release.get("protocol_sha256") != fz.get("protocol_sha256"):
        bad.append("release protocol_sha256 differs from the freeze")
    if not stub_git:  # (b)
        changed = _git_lines(repo, "diff", "--name-only", fz["h_exec"])
        changed += _git_lines(repo, "diff", "--name-only", fz["h_exec"], "HEAD")
        out = [p for p in changed if not p.startswith(ALLOWED)]
        dirty = _git_lines(repo, "status", "--porcelain")
        if out or dirty:
            bad.append(f"protected paths changed {sorted(set(out))[:10]}, dirty tree {dirty[:10]}")
    table = fz.get("reuse_sha256") or {}  # (c)
    now = reuse_files(repo) if current_reuse is None else list(current_reuse)
    if not table or sorted(table) != sorted(now):
        bad.append("reuse table is empty or differs from the current imports")
    else:
        bad += [f"reused file differs: {p}" for p, h in table.items()
                if not (repo / p).is_file() or _sha(repo / p) != h]
    bad += audit_globals(fz, runtime_globals() if live_globals is None else live_globals)  # (d)
    if bad:
        raise C1GateFailure(INVALID, "S0: " + "; ".join(bad))
    return {"h_exec": fz["h_exec"], "reuse_files": len(table), "git_checked": not stub_git,
            "globals_audited": True}


def gate(ctx, log):
    """Dispatch hook: first gate of every real stage. A dry stage without a freeze in its release
    skips S0; a dry stage with one runs S0 with the git check stubbed."""
    if ctx.dry and not ctx.release.get("freeze_path"):
        return None
    try:
        vals = s0(ctx.release, stub_git=ctx.dry)
    except C1GateFailure as exc:
        log.add("S0", "FAIL", exc.status, values={"reason": str(exc.reason)[:800]})
        raise
    log.add("S0", values=vals)
    return vals
