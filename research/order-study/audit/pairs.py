"""Read-only audit of completed topo-pilot HWSU, C2 and C2ND endpoint arrays.

Run: python pairs.py [archive_root] [--only pairs|readout|oracle]
archive_root is the parent of the *-store directories, not the Git checkout.
Requires only NumPy in addition to the standard library. No model is loaded.
The script opens no sealed validation records and does not run project code.
"""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


def report(path, digest):
    content = path.read_bytes()
    if sha256(content).hexdigest() != digest:
        raise ValueError(f"Not the reviewed version of {path}")
    return json.loads(content)


def read_array(path, key):
    with np.load(path, allow_pickle=False) as data:
        a = data[key]
    if not np.all(np.isfinite(a)):
        raise ValueError(f"Non-finite values in {path}, key {key}")
    return a


def pairs(root):
    """Pair by row index, as in PROTOCOL_HWSU_v1.md section 2.1. Do not sort IDs."""
    folder = root / "hwsu-store/stages/E2"
    r = report(folder / "REPORT.json",
               "9955f63366561f2f27e6506d2b732b5e0836cb4acfc1e7192ec6776a46cdd8db")
    a, b = [read_array(folder / f"HIST_test_a{i}_b0.npz", "canon32") for i in (1, 2)]
    g = read_array(folder / "ORACLE_E2_test.npz", "G")
    if a.shape != b.shape or a.shape != (r["N"], 32) or g.shape != (r["N"],):
        raise ValueError("Unexpected HWSU dimensions")
    np.testing.assert_array_equal(a[:, -4:], b[:, -4:])
    unique = len(np.unique(np.concatenate((a, b)), axis=0))
    if unique != 2 * len(a) or np.any(g <= 0):
        raise ValueError("Expected distinct histories and positive G")
    print(f"HWSU, w*: {len(a)} test pairs, {unique} distinct histories")
    print("theta = sum(A) / sum(G), a signed oracle-aligned response, not accuracy.")
    data = folder / "PAIR_E2_test.npz"
    effects = {}
    for model in ("620301", "620302", "620303"):
        value = effects[model] = read_array(data, "A_" + model)
        for cutoff in (10, 30):
            z = read_array(data, f"ZR{cutoff:03d}_{model}")
            np.testing.assert_allclose(z, value - (cutoff / 100) * g, atol=1e-12)
        np.testing.assert_allclose(value.sum() / g.sum(),
                                   r["descriptives"]["theta_hat"][model], atol=1e-12)
    print("Only k >= 4 was fixed in advance. Longer suffixes are nested post hoc subsets.")
    print("The suffix distribution in these subsets is biased toward more frequent matches.")
    print("condition            N   mean(G)  model     A>0     theta      min(A)")
    masks = [(f"last {k} match", np.all(a[:, -k:] == b[:, -k:], axis=1))
             for k in range(4, 9)]
    masks.append(("below G p99", g < np.percentile(g, 99)))
    for label, mask in masks:
        n = int(mask.sum())
        if not n:
            print(f"{label:<18} {n:4d}")
            continue
        for model, value in effects.items():
            v = value[mask]
            print(f"{label:<18} {n:4d}  {g[mask].mean():.6f}  {model}  "
                  f"{(v > 0).sum():5d}  {v.sum() / g[mask].sum():8.6f}  {v.min():10.6g}")
        if n == 1:
            i = np.flatnonzero(mask)[0]
            print(f"  Zero-based row {i}, final eight tokens: {a[i, -8:]} and {b[i, -8:]}")
    print("A nonzero A rules out a suffix-only prediction on that pair.")
    print("These checks cannot identify the readout direction or a typical memory length.")


def readout(root):
    """Invert the two threshold arrays of c2_attrib.py and nd_attrib.py."""
    c2 = root / "c2-readout-store/stages/S5"
    nd = root / "c2nd-store/stages/S5"
    c2_report = report(c2 / "report.json",
                       "2daeb7bb340856955c502163a69666e861cb746ebcf38d3486a31cdf2e139ff2")
    nd_report = report(nd / "report.json",
                       "f692207fddbb46c248f3519eda71306887e9b76a15bd24a38173d9855b70b690")
    print("\nC2 and C2ND, w0: signed ratios of sums on separate samples.")
    print("K1/K2 use one/two harmonics. Euclidean changes the projector.")
    print("family           model   registered      K1       K2    Euclidean")
    for folder, r, family, code, label in (
        (c2, c2_report, "R", "Z", "C2 code"),
        (nd, nd_report, "N-R", "Zc", "C2ND complement"),
        (nd, nd_report, "D", "Z", "C2ND decoy"),
    ):
        prefixes = [""] if family == "D" else ["", "R_K1:", "R_K2:", "R_E:"]
        for model in ("1729", "2718", "3141"):
            path = folder / f"ENDPOINT_{family.replace('-', '')}_{model}.npz"
            bounds = r["families"][family]["per_model"][model]["bounds"]
            shares = []
            for prefix in prefixes:
                low, high = [prefix + code + t for t in ("010", "050")]
                z10, z50 = read_array(path, low), read_array(path, high)
                for key, z in ((low, z10), (high, z50)):
                    np.testing.assert_allclose(z.mean(), bounds[key]["mean"], atol=1e-12)
                # Each threshold array is part - threshold * full, zero on excluded rows.
                full = (z10 - z50) / 0.40
                part = z10 + 0.10 * full
                if not prefix:
                    ref = full
                    target = "NEGc" if family == "N-R" else "NEG"
                    np.testing.assert_allclose(part, read_array(path, target), atol=1e-12)
                else:
                    np.testing.assert_allclose(full, ref, atol=1e-12)
                if full.sum() <= 0:
                    raise ValueError("Nonpositive readout denominator")
                shares.append(part.sum() / full.sum())
            print(f"{label:<16} {model}     " + " ".join(f"{s:8.6f}" for s in shares))
    print("These C2 shifts alter the penultimate observation and do not test a fixed suffix of four.")


def oracle(root):
    folder = root / "hwsu-store/stages/OF"
    r = json.loads((folder / "OF_REPORT.json").read_bytes())
    g, part = [read_array(folder / "ORACLE_OF_eval.npz", key) for key in ("G", "A_S")]
    psi = part.sum() / g.sum()
    np.testing.assert_allclose(psi, r["psi_orc"]["point"], atol=1e-12)
    print(f"\nOracle feasibility only: signed share={psi:.6f} over {len(g)} pairs.")
    print(f"A_S > G: {(part > g).sum()} pairs. A_S < 0: {(part < 0).sum()} pairs.")
    print("These pairwise comparisons do not imply that the aggregate lies outside [0,1].")
    print(f"Z010 at N=32768: MDE upper={r['proxy']['Z010']['32768']['mde_upper']:.9f}, "
          f"target={0.03 * g.mean():.9f}. Share outcome: {r['gates']['OF-4']}.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive_root", type=Path)
    checks = {"pairs": pairs, "readout": readout, "oracle": oracle}
    parser.add_argument("--only", choices=checks)
    args = parser.parse_args()
    for name, check in checks.items():
        if args.only is None or args.only == name:
            check(args.archive_root)
