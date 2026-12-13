"""HWBM NUM-CERT (design D section 8 gate table, section 14): the numerical error bound epsilon_j of
every statistic, computed by J-B1 on deterministic synthetic references and written to the store.

Method (perturbation certificate). For each reference scenario (planted moment / angle / confound /
harmonic models on the real 12 x 12 cylinder kernel, the synthetic dry environment) the full
statistic pipeline (carrier moment, ridge selection and fit, eta Newton, projections, I-projection,
LN closed form, probability differences, every Theta scalar; the intervention rows too) runs twice:
on the reference inputs and on inputs perturbed at RHO relative size (model activations, and the
oracle kernel T and emission E re-normalised). epsilon_j = SAFETY * max over scenarios, models and
perturbation seeds of |theta_j' - theta_j|, floored at EPS_FLOOR. A statistic whose perturbed value
is not finite in every scenario is left out of the table: `eps_for` then fails closed
(INCONCLUSIVE/NUMERICAL, that family only). The oracle-phase statistics (stage O) are certified the
same way on the oracle rows. Keys are the bare statistic names. Values are never invented.
"""

from __future__ import annotations  # noqa: I001

import hwbm_config as cfg  # first: the sys.path convention

# isort: split
import hwbm_estimands as est
import hwbm_intervention as iv
import hwbm_known as known
import hwbm_placebo as pl
import hwbm_stage_o as so
import hwbm_support as sup
import numpy as np

SCHEMA = "hwbm-num-cert-v1"
RHO = 1e-12  # relative perturbation of the inputs (about 4,500 double ulps)
SAFETY = 10.0
EPS_FLOOR = 1e-13
SCENARIOS = (1, 2, 3, 4)  # hwbm_dry codes: moment, angle, confound, harmonic
SEEDS = (1,)
N_ROWS = {"cal": 1200, "test": 1200, "oracle": 800, "B": 20}


class _NullLog:
    def add(self, *a, **k):
        return None


def _renorm(m, rho, rng):
    m = m * (1.0 + rho * rng.standard_normal(m.shape))
    return m / m.sum(axis=1, keepdims=True)


def _perturbed(env, seed):
    """env with the oracle kernel (T, E) and the model activations perturbed by RHO."""
    rng = np.random.default_rng([cfg.MASTERS["dry"], seed])
    proc = env["proc"](env["worlds"][0])
    proc2 = dict(proc, T=_renorm(proc["T"], RHO, rng), E=_renorm(proc["E"], RHO, rng))
    rows = env["model_rows"]

    def model_rows(tag, k, role, canon):
        md = dict(rows(tag, k, role, canon))
        md["a"] = md["a"] * (1.0 + RHO * rng.standard_normal(md["a"].shape))
        return md

    return dict(env, proc=lambda tag: proc2, model_rows=model_rows, _T0=proc["T"])


def _theta_model(env, model_sets, k):
    """The E2 statistic computation of one model on the env (test = n_test fresh rows)."""
    tag, B = env["worlds"][0], N_ROWS["B"]
    p, key = env["proc"](tag), cfg.world_key(tag)
    roles = (("cal", N_ROWS["cal"]), ("test", N_ROWS["test"]))
    sets, carrier, head = model_sets(env, tag, k, roles)
    cal, tst = sets["cal"], sets["test"]
    fit = sup.fit_support(cal["a"], cal["canon"][:, 31])
    ref = iv.oracle_reference(tst["orc"]["b32"], p["T"], p["E"], 1 + cfg.DOSE, 1 - cfg.DOSE)
    frames = pl.placebo_frames(carrier.B1, cfg.MASTERS["placebo"], key, str(k))
    ir = sup.intervention_rows(tst["a"], carrier, tst["c"], tst["canon"][:, 31], ref, tst["kappa"],
                               frames, lambda rep: env["logits"](tag, k, rep), head, fit)
    rng = np.random.default_rng(cfg.MASTERS["dry"])
    return known.run_pipeline(cal, tst, rng, B, interv=ir["interv"])["theta"]


def _theta_oracle(env):
    tag, n = env["worlds"][0], N_ROWS["oracle"]
    if "_T0" in env:  # O-1 (eigenfunction residual <= 1e-12) needs the exact kernel: perturb E only
        p0 = dict(env["proc"](tag), T=env["_T0"])
        env = dict(env, proc=lambda t: p0)
    per = {tag: so.o_world(dict(env, identity=lambda t: True), tag, n, _NullLog())}
    return so.theta_o(per, tag, np.arange(n))


def compute(model_sets) -> dict:
    """The NUM-CERT table (JSON-able). `model_sets` is hwbm_jobs._model_sets."""
    import hwbm_dry

    worst = {n: 0.0 for n in (*est.STAT_ORDER, *so.O_NAMES)}
    bad = {n: False for n in worst}
    for s in SCENARIOS:
        env = dict(hwbm_dry.dry_env(s), n_oracle=N_ROWS["oracle"])
        pairs = [(_theta_model(env, model_sets, k), lambda e, kk=k: _theta_model(e, model_sets, kk))
                 for k in env["models"][env["worlds"][0]]]
        pairs.append((_theta_oracle(env), _theta_oracle))
        names = (est.STAT_ORDER, est.STAT_ORDER, so.O_NAMES)
        for seed in SEEDS:
            env2 = _perturbed(env, seed)
            for (ref, fn), nm in zip(pairs, names):
                got = np.asarray(fn(env2), dtype=np.float64)
                for i, n in enumerate(nm):
                    d = abs(got[i] - ref[i])
                    if np.isfinite(ref[i]) and not np.isfinite(d):
                        bad[n] = True
                    elif np.isfinite(d):
                        worst[n] = max(worst[n], float(d))
    eps = {n: max(SAFETY * w, EPS_FLOOR) for n, w in worst.items() if not bad[n]}
    omitted = sorted(n for n, b in bad.items() if b)
    return {"schema": SCHEMA, "eps": eps, "omitted_nonfinite": omitted,
            "method": "perturbation certificate (module docstring)", "rho": RHO, "safety": SAFETY,
            "eps_floor": EPS_FLOOR, "scenarios": list(SCENARIOS), "seeds": list(SEEDS),
            "rows": N_ROWS}
