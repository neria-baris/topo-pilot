"""Post hoc suffix profile on previously scored final HWSD models.

Run alongside history_audit.py, with NumPy installed:
    python memory_profile.py PATH_TO_PROJECT_PARENT > memory_profile.csv
The local hwsd-store is required. Uses only published endpoint summaries and
their scored arrays. This script never loads checkpoints or reruns the models.

For each K, the observable endpoint is u dot (m_32 - m_K). The lower and upper
means assign minus or plus the residual norm on rows missing a usable phase.
The SE is the descriptive sample SE of the lower score over 3,072 histories;
it is neither simultaneous nor an SE across training seeds. The centered
version subtracts unit(m_K) dot (m_32 - m_K), which is zero in expectation.
The prediction metric uses a distinct set of 4,096 histories. It reports mean
KL(q_32 || q_K) in nats, and the stored models' mean KL(q_32 || p_model).
This analysis revisits unblinded data and multiple K values.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

from history_audit import PHASE, TOKEN, dot, filter_suffix, histories, law, read_json, se, unit
import numpy as np


WINDOWS = (4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 20, 24)
FIELDS = ("metric", "source", "n", "K", "supported", "mean_lower", "mean_upper",
          "se_lower", "mean_lower_centered", "se_lower_centered")


def run(root: Path):
    base = root / "hwsd-store/stages"
    report = read_json(base / "SUMMARY/REPORT.json")
    finals = [c for c in report["per_checkpoint"] if c["step"] == 5000]
    if report["outcome"] != "HWSD_REPORT" or len(finals) != 3:
        raise ValueError("Expected three scored final models")
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()

    h = histories(base / "S3/HIST_test_b0.npz")
    t, e = law(1.75, 0.2)
    m = {k: filter_suffix(h, k, t, e) @ PHASE for k in (*WINDOWS, 32)}

    def phase_row(label, k, u, supported):
        r = m[32] - m[k]
        x = dot(u, r)
        lower = np.where(supported, x, -np.abs(r))
        upper = np.where(supported, x, np.abs(r))
        centered = lower - dot(unit(m[k]), r)
        writer.writerow(dict(metric="DeltaK", source=label, n=len(h), K=k,
                             supported=int(supported.sum()), mean_lower=lower.mean(),
                             mean_upper=upper.mean(), se_lower=se(lower),
                             mean_lower_centered=centered.mean(),
                             se_lower_centered=se(centered)))
        return lower, upper

    for c in finals:
        key = str(c["master"])
        with np.load(base / "SCORE" / key / "s5000/ARRAYS.npz", allow_pickle=False) as a:
            phase = np.exp(1j * a["phi"])
            supported = a["supported"].astype(bool)
            for k in WINDOWS:
                lower, upper = phase_row(key, k, phase, supported)
                if k == 4:
                    np.testing.assert_allclose(lower, a["X_minus"], rtol=0, atol=1e-12)
                    np.testing.assert_allclose(upper, a["X_plus"], rtol=0, atol=1e-12)
                    np.testing.assert_allclose([lower.mean(), upper.mean()],
                                               [c["point_minus"], c["point_plus"]],
                                               rtol=0, atol=1e-12)

    controls = {
        "Bayes_full_phase": unit(m[32]),
        "Bayes_8_phase": unit(m[8]),
        "unordered_8": unit(TOKEN[h[:, -8:]].sum(axis=1)),
    }
    for label, phase in controls.items():
        for k in WINDOWS:
            phase_row(label, k, phase, np.ones(len(h), dtype=bool))

    hg = histories(base / "S3/HIST_lgate_b0.npz")

    def q(k):
        return filter_suffix(hg, k, t, e) @ t @ e

    full = q(32)
    with np.load(base / "S4/LGATE_Q.npz", allow_pickle=False) as a:
        np.testing.assert_allclose(full, a["q32"], atol=1e-12, rtol=0)
        np.testing.assert_allclose(q(4), a["q4"], atol=1e-12, rtol=0)
    for k in WINDOWS:
        kl = (full * np.log(full / q(k))).sum(axis=1)
        writer.writerow(dict(metric="regret_nats", source="Bayes_suffix", n=len(hg), K=k,
                             mean_lower=kl.mean(), mean_upper=kl.mean(), se_lower=se(kl)))
        if k == 4:
            for c in finals:
                np.testing.assert_allclose(kl.mean() - c["regret"], c["B2_z"]["d_mean"],
                                           atol=1e-12, rtol=0)
    for c in finals:
        writer.writerow(dict(metric="regret_nats", source="reported_" + str(c["master"]),
                             n=len(hg), mean_lower=c["regret"], mean_upper=c["regret"],
                             se_lower=c["regret_se"]))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
