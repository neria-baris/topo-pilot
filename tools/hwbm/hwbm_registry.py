"""HWBM registry adapter: own-draw projection, the frozen folder inventory, the sources override
for hwsg_registry.build, separation checks and the namespace search (API_CONTRACT.md section 15;
design D section 12). The registry never opens sealed/, payload.npz or state.pt; path-opening
goes through hwsg_config.guard/read_json/read_bytes.
"""

from __future__ import annotations  # noqa: I001

import hashlib
import json
import os
import re
import time
from collections.abc import Iterable
from itertools import combinations
from pathlib import Path

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_hwsg_source
import hwsc_config
import hwsc_data
import hwsc_registry
import hwsg_config as gc
import hwsg_registry
import numpy as np
from c1_records import C1GateFailure

from topo_pilot.contracts import SeedTree, SequenceLayout
from topo_pilot.dataset import HMMSampler

STORE_NAME = "hwbm-store"
INCOMPLETE = "INCONCLUSIVE/REGISTRY_INCOMPLETE"
LINEAGE = "FAIL_TECHNICAL/LINEAGE"
INVENTORY_PATH = Path(__file__).resolve().parent / "registry_inventory.json"
ARCHIVE = Path("X:/Downloads/topo-archive")
ROLES = ("oracle_fit", "oracle_feas", "cal", "val", "test")
VERSIONS = tuple(hwsg_registry.REG["versions"])
TEXT_SUFFIXES = (".py", ".md", ".json", ".txt", ".toml", ".yaml", ".yml", ".cfg", ".sh")


def own_draw(path) -> bool:
    """.../hwbm-store/worlds/<w>/stages/S3|S7/HIST_*.npz (copy of the hwsg_config._own_draw
    pattern)."""
    s = str(path).replace("\\", "/")
    return (f"/{STORE_NAME}/worlds/" in s and s.endswith(".npz")
            and ("/stages/S3/HIST_" in s or "/stages/S7/HIST_" in s))


def certificate_inv(inv: dict) -> dict:
    """The inventory without the own store's E1/E2 draw tables (hwsg_config.certificate_inv
    pattern)."""
    row = inv.get(STORE_NAME)
    if not isinstance(row, dict):
        return inv
    row = dict(row, history_files=[f for f in row.get("history_files", []) if not own_draw(f)],
               history_shapes={k: v for k, v in row.get("history_shapes", {}).items()
                               if not own_draw(k)})
    return dict(inv, **{STORE_NAME: row})


_REG_DIGESTS = re.compile(r"^(K-REG[12]|REHEARSAL)_digests.*\.npz$")


def own_store_class(path) -> str | None:
    """What an array under hwbm-store is: a draw table (own_draw), a registry digest file
    (K-REG*_digests*.npz, also superseded copies), a chart copy (worlds/<w>/stages/S4a/CHART_*.npz);
    None for anything else (fails closed in the inventory)."""
    s = str(path).replace("\\", "/")
    name = s.rsplit("/", 1)[-1]
    if f"/{STORE_NAME}/" not in s:
        return None
    if own_draw(s):
        return "draw_table"
    if _REG_DIGESTS.match(name):
        return "registry_digests"
    if name.startswith("CHART_") and name.endswith(".npz") and "/stages/S4a/" in s:
        return "chart_copy"
    return None


def inventory_own(root, readers) -> dict:
    """hwsg_registry.inventory_g with hwbm-store treated as this study's own store: its violation
    row and unlisted entry are dropped, its arrays are classified (own_store_class; any other
    array, identity reference or unreadable file is a violation), and the returned inventory is
    certificate_inv (own draw tables removed)."""
    r = hwsg_registry.inventory_g(root, readers)
    viol = [v for v in r["violations"] if v["name"] != STORE_NAME]
    row, classes = r["inv"].get(STORE_NAME), dict(r["classes"])
    if isinstance(row, dict):
        files = list(row.get("history_files", [])) + list(row.get("identity_refs", []))
        bad = [f for f in files if own_store_class(f) is None]
        bad += [u["path"] for u in row.get("unreadable", [])]
        if bad:
            viol.append({"name": STORE_NAME, "reason": f"{len(bad)} array(s) of the own store are "
                         f"not a draw table, registry digest file or chart copy: {bad[:5]}"})
        classes[STORE_NAME] = {"class": "INCOMPLETE" if bad else "SCANNED",
                               "reason": "own store: arrays classified by own_store_class"}
    return dict(r, inv=certificate_inv(r["inv"]), classes=classes, violations=viol,
                unlisted=[n for n in r["unlisted"] if n != STORE_NAME],
                status=INCOMPLETE if viol else "PASS")


def _top_names(p: Path) -> list:
    return sorted(x.name for x in Path(p).iterdir() if x.is_dir()) if Path(p).is_dir() else []


def inventory_table(root: Path) -> dict:
    """Contract form: the frozen table and the topo-scratch location are module constants."""
    return inventory_check(root, gc.SCRATCH, INVENTORY_PATH)


def inventory_check(root: Path, scratch: Path, table_path: Path) -> dict:
    """Every top-level folder of root and of topo-scratch must be covered by name in the frozen
    table (registry_inventory.json: {"root": [...], "scratch": [...], "scratch_prefixes": [...]});
    an unknown folder, a missing table or a present HWSUS path fails closed."""
    tp = Path(table_path)
    if not tp.is_file():
        raise C1GateFailure(INCOMPLETE, f"frozen inventory table {tp.name} absent")
    raw = tp.read_bytes()
    tab = json.loads(raw.decode("utf-8"))
    sc = Path(scratch)
    out = {"root": _top_names(root), "scratch": _top_names(sc),
           "sha256": hashlib.sha256(raw).hexdigest()}
    for label, names in (("root", out["root"]), ("scratch", out["scratch"])):
        known = set(tab.get(label, ()))
        pre = tuple(tab.get(f"{label}_prefixes", ()))
        bad = [n for n in names if n not in known and not n.startswith(pre or ("\0",))]
        if bad:
            raise C1GateFailure(INCOMPLETE, f"unlisted {label} folders: {bad}")
        hw = [n for n in names if cfg.hwsus_forbidden(n) or n.lower().startswith("hwsus")]
        if hw:
            raise C1GateFailure(INCOMPLETE, f"HWSUS paths present (absent-expected): {hw}")
    return out


def source_archive(archive: Path) -> dict:
    """Digests of history arrays under topo-archive through the inherited token reader."""
    out = hwsg_registry._new()
    if not Path(archive).is_dir():
        return hwsg_registry._close(out)
    for f in hwsc_registry._walk_arrays(Path(archive), None):
        try:
            hwsc_registry._token_file(f, out)
        except Exception as exc:  # noqa: BLE001
            out["other"].append({"path": str(f), "reason": f"unreadable {exc!r}"})
    return hwsg_registry._close(out)


def hwbm_sources(root, scratch, worlds) -> dict:
    """The sources_fn override for hwsg_registry.build: hwsg-store through hwbm_hwsg_source
    (it has no obligation), topo-archive through the token reader, the frozen inventory check,
    and no own-draw rows (the own roles of this study live in hwbm-store and are covered by
    separation())."""
    root_p = Path(root)

    def dry():
        res = hwsg_registry._merge(hwsg_registry._new(), hwsc_registry.source_dry())
        for fn in (lambda: hwsg_registry.source_hwsc(root_p / "hwsc-store"),
                   lambda: hwsg_registry.source_obligation(root_p / "hwsu-store"),
                   lambda: hwsg_registry.source_obligation(root_p / "hwsd-store"),
                   lambda: hwbm_hwsg_source.source_hwsg_store(root_p / "hwsg-store"),
                   lambda: hwsg_registry.source_scratch_g(scratch, None),
                   lambda: source_archive(ARCHIVE)):
            try:
                hwsg_registry._merge(res, fn())
            except OSError as e:  # an unresolved store fails closed (contract section 15)
                raise C1GateFailure(INCOMPLETE, f"store unresolved: {e}") from e
        res["status"] = hwsg_registry._close(res)["status"]
        return res

    def inventory(readers):
        inventory_check(root_p, scratch, INVENTORY_PATH)
        return inventory_own(root_p, readers)

    return {"dry": dry, "inventory": inventory,
            "own": lambda: hwsg_registry._close(hwsg_registry._new())}


def build_registry(version: str, out_dir, root, scratch, worlds, extra=None) -> dict:
    if version not in VERSIONS:
        raise ValueError(f"registry version {version!r} not in {VERSIONS}")
    man = hwsg_registry.build(version, out_dir, root=root, scratch=scratch, worlds=worlds,
                              extra=extra, sources_fn=hwbm_sources)
    table = inventory_check(Path(root), Path(scratch), INVENTORY_PATH)
    add = {"hwbm_inventory_sha256": table["sha256"],
           "namespace_search": namespace_search(cfg.REPO, [str(v) for v in cfg.MASTERS.values()],
                                                ("tools/hwbm", "tests/hwbm")),
           "own_draw_projection": []}
    path = Path(out_dir) / f"HWBM_ADDITIONS_{version}.json"
    with path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(add, sort_keys=True) + "\n")
    return {**man, **add}


def _digest_set(t) -> tuple:
    t = hwsg_registry._table(t)
    return set(np.asarray(t["digest"]).astype(str).tolist()), \
        set(np.asarray(t["seq_ids"]).tolist())


def separation(reg, tables_by_world: dict) -> dict:
    """hwsg_registry.separation_g plus the within-HWBM disjointness of the roles of each world
    (H2, H2F, O-8); any collision is FAIL_TECHNICAL/LINEAGE and nothing is redrawn."""
    coll = {}
    for w, tabs in tables_by_world.items():
        sets = {r: _digest_set(t) for r, t in tabs.items() if r in ROLES}
        for a, b in combinations(sorted(sets), 2):
            n = len(sets[a][0] & sets[b][0]) + len(sets[a][1] & sets[b][1])
            coll[f"{w}:{a}_{b}"] = n
    base = hwsg_registry.separation_g(reg, tables_by_world)
    bad = sum(coll.values())
    status = LINEAGE if bad or base["status"] == LINEAGE else base["status"]
    return {"status": status, "within_collisions": coll, "collisions": bad, "base": base}


def _rel_exclude(root: Path, e) -> str:
    """An excluded path is given relative to tree_root or absolute (then made relative)."""
    p = Path(str(e))
    if p.is_absolute():
        try:
            p = p.relative_to(root)
        except ValueError:
            return str(e).replace("\\", "/").strip("/")
    return p.as_posix().strip("/")


def namespace_search(tree_root: Path, tokens: Iterable[str], exclude: Iterable[str]) -> list:
    """Whole-token search of tools, src and tests under tree_root (not .git, not the public
    summary paths, never an excluded path); hits are {"path", "line", "token"}."""
    root = Path(tree_root)
    ex = tuple(_rel_exclude(root, e) for e in exclude)
    pats = [(t, re.compile(rf"(?<!\w){re.escape(str(t))}(?!\w)")) for t in tokens]
    hits = []
    for sub in ("tools", "src", "tests"):
        for folder, dirs, files in os.walk(root / sub):
            here = Path(folder)
            rel_dir = here.relative_to(root).as_posix()
            dirs[:] = sorted(d for d in dirs if d != ".git" and not gc.public_summary(here / d)
                             and not any((f"{rel_dir}/{d}").startswith(e) for e in ex if e))
            for n in sorted(files):
                p = here / n
                rel = p.relative_to(root).as_posix()
                if p.suffix not in TEXT_SUFFIXES or any(rel.startswith(e) for e in ex if e):
                    continue
                if gc.public_summary(p) or p.stat().st_size > 5_000_000:
                    continue
                for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore")
                                         .splitlines(), 1):
                    for t, pat in pats:
                        if pat.search(line):
                            hits.append({"path": rel, "line": i, "token": str(t)})
    return hits


# ---------------------------------------------------------------------------------- gates S0..END
def gate_s0(freeze: dict, request: dict) -> dict:
    ok_sha = all(freeze.get(k) == request.get(k) for k in ("protocol_sha256", "request_sha256"))
    bad = [p for p in request.get("protected_diff", ())
           if not str(p).startswith(("tools/hwbm", "tests/hwbm", "docs/code_index"))]
    if not ok_sha or bad:
        raise C1GateFailure("INVALID", f"S0: sha equal {ok_sha}, protected paths changed {bad}")
    return {"ok": True}


def gate_pf(paths: dict) -> dict:
    long = [f for f in paths.get("files", ()) if len(Path(f).read_text("utf-8").splitlines()) > 400]
    root = str(paths.get("root", "")).replace("\\", "/")
    bt = [b for b in paths.get("basetemps", ())
          if str(b).replace("\\", "/").startswith(root) or "test_hwbm-" not in str(b)]
    if long or bt:
        raise C1GateFailure("INVALID", f"PF: files over 400 lines {long}, basetemps {bt}")
    return {"ok": True}


def t_pre(fn, rows512) -> dict:
    a, b = np.asarray(fn(rows512)), np.asarray(fn(rows512))
    if a.shape != b.shape or a.tobytes() != b.tobytes():
        raise C1GateFailure("FAIL_TECHNICAL/DETERMINISM", "T-PRE: 512 VAL rows not bitwise equal")
    return {"ok": True}


def archive_stale_lock(store: Path, name: str, attested_by: str, reason: str) -> Path:
    """G0 stale-lock attestation (D 8.1): move <store>/<name> (a RUN.lock or OPERATION_ACTIVE.json
    judged stale by the coordinator) into <store>/logs/ with an exclusive, non-overwriting name
    and a sidecar record carrying its sha256; the content is preserved, never deleted."""
    store = Path(store)
    lock = store / name
    if not lock.is_file():
        raise C1GateFailure("INCONCLUSIVE/AUTHORITY", f"G0: no lock {name} to attest in {store}")
    raw = lock.read_bytes()
    logs = store / "logs"
    logs.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    dest = logs / f"{name}.STALE_{stamp}"
    n = 0
    while dest.exists():
        n += 1
        dest = logs / f"{name}.STALE_{stamp}_{n}"
    note = {"archived_from": lock.name, "sha256": hashlib.sha256(raw).hexdigest(),
            "attested_by": str(attested_by), "reason": str(reason), "utc": stamp}
    with open(str(dest) + ".attest.json", "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(note, sort_keys=True) + "\n")
    os.replace(lock, dest)  # a move: the bytes survive in logs/
    return dest


def end_gate(endpoint: dict) -> dict:
    bad = [k for k, v in endpoint.items() if isinstance(v, float) and not np.isfinite(v)]
    if bad:
        raise C1GateFailure("FAIL_TECHNICAL/NUMERICAL", f"END: ranks/estimates not finite {bad}")
    return {"ok": True}


def world_process(tag: str) -> tuple:
    return tuple(hwsc_config.PROCESS) if tag == "w*" else tuple(gc.world(tag).process)


def data_generator(split, world_key, role, block) -> np.random.Generator:
    return SeedTree(cfg.MASTERS["hist"]).generator("data", cfg.SCOPE, world_key, role, int(block))


def sample_role(T, E_canon, pi, tag: str, role: str, n: int, block: int = 0) -> tuple:
    """One HMMSampler.sample on the role stream; rows in ascending sequence-ID order."""
    gen = data_generator(role, cfg.world_key(tag), role, block)
    tokens, states = HMMSampler(T, E_canon, pi, SequenceLayout()).sample(int(n), gen)
    canon = np.asarray(tokens[:, :32], dtype=np.uint8)
    del tokens, states
    ids = hwsc_data.block_ids(role, block, n, scope=cfg.SCOPE, process=world_process(tag))
    order = np.argsort(ids, kind="stable")
    return np.ascontiguousarray(canon[order]), np.ascontiguousarray(ids[order])
