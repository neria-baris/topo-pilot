"""Check circular agreement of stored cylinder-O predictions against the E4 audit.

Usage: python -B e4_output_check.py PATH_TO_TOPO_PILOT
The argument is the checkout containing artifacts/ and docs/proposals/. The original
local E4 artifacts are required. A public checkout alone lacks these arrays.
Only NumPy and the standard library are used. This script reads artifacts, never
loads a model, and writes CSV to stdout. Run with default assertions enabled.

This diagnostic uses the known emission map. It is not a blind estimator of the
latent topology. Each seed shares the same underlying test trajectories.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np


def load(root, kind, identity, keep):
    """Validate canonical content SHA-256 and return only the arrays used."""
    path = root / "artifacts" / kind / identity
    meta = json.loads((path / "meta.json").read_text(encoding="utf8"))
    extra = json.loads((path / "extra.json").read_text(encoding="utf8"))
    assert meta["artifact_id"] == identity and meta["artifact_type"] == kind
    digest = hashlib.sha256()
    data = {}
    with np.load(path / "payload.npz", allow_pickle=False) as src:
        for key in sorted(src):
            x = np.ascontiguousarray(src[key])
            digest.update(f"array:{key}:{x.dtype.str}:{list(x.shape)}\n".encode())
            digest.update(x.tobytes())
            if key in keep:
                data[key] = x
    canonical = json.dumps(extra, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest.update(b"extra:" + canonical.encode("utf8"))
    assert digest.hexdigest() == meta["payload_sha256"], identity
    return data


def ph(x):
    return np.exp(1j * np.pi * x / 6)


def softmax(logits):
    z = logits.astype(float)
    v = np.exp(z - z.max(axis=1, keepdims=True))
    return v / v.sum(axis=1, keepdims=True)


def agreement(v, target):
    assert np.min(abs(v)) > 0
    unit = v / abs(v)
    return max(abs(np.mean(unit * target)), abs(np.mean(unit * target.conj())))


def main(root):
    proposals = root / "docs" / "proposals"
    protocol = (proposals / "CIRCULAR_BASELINE_AUDIT_PROTOCOL.md").read_text(encoding="utf8")
    with (proposals / "CIRCULAR_AUDIT_OUTPUTS" / "panels.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    cols = ("output", "init_output", "oracle_output", "PH", "symbol_bound",
            "output_vs_belief_phase", "output_minus_PH")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["seed", "panel", *cols])
    transition = load(root, "TransitionSpec", "e4dafc7b9785c172", ["T"])["T"]
    for line in protocol.splitlines()[21:24]:
        seed, final_id, init_id, side_id, oracle_id, hist_id, obs_id, emit_id = (
            cell.strip() for cell in line.strip("| ").split("|")
        )
        assert seed in ("1729", "2718", "3141")
        final = load(root, "ActivationSet", final_id, ["logits", "history_id"])
        start = load(root, "ActivationSet", init_id, ["logits", "history_id"])
        side = load(root, "EvalSidecar", side_id, ["sequence_id", "z"])
        oracle = load(root, "OracleOutputs", oracle_id, ["b32", "q", "history_id"])
        hist = load(root, "HistoryIndex", hist_id, ["history_id", "panel", "sequence_id", "end"])
        load(root, "ObservationSet", obs_id, [])
        emission = load(root, "EmissionSpec", emit_id, ["symbol_perm", "centers", "E"])
        for src in (final, start, oracle):
            assert np.array_equal(src["history_id"], hist["history_id"])
        idx = {v: i for i, v in enumerate(side["sequence_id"])}
        seq = [idx[v] for v in hist["sequence_id"]]
        assert len(set(seq)) == len(idx) == 4096 and (hist["end"] == 32).all()
        latent = ph(side["z"][seq, 31] // 12)
        belief = oracle["b32"] @ ph(np.arange(144) // 12)
        assert np.min(abs(belief)) > 0
        g = np.empty(36, complex)
        g[emission["symbol_perm"]] = ph(emission["centers"][:, 0])
        q = oracle["b32"] @ transition @ emission["E"]
        assert np.max(abs(q - oracle["q"])) < 1e-10
        pred = softmax(final["logits"]) @ g
        initial = softmax(start["logits"]) @ g
        ideal = oracle["q"] @ g
        panels = []
        for p in range(1, 9):
            mask = hist["panel"] == p
            assert mask.sum() == 512
            row, = [r for r in rows if r["seed"] == seed and int(r["panel"]) == p
                    and r["representation"] == "model"]
            target = latent[mask]
            assert abs(agreement(belief[mask], target) - float(row["A_b32_angle"])) < 1e-10
            output = agreement(pred[mask], target)
            ph_score = float(row["agreement"])
            scores = [output, agreement(initial[mask], target), agreement(ideal[mask], target),
                      ph_score, float(row["A_symbol_bound"]),
                      agreement(pred[mask], belief[mask] / abs(belief[mask])), output - ph_score]
            panels.append(scores)
            writer.writerow([seed, p, *scores])
        writer.writerow([seed, "median", *np.median(panels, axis=0)])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    main(parser.parse_args().project)
