"""Paired base-history inference for the slow-walk permutation experiment."""

from math import sqrt
from statistics import NormalDist

import numpy as np


ROWS = 2048
BOOTSTRAP_REPS = 20_000
BOOTSTRAP_SEED = 2026121301
PRIMARY_TAIL = 0.05 / 3
_BATCH = 128
_FIELDS = (
    "e", "d", "I", "G", "G_removed", "direct_gain", "model_energy",
    "cross", "d_T08", "d_T125",
)
_SECONDARY = (
    "G", "I", "G_removed", "direct_gain", "G_minus_G_removed", "KL_gap",
)
_TEMPERATURES = {"0.8": "d_T08", "1.25": "d_T125"}


def _validate(data):
    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a nonempty dictionary of model scores.")

    first = None
    for model_id, scores in data.items():
        if not isinstance(model_id, str) or not model_id:
            raise ValueError("Model identifiers must be nonempty strings.")
        if not isinstance(scores, dict) or set(scores) != set(_FIELDS):
            raise ValueError(f"{model_id}: unexpected score fields.")
        for name in _FIELDS:
            values = scores[name]
            if (
                not isinstance(values, np.ndarray)
                or values.dtype != np.float64
                or values.ndim != 1
                or values.size < 2
                or not np.all(np.isfinite(values))
            ):
                raise ValueError(f"{model_id}: {name} must be a finite float64 row vector.")
            if values.shape != scores["e"].shape:
                raise ValueError(f"{model_id}: score row counts differ.")
        if np.any(scores["e"] < 0) or np.any(scores["model_energy"] < 0):
            raise ValueError(f"{model_id}: energy cannot be negative.")
        if first is None:
            first = scores
        elif any(not np.array_equal(scores[name], first[name]) for name in ("e", "I")):
            raise ValueError("Models must use the same oracle rows in the same order.")
    return first["e"], first["I"]


def _ratio(numerator, denominator):
    result = np.full_like(numerator, np.nan, dtype=np.float64)
    return np.divide(numerator, denominator, out=result, where=denominator > 0)


def _number(value):
    return None if np.isnan(value) else float(value)


def _ci95(samples):
    if np.any(np.isnan(samples)):
        return None
    return np.quantile(samples, [0.025, 0.975], method="linear").tolist()


def _effect(d, e, draws_d, draws_e):
    return {
        "mean_d": _number(d),
        "mean_d_ci95": _ci95(draws_d),
        "S": _number(_ratio(d, e)),
        "S_ci95": _ci95(_ratio(draws_d, draws_e)),
    }


def _residual(e, model_energy, cross, draws_e, draws_model_energy, draws_cross):
    rms_model = np.sqrt(model_energy)
    rms_oracle = np.sqrt(e)
    draws_rms_model = np.sqrt(draws_model_energy)
    draws_rms_oracle = np.sqrt(draws_e)
    return {
        "model_energy": float(model_energy),
        "model_energy_ci95": _ci95(draws_model_energy),
        "model_rms": float(rms_model),
        "model_rms_ci95": _ci95(draws_rms_model),
        "relative_rms": _number(_ratio(rms_model, rms_oracle)),
        "relative_rms_ci95": _ci95(_ratio(draws_rms_model, draws_rms_oracle)),
        "cross": float(cross),
        "cross_ci95": _ci95(draws_cross),
        "cosine_alignment": _number(_ratio(cross, rms_oracle * rms_model)),
        "cosine_alignment_ci95": _ci95(
            _ratio(draws_cross, draws_rms_oracle * draws_rms_model)
        ),
    }


def _bootstrap(rows, e, information, retained, reps, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    n = e.size
    oracle_draws = {name: np.empty(reps) for name in ("e", "I", "trimmed_e")}
    model_draws = {
        model_id: {name: np.empty(reps) for name in (*scores, "trimmed_d")}
        for model_id, scores in rows.items()
    }
    for start in range(0, reps, _BATCH):
        stop = min(start + _BATCH, reps)
        batch = slice(start, stop)
        indices = rng.integers(0, n, size=(stop - start, n), dtype=np.int64)
        kept = retained[indices]
        kept_count = kept.sum(axis=1)
        sampled_e = e[indices]
        oracle_draws["e"][batch] = sampled_e.mean(axis=1)
        oracle_draws["I"][batch] = information[indices].mean(axis=1)
        oracle_draws["trimmed_e"][batch] = _ratio(
            sampled_e.sum(axis=1, where=kept), kept_count
        )
        for model_id, scores in rows.items():
            draws = model_draws[model_id]
            for name, values in scores.items():
                sampled = values[indices]
                draws[name][batch] = sampled.mean(axis=1)
                if name == "d":
                    draws["trimmed_d"][batch] = _ratio(
                        sampled.sum(axis=1, where=kept), kept_count
                    )
    return oracle_draws, model_draws


def analyze(data, reps=BOOTSTRAP_REPS, seed=BOOTSTRAP_SEED):
    """Estimate test outcomes and percentile intervals from paired history vectors.

    Each model entry contains the fields in _FIELDS in the shared row order.
    Model energy and cross are the mean squared residual and the real
    oracle-model inner product over orders. Direct gain is the original
    minus ablated expected horizontal log score.

    The production run uses the default resampling parameters and 2,048 rows.
    The same index draw serves all fits and all statistics. The sensitivity
    retains the original energy-based exclusion in each full-sample draw.
    JSON null denotes an undefined ratio or an interval with undefined draws.
    """
    e, information = _validate(data)
    if (
        isinstance(reps, bool)
        or not isinstance(reps, (int, np.integer))
        or reps < 1
    ):
        raise ValueError("Bootstrap repetitions must be a positive integer.")
    if (
        isinstance(seed, bool)
        or not isinstance(seed, (int, np.integer))
        or seed < 0
    ):
        raise ValueError("The bootstrap seed must be a nonnegative integer.")
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        return _analyze(data, e, information, int(reps), int(seed))


def _analyze(data, e, information, reps, seed):
    n = e.size
    excluded_count = (n + 99) // 100
    excluded = np.argsort(-e, kind="stable")[:excluded_count]
    retained = np.ones(n, dtype=bool)
    retained[excluded] = False
    mean_e = e.mean()
    trimmed_e = e[retained].mean()

    rows = {}
    for model_id, scores in data.items():
        rows[model_id] = {
            name: scores[name] for name in _FIELDS if name not in ("e", "I")
        }
        rows[model_id]["G_minus_G_removed"] = scores["G"] - scores["G_removed"]
        rows[model_id]["KL_gap"] = information - scores["G"]

    oracle_draws, model_draws = _bootstrap(rows, e, information, retained, reps, seed)
    models = {}
    for model_id, scores in rows.items():
        draws = model_draws[model_id]
        means = {name: values.mean() for name, values in scores.items()}
        means["I"] = information.mean()
        draws["I"] = oracle_draws["I"]
        result = _effect(means["d"], mean_e, draws["d"], oracle_draws["e"])
        result["lower_d"], result["upper_d"] = np.quantile(
            draws["d"], [PRIMARY_TAIL, 1 - PRIMARY_TAIL], method="linear"
        ).tolist()
        for name in _SECONDARY:
            result[name] = float(means[name])
            result[f"{name}_ci95"] = _ci95(draws[name])
        result["residual"] = _residual(
            mean_e, means["model_energy"], means["cross"],
            oracle_draws["e"], draws["model_energy"], draws["cross"],
        )
        result["temperature"] = {
            temperature: _effect(means[name], mean_e, draws[name], oracle_draws["e"])
            for temperature, name in _TEMPERATURES.items()
        }
        result["top1pct"] = _effect(
            scores["d"][retained].mean(), trimmed_e, draws["trimmed_d"],
            oracle_draws["trimmed_e"],
        )
        models[model_id] = result

    energy_probabilities = [0, 0.25, 0.5, 0.75, 0.95, 0.99, 1]
    supported = all(result["lower_d"] > 0 for result in models.values())
    return {
        "verdict": "supported" if supported else "inconclusive",
        "n": n,
        "uncertainty": {
            "method": "paired percentile bootstrap over base histories",
            "reps": reps,
            "seed": seed,
            "bit_generator": "PCG64",
            "quantile_method": "linear",
            "primary_lower_probability": PRIMARY_TAIL,
            "descriptive_upper_probability": 1 - PRIMARY_TAIL,
            "ci95_probabilities": [0.025, 0.975],
            "undefined_intervals": "null when any draw has an undefined statistic",
        },
        "oracle_energy": {
            "mean_e": float(mean_e),
            "mean_e_ci95": _ci95(oracle_draws["e"]),
            "rms": float(np.sqrt(mean_e)),
            "quantile_probabilities": energy_probabilities,
            "quantiles": np.quantile(e, energy_probabilities, method="linear").tolist(),
            "top1pct_share": _number(_ratio(e[excluded].sum(), e.sum())),
        },
        "top1pct": {
            "excluded_count": excluded_count,
            "excluded_row_indices": excluded.tolist(),
            "retained_n": n - excluded_count,
            "retained_mean_e": float(trimmed_e),
        },
        "models": models,
    }


def pilot(data):
    """Project precision at fixed N using the separate pilot's base rows."""
    e, _ = _validate(data)
    normal = NormalDist()
    multiplier = normal.inv_cdf(1 - PRIMARY_TAIL) + normal.inv_cdf(0.8)
    models = {}
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        mean_e = e.mean()
        for model_id, scores in data.items():
            se = scores["d"].std(ddof=1) / sqrt(ROWS)
            models[model_id] = {
                "projected_se_d_at_2048": float(se),
                "normalized_mde_80pct": _number(_ratio(multiplier * se, mean_e)),
            }
    return {
        "n": e.size,
        "target_n": ROWS,
        "mean_e": float(mean_e),
        "one_sided_alpha": PRIMARY_TAIL,
        "nominal_power": 0.8,
        "method": "normal approximation with sample variance and mean oracle energy from pilot",
        "power_uncertainty": "Illustrative per-fit approximation using noisy pilot estimates. "
        "Joint power to meet the criterion in all three fits is unknown.",
        "models": models,
    }
