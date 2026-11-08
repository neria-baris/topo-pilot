"""HWBM release schema hwbm-release-v1 and registry loading from release paths (job 0281).

The release carries the registry paths (relative to the hwbm store) and their sha256; the gates
load exactly those files and verify the hashes. No path is reconstructed from the store or the
attempt suffix. A missing, empty or malformed key is INCONCLUSIVE/AUTHORITY."""

from __future__ import annotations  # noqa: I001

import hashlib
import json
from pathlib import Path, PurePosixPath

import hwbm_config as cfg  # noqa: F401  first: the sys.path convention

# isort: split
from c1_records import C1GateFailure

SCHEMA = "hwbm-release-v1"
AUTH = "INCONCLUSIVE/AUTHORITY"
ADDENDA = ("25", "26", "43", "44", "47")
COMMON = ("freeze_path", "freeze_sha256", "protocol_sha256", "kreg1_path", "kreg1_sha256",
          "kreg1_certificate", "worker_session")
RELEASE_B = ("kreg2_path", "kreg2_sha256")


def sha256_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _bad(msg):
    raise C1GateFailure(AUTH, f"release: {msg}")


def _rel_path(v, key):
    p = PurePosixPath(str(v).replace("\\", "/"))
    if not str(v) or p.is_absolute() or ".." in p.parts or (len(str(v)) > 1 and str(v)[1] == ":"):
        _bad(f"{key} must be a relative path inside the store, got {v!r}")


def validate(release: dict, stage: str = "E1", attempt_suffix=None) -> dict:
    """Validate a hwbm-release-v1 release. E2 and REL (release B) additionally need kreg2_*.
    Returns the release unchanged."""
    if not isinstance(release, dict) or release.get("schema") != SCHEMA:
        _bad(f"schema must be {SCHEMA!r}")
    add = release.get("addenda")
    if not isinstance(add, dict):
        _bad("addenda missing")
    for n in ADDENDA:
        e = add.get(n) or add.get(int(n))
        if not isinstance(e, dict) or not e.get("path") or not e.get("sha256"):
            _bad(f"addendum {n} needs path and sha256")
    need = COMMON + (RELEASE_B if stage in ("E2", "REL") else ())
    miss = [k for k in need if not release.get(k)]
    if miss:
        _bad(f"missing keys {miss}")
    if not isinstance(release.get("attempt_suffix"), str):
        _bad("attempt_suffix missing (use the empty string for none)")
    if attempt_suffix is not None and release["attempt_suffix"] != attempt_suffix:
        _bad("attempt_suffix differs from the running stage")
    for k in ("kreg1_path", "kreg2_path"):
        if release.get(k):
            _rel_path(release[k], k)
    return release


def load_registry(store, release: dict, which: str):
    """The c2_registry.Registry whose manifest is exactly release[<which>_path] (which = kreg1 or
    kreg2), after the manifest sha256 and, for kreg1, the certificate are verified."""
    import c2_registry

    path = Path(store) / release[f"{which}_path"]
    if not path.is_file() or sha256_file(path) != release[f"{which}_sha256"]:
        raise C1GateFailure(AUTH, f"{which}: manifest {path.name} missing or sha256 differs")
    man = json.loads(path.read_bytes().decode("utf-8"))
    if which == "kreg1" and man.get("certificate") != release.get("kreg1_certificate"):
        raise C1GateFailure(AUTH, "kreg1: certificate differs from the release")
    return _registry_at(c2_registry, path.parent, man)


def _registry_at(c2_registry, reg: Path, man: dict):
    """c2_registry.Registry.load for a registry directory of any name (same re-hash rules)."""
    import numpy as np

    version = man["version"]
    dpath = reg / f"{version}_digests.npz"
    if c2_registry.cd.file_sha(dpath) != man.get("digest_file_sha256"):
        raise C1GateFailure("INCONCLUSIVE/REGISTRY_INCOMPLETE",
                            f"{dpath.name} does not re-hash to its manifest")
    with np.load(dpath, allow_pickle=False) as z:
        digests = set(z["digests"].astype(str).tolist())
        seqs = set(np.asarray(z["seq_ids"], dtype=np.int64).tolist())
    x6 = c2_registry.Registry._x6(reg, man.get("x6") or {})
    return c2_registry.Registry(digests, x6, man.get("sealed_ranges", {}),
                                man.get("predicates", ["sealed_d2a"]), man, seqs)


# ----------------------------------------------------------------- per-stage keys and builder
# Keys the release must hold at each real stage (job 0286). K4B = the meter's own verify_release
# fields; kind B (E2) adds the inherited FIELDS_B.
K4B = ("kind", "job_id", "task_sha256", "worker_session", "protocol_sha256", "freeze_sha256",
       "reservation")
S0_KEYS = ("freeze_path", "freeze_sha256", "protocol_sha256")
STAGE_KEYS = {
    "JB1": K4B + S0_KEYS, "O": K4B + S0_KEYS, "JB2": K4B + S0_KEYS, "KC": K4B + S0_KEYS,
    "ID_REG1": K4B + S0_KEYS,  # kreg1 does not exist yet: ID_REG1 builds it
    "E1": K4B + COMMON + ("schema", "addenda", "attempt_suffix"),
    "REL": K4B + COMMON + ("schema", "addenda", "attempt_suffix", "accept", "N"),
    "E2": K4B + COMMON + RELEASE_B + ("schema", "addenda", "attempt_suffix", "N", "k",
                                      "kreg2_sources", "accept", "e1_suffix"),
    "EXPORT": K4B + S0_KEYS + ("e2_suffix",),
}


def missing_for(release: dict, stage: str) -> list:
    return [k for k in STAGE_KEYS[stage] if release.get(k) in (None, "")
            and not (k in ("attempt_suffix", "e1_suffix", "e2_suffix") and release.get(k) == "")]


def build_release(path, stage: str, **keys) -> dict:
    """Write a release document for `stage` exclusively (never overwrites); every key of
    STAGE_KEYS[stage] must be given (attempt_suffix and e1_suffix may be the empty string)."""
    rel = {"schema": SCHEMA, "attempt_suffix": "", **keys}
    miss = missing_for(rel, stage)
    if miss:
        _bad(f"stage {stage} release lacks {miss}")
    if stage == "E1" or stage in ("REL", "E2"):
        validate(rel, "E2" if stage == "E2" else "E1")
    with Path(path).open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rel, indent=1, sort_keys=True) + "\n")
    return rel
