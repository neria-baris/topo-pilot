"""HWBM registry source for hwsg-store (job 0309 ruling F-1). The worlds study wrote no registry
obligation file, so this fail-closed source replaces source_obligation(hwsg-store): per-world TRAIN
ObservationSets (hwsg_registry.source_own), every HIST_*.npz under stages/S3|S7 at any depth
through the token reader, the study's own registry digest files, and an explicit frozen name rule
for the non-history arrays. Any other array is `other` and fails the registry closed. Checkpoints
are never opened; nothing here reads sealed files.
"""

from __future__ import annotations  # noqa: I001

import re
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention  # noqa: F401

# isort: split
import hwsc_registry
import hwsg_config as gc
import hwsg_registry
import numpy as np

_SPEC = r"(WorldSpec|TransitionSpec|EmissionSpec|Checkpoint)"
_STAGE = r"worlds/[^/]+/stages"
# Frozen name rules for arrays that hold no 32-token history (after stripping superseded/<id>/).
NON_HISTORY = tuple(re.compile(p) for p in (
    rf"^worlds/[^/]+/artifacts/{_SPEC}/[^/]+/(payload\.npz|state\.pt)$",
    rf"^{_STAGE}/S4/ORACLE_(cal|val)\.npz$",
    rf"^{_STAGE}/S4a/(ACTS_[A-Za-z0-9_]+|CHART_\d+|DECODER_\d+|INIT_CHART_\d+)\.npz$",
    rf"^{_STAGE}/S8/RATIO_DRAWS\.npz$",
    r"^kc/artifacts/(WorldSpec|TransitionSpec|EmissionSpec)/[^/]+/payload\.npz$",
    r"^registry/(rehearsal/)?runs/(K-REG[12]|REHEARSAL)/run_\d+\.npy$",
))
REG_DIGESTS = re.compile(r"^registry/(rehearsal/)?(K-REG[12]|REHEARSAL)_digests\.npz$")
OWN_OBS = re.compile(
    r"^worlds/(" + "|".join(re.escape(str(gc.world(t).key)) for t in gc.TAGS)
    + r")/artifacts/ObservationSet/")
SUPERSEDED = re.compile(r"^superseded/[^/]+/")


def is_hist(f: Path) -> bool:
    """HIST_*.npz directly in stages/S3 or stages/S7 (any prefix, so superseded/ at any depth)."""
    return (f.name.startswith("HIST_") and f.suffix == ".npz" and f.parent.name in ("S3", "S7")
            and f.parent.parent.name == "stages")


def _digest_file(f: Path, out: dict, need_ids: bool) -> None:
    with np.load(f, allow_pickle=False) as z:
        names = set(z.files)
        if "digests" not in names or (need_ids and "seq_ids" not in names):
            raise ValueError("digest file lacks digests/seq_ids")
        dig = np.asarray(z["digests"]).astype(str).reshape(-1)
        ids = np.asarray(z["seq_ids"], dtype=np.int64).reshape(-1) if "seq_ids" in names else ()
    out["digests"] |= set(dig.tolist()) - {""}
    out["seq_ids"] |= set(int(i) for i in ids)
    out["files"].append({"path": str(f), "rows": int(len(dig))})


def _hist_ids(f: Path, out: dict) -> None:
    with np.load(f, allow_pickle=False) as z:
        if "seq_ids" not in z.files:
            raise ValueError("HIST file lacks seq_ids")
        ids = np.asarray(z["seq_ids"], dtype=np.int64).reshape(-1)
    out["seq_ids"] |= set(int(i) for i in ids)


def source_hwsg_store(store) -> dict:
    store = Path(store)
    out = hwsg_registry._new(store.is_dir())
    if not store.is_dir():
        return hwsg_registry._close(out)
    hwsg_registry._merge(out, hwsg_registry.source_own(store, gc.TAGS))
    seen_reg2 = False
    for f in hwsc_registry._walk_arrays(store, None):
        rel = f.relative_to(store).as_posix()
        base = SUPERSEDED.sub("", rel) if rel.startswith("superseded/") else rel
        try:
            if OWN_OBS.match(rel):
                continue  # covered by source_own above
            if is_hist(f):
                hwsc_registry._token_file(f, out)
                _hist_ids(f, out)
            elif REG_DIGESTS.match(base):
                top = rel == "registry/K-REG2_digests.npz"
                _digest_file(f, out, need_ids=top)
                seen_reg2 = seen_reg2 or top
            elif any(r.match(base) for r in NON_HISTORY):
                out["non_history"].append({"path": rel, "name_only": True})
            else:
                out["other"].append({"path": rel, "reason": "unassigned array file"})
        except Exception as exc:  # noqa: BLE001
            out["other"].append({"path": rel, "reason": f"unreadable {exc!r}"})
    if not seen_reg2:
        out["other"].append({"path": "registry/K-REG2_digests.npz",
                             "reason": "own K-REG2 digests absent or unreadable"})
    return hwsg_registry._close(out)
