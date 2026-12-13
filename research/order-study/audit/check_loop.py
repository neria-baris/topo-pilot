"""Check the link between the GF(47) angle and GF(2) persistence on E4 cylinder O.

Supply the checkout with local artifacts as the first argument. Keep the
companion e4_output_check.py alongside this file. Needs ripser, scipy, numpy.
Closed panels only. No training, new histories, intervention or store writes.
"""
import os
import sys
import csv
import json
from pathlib import Path
for var in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[var] = "2"
import numpy as np
from scipy.spatial.distance import cdist
from ripser import ripser
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e4_output_check import load, agreement, ph


def verify(points, target):
    D = cdist(points.astype(float), points.astype(float))
    p = ripser(D, distance_matrix=True, maxdim=1, coeff=47, do_cocycles=True)
    dgm = p["dgms"][1]
    top = int(np.argmax(dgm[:, 1] - dgm[:, 0]))
    birth, death = dgm[top].astype(float)
    coc = p["cocycles"][1][top]
    r = (birth + death)/2
    p2 = ripser(D, distance_matrix=True, maxdim=1, coeff=2, do_cocycles=True)
    d2 = p2["dgms"][1]
    lead = int(np.argmax(d2[:, 1] - d2[:, 0]))
    b2, d2top = d2[lead]
    beta2 = int(np.sum((d2[:, 0] <= r) & (d2[:, 1] > r)))
    # No edge changes its membership due to Ripser's single precision input.
    assert np.array_equal(D <= r, D.astype(np.float32).astype(float) <= r)
    adj = D <= r
    np.fill_diagonal(adj, False)
    alpha = np.zeros(D.shape, dtype=np.int32)
    for i, j, v in coc.astype(int):
        if adj[i, j]:
            alpha[i, j] = v if v <= 23 else v - 47
            alpha[j, i] = -alpha[i, j]
    # Any triangle with nonzero coboundary must contain a nonzero edge.
    max_defect = 0
    for i, j in zip(*np.nonzero(np.triu(alpha, k=1))):
        k = np.flatnonzero(adj[i] & adj[j])
        if k.size:
            defect = alpha[i,j] + alpha[j,k] + alpha[k,i]
            max_defect = max(max_defect, int(np.max(abs(defect))))
    # Trivial mod 2 iff vertex potentials exist on every component.
    v = np.full(len(D), -1, int)
    nontrivial = 0
    components = 0
    for root in range(len(D)):
        if v[root] != -1:
            continue
        components += 1
        v[root] = 0
        stack = [root]
        while stack:
            i = stack.pop()
            j = np.flatnonzero(adj[i])
            target_parity = (v[i] + alpha[i,j]) % 2
            if np.any((v[j] >= 0) & (v[j] != target_parity)):
                nontrivial = 1
            new = v[j] == -1
            v[j[new]] = target_parity[new]
            stack.extend(j[new])
    lap = np.diag(adj.sum(1)) - adj.astype(float)
    f = np.linalg.lstsq(lap, -alpha.sum(1), rcond=None)[0]
    a = agreement(np.exp(2j*np.pi*f), target)
    unique_at_r = int(max_defect == 0 and nontrivial and beta2 == 1 and b2 <= r < d2top)
    # Direct comparison with the actual leading mod-two representative.
    # The two classes coincide iff the difference is a coboundary. Find
    # a vertex potential over GF(2) on a forest and check every edge.
    delta = alpha.copy()
    for i, j, value in p2["cocycles"][1][lead].astype(int):
        if adj[i,j]:
            delta[i,j] -= value
            delta[j,i] += value
    potential = np.full(len(D), -1, int)
    for root in range(len(D)):
        if potential[root] >= 0:
            continue
        potential[root] = 0
        queue = [root]
        while queue:
            i = queue.pop()
            j = np.flatnonzero(adj[i] & (potential < 0))
            potential[j] = (potential[i] + delta[i,j]) % 2
            queue.extend(j)
    mismatch = (delta - (potential[None,:]-potential[:,None])) % 2
    same = int(not np.any(mismatch[adj]) and nontrivial and max_defect == 0)
    return [birth, death, b2, d2top, beta2, components, max_defect, nontrivial, unique_at_r, same, a]


def run(root):
    prop = root / "docs/proposals"
    lines = (prop/"CIRCULAR_BASELINE_AUDIT_PROTOCOL.md").read_text(encoding="utf8").splitlines()
    with (prop/"CIRCULAR_AUDIT_OUTPUTS/panels.csv").open(encoding="utf8") as f:
        refs = {(r["seed"], int(r["panel"])):float(r["agreement"]) for r in csv.DictReader(f)
                if r["representation"] == "model"}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["seed","panel","b47","d47","b2","d2","betti1_mod2_at_r","components",
                  "max_integer_triangle_defect","parity_inconsistent","unique_at_r","same_mod2_class","A","A_error"])
    for line in lines[21:24]:
        seed, aid, _, sid, _, hid, _, _ = [x.strip() for x in line.strip("| ").split("|")]
        a = load(root, "ActivationSet", aid, ["A","history_id"])
        hist = load(root, "HistoryIndex", hid, ["panel","sequence_id","history_id"])
        assert np.array_equal(a["history_id"], hist["history_id"])
        side = load(root, "EvalSidecar", sid, ["sequence_id","z"])
        order = {i:j for j,i in enumerate(side["sequence_id"])}
        target = ph(side["z"][[order[i] for i in hist["sequence_id"]],31]//12)
        meta = json.loads((root/"artifacts/ActivationSet"/aid/"extra.json").read_text())
        site = meta["hooks"].index("resid_post_3")
        for panel in range(1,9):
            ix = hist["panel"] == panel
            assert ix.sum() == 512
            record = verify(a["A"][ix,site], target[ix])
            out.writerow([seed,panel,*record,abs(record[-1]-refs[seed,panel])])
            sys.stdout.flush()


if __name__ == "__main__":
    run(Path(sys.argv[1]))
