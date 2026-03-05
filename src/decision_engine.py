from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, Any, Tuple
import math


@dataclass
class VariableStats:
    latest: float
    avg: float
    delta_pp: float  # latest - avg (percentage points)


@dataclass
class EngineConfig:
    window_months: int = 24
    # thresholds in percentage points (pp)
    u_inf: float = 1.0
    u_rate: float = 1.0
    u_shf: float = 2.0
    # weights for score
    w_inf: float = 0.35
    w_rate: float = 0.45
    w_shf: float = 0.20
    # scenario shocks (pp)
    stress_rate_pp: float = 1.00
    stress_inf_pp: float = 0.50
    stress_shf_pp: float = 1.00
    relief_rate_pp: float = -0.50
    relief_inf_pp: float = -0.25
    relief_shf_pp: float = -0.50


def _clip(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def compute_variable_stats(series: list[float]) -> VariableStats:
    if not series:
        raise ValueError("Serie vacía.")
    latest = float(series[-1])
    avg = float(sum(series) / len(series))
    delta = latest - avg
    return VariableStats(latest=latest, avg=avg, delta_pp=delta)


def status_by_rules(inf_delta: float, rate_delta: float, shf_delta: float, cfg: EngineConfig) -> str:
    # Core rule set (transparent)
    if (inf_delta >= cfg.u_inf and rate_delta >= cfg.u_rate) or (rate_delta >= 2 * cfg.u_rate):
        return "ROJO"
    if (inf_delta >= cfg.u_inf) or (rate_delta >= cfg.u_rate) or (shf_delta >= cfg.u_shf):
        return "AMARILLO"
    return "VERDE"


def score_weighted(inf_delta: float, rate_delta: float, shf_delta: float, cfg: EngineConfig) -> float:
    # Normalize deltas by thresholds into [0, 2]
    s_inf = _clip(inf_delta / cfg.u_inf, 0.0, 2.0)
    s_rate = _clip(rate_delta / cfg.u_rate, 0.0, 2.0)
    s_shf = _clip(shf_delta / cfg.u_shf, 0.0, 2.0)

    weighted = (cfg.w_inf * s_inf) + (cfg.w_rate * s_rate) + (cfg.w_shf * s_shf)
    score = 50.0 + 25.0 * weighted
    return _clip(score, 0.0, 100.0)


def status_by_score(score: float) -> str:
    if score <= 55:
        return "VERDE"
    if score <= 70:
        return "AMARILLO"
    return "ROJO"


def compute_decision(inf: VariableStats, rate: VariableStats, shf: VariableStats, cfg: EngineConfig) -> Dict[str, Any]:
    status_rules = status_by_rules(inf.delta_pp, rate.delta_pp, shf.delta_pp, cfg)
    score = score_weighted(inf.delta_pp, rate.delta_pp, shf.delta_pp, cfg)
    status_score = status_by_score(score)

    review_flag = (status_rules != status_score)

    return {
        "status_rules": status_rules,
        "score": round(score, 2),
        "status_score": status_score,
        "needs_human_review": review_flag,
    }


def apply_scenario(inf: VariableStats, rate: VariableStats, shf: VariableStats, inf_pp: float, rate_pp: float, shf_pp: float) -> Tuple[VariableStats, VariableStats, VariableStats]:
    # Apply shocks to latest only; avg stays as historical baseline.
    inf_s = VariableStats(latest=inf.latest + inf_pp, avg=inf.avg, delta_pp=(inf.latest + inf_pp) - inf.avg)
    rate_s = VariableStats(latest=rate.latest + rate_pp, avg=rate.avg, delta_pp=(rate.latest + rate_pp) - rate.avg)
    shf_s = VariableStats(latest=shf.latest + shf_pp, avg=shf.avg, delta_pp=(shf.latest + shf_pp) - shf.avg)
    return inf_s, rate_s, shf_s


def build_engine_payload(
    stats: Dict[str, VariableStats],
    cfg: EngineConfig,
    date_latest: str,
) -> Dict[str, Any]:
    inf, rate, shf = stats["inflation"], stats["rate"], stats["shf"]

    base = compute_decision(inf, rate, shf, cfg)

    # Stress
    inf_st, rate_st, shf_st = apply_scenario(
        inf, rate, shf,
        inf_pp=cfg.stress_inf_pp,
        rate_pp=cfg.stress_rate_pp,
        shf_pp=cfg.stress_shf_pp,
    )
    stress = compute_decision(inf_st, rate_st, shf_st, cfg)

    # Relief
    inf_rl, rate_rl, shf_rl = apply_scenario(
        inf, rate, shf,
        inf_pp=cfg.relief_inf_pp,
        rate_pp=cfg.relief_rate_pp,
        shf_pp=cfg.relief_shf_pp,
    )
    relief = compute_decision(inf_rl, rate_rl, shf_rl, cfg)

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "window_months": cfg.window_months,
        "latest_date": date_latest,
        "thresholds_pp": {"u_inf": cfg.u_inf, "u_rate": cfg.u_rate, "u_shf": cfg.u_shf},
        "weights": {"w_inf": cfg.w_inf, "w_rate": cfg.w_rate, "w_shf": cfg.w_shf},
        "variables": {
            "inflation": asdict(inf),
            "banxico_rate": asdict(rate),
            "shf_hpi": asdict(shf),
        },
        "decisions": {
            "base": base,
            "stress": {**stress, "shocks_pp": {"inflation": cfg.stress_inf_pp, "rate": cfg.stress_rate_pp, "shf": cfg.stress_shf_pp}},
            "relief": {**relief, "shocks_pp": {"inflation": cfg.relief_inf_pp, "rate": cfg.relief_rate_pp, "shf": cfg.relief_shf_pp}},
        },
    }