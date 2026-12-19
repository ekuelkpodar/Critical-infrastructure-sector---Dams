"""Synthetic, educational resilience models.

Every model here runs on fictional, abstract quantities. Nothing references a real dam, reservoir, river,
utility, location or network, and no model searches for "best" things to disrupt or explores how to cause a
failure: storms and interruptions are exogenous random events, and the only levers offered to the user are
defensive (flood storage, outlet capacity, forecasting, sediment management, maintenance, redundancy,
inspection staffing and mutual aid).
"""
from __future__ import annotations

from typing import Any

import networkx as nx
import numpy as np
import simpy
from pydantic import BaseModel, Field


def _band(a: np.ndarray) -> dict[str, list[float]]:
    """Percentile band across runs (axis 0) for each time step."""
    p5, p50, p95 = np.percentile(a, [5, 50, 95], axis=0)
    return {"p5": np.round(p5, 2).tolist(), "p50": np.round(p50, 2).tolist(), "p95": np.round(p95, 2).tolist(),
            "mean": np.round(a.mean(axis=0), 2).tolist()}


def _stat(a: np.ndarray, digits: int = 3) -> dict[str, float]:
    return {"mean": round(float(a.mean()), digits), "p5": round(float(np.percentile(a, 5)), digits),
            "p95": round(float(np.percentile(a, 95)), digits)}


# --------------------------------------------------------------------------- 1. Monte Carlo reservoir flood operations
class ReservoirFloodParams(BaseModel):
    horizon_days: int = Field(60, ge=20, le=180, title="Horizon (days)")
    runs: int = Field(400, ge=50, le=2000, title="Monte Carlo runs")
    storm_size: float = Field(35, ge=5, le=120, title="Typical storm runoff volume (units; total storage = 100)")
    storm_variability: float = Field(0.5, ge=0, le=1.5, title="Storm variability (lognormal sigma)")
    flood_pool_share: float = Field(0.35, ge=0.05, le=0.8, title="Flood-control pool (share of total storage)")
    starting_level: float = Field(0.9, ge=0, le=1, title="Starting level within the conservation pool (0-1)")
    outlet_capacity: float = Field(1.0, ge=0.2, le=3, title="Outlet release capacity (multiple of channel capacity)")
    forecast_lead_days: float = Field(0, ge=0, le=7, title="Forecast lead time used for pre-releases (days)")
    pre_release_share: float = Field(0.0, ge=0, le=1, title="Pre-release policy (share of forecast volume released early)")


def reservoir_flood(p: ReservoirFloodParams, seed: int) -> dict[str, Any]:
    """A fictional multipurpose reservoir receives one random storm per run.

    Units are abstract: total storage = 100, the downstream channel safely carries 1 unit per day, base inflow
    is 0.5 units per day. Operators release up to channel capacity while the reservoir is in its flood pool and
    use the outlet's extra capacity only when the flood pool is nearly full. The levers are defensive operating
    choices (flood pool size, outlet capacity, forecasting and pre-release). No real dam is represented.
    """
    rng = np.random.default_rng(seed)
    n, T = p.runs, p.horizon_days
    total, channel, base_in = 100.0, 1.0, 0.5
    flood_pool = total * p.flood_pool_share
    conservation = total - flood_pool
    storage = np.full(n, conservation * p.starting_level)
    sigma = p.storm_variability
    volume = p.storm_size * rng.lognormal(-sigma**2 / 2, sigma, size=n) if sigma > 0 else np.full(n, float(p.storm_size))
    start = rng.integers(5, max(6, T // 3), size=n)
    length = rng.integers(3, 9, size=n)  # storm runoff spread over 3-8 days (triangular hydrograph)
    max_out = channel * p.outlet_capacity
    s_hist, o_hist, i_hist = np.empty((n, T)), np.empty((n, T)), np.empty((n, T))
    exceed = np.zeros(n, dtype=bool)
    top = np.zeros(n, dtype=bool)
    peak_in, peak_out = np.zeros(n), np.zeros(n)
    for t in range(T):
        since = t - start
        on = (since >= 0) & (since < length)
        mid = length / 2.0
        shape = np.where(on, np.where(since < mid, (since + 1) / mid, (length - since) / mid), 0.0)
        storm_in = np.where(on, volume * shape / np.maximum(1e-9, (length / 2.0 + 0.5)), 0.0)
        inflow = base_in + storm_in
        # Pre-release: with a forecast, release part of the coming storm volume ahead of its arrival (within channel capacity).
        warned = (since < 0) & (since >= -p.forecast_lead_days) if p.forecast_lead_days > 0 else np.zeros(n, dtype=bool)
        pre = np.where(warned & (storage > 0), np.minimum(channel, p.pre_release_share * volume / max(1.0, p.forecast_lead_days)), 0.0)
        in_flood = storage + inflow > conservation
        normal = np.where(in_flood, np.minimum(channel, storage + inflow - conservation + base_in), base_in)
        release = np.maximum(normal, pre)
        # Near the top of the flood pool, use the full outlet capacity to protect the dam.
        nearly_full = storage + inflow - release > conservation + 0.9 * flood_pool
        release = np.where(nearly_full, np.maximum(release, max_out), release)
        release = np.minimum(release, storage + inflow)
        storage = storage + inflow - release
        over = storage > total
        top |= over
        spill = np.where(over, storage - total, 0.0)  # auxiliary spillway flow above the top of the flood pool
        storage = np.minimum(storage, total)
        outflow = release + spill
        exceed |= outflow > channel + 1e-9
        peak_in, peak_out = np.maximum(peak_in, inflow), np.maximum(peak_out, outflow)
        s_hist[:, t], o_hist[:, t], i_hist[:, t] = storage, outflow, inflow
    attenuation = 1 - peak_out / np.maximum(peak_in, 1e-9)
    within = 1 - exceed.mean()
    return {
        "time": list(range(T)), "time_label": "Day",
        "series": {"storage": _band(s_hist), "outflow": _band(o_hist), "inflow": _band(i_hist)},
        "summary": {
            "probability_releases_within_channel_capacity": round(float(within), 3),
            "probability_flood_pool_filled": round(float(top.mean()), 3),
            "peak_flow_attenuation": _stat(attenuation, 3),
            "peak_inflow": _stat(peak_in, 2), "peak_outflow": _stat(peak_out, 2),
        },
        "headline": {"label": "Runs in which releases stayed within downstream channel capacity", "value": round(float(within) * 100, 1), "unit": "%"},
        "units": "abstract units (total storage = 100; channel capacity = 1 per day)",
    }


# --------------------------------------------------------------------------- 2. System dynamics: sedimentation and maintenance
class SedimentMaintenanceParams(BaseModel):
    horizon_years: int = Field(60, ge=10, le=150, title="Horizon (years)")
    sediment_inflow_pct: float = Field(0.4, ge=0, le=3, title="Sediment inflow (% of original storage per year)")
    trap_efficiency: float = Field(0.9, ge=0.1, le=1, title="Share of incoming sediment trapped")
    sediment_management: float = Field(0.0, ge=0, le=0.8, title="Sediment management (share bypassed, flushed or removed)")
    watershed_conservation: float = Field(0.0, ge=0, le=0.6, title="Watershed conservation (reduction in sediment yield)")
    deterioration_rate: float = Field(2.0, ge=0.2, le=6, title="Condition loss without maintenance (points per year)")
    maintenance_effort: float = Field(1.5, ge=0, le=6, title="Routine maintenance (condition points restored per year)")
    rehabilitation_threshold: float = Field(60, ge=30, le=90, title="Condition score that triggers rehabilitation")
    rehabilitation_capacity: float = Field(10, ge=0, le=30, title="Rehabilitation gain once triggered (points per year)")


def sediment_maintenance(p: SedimentMaintenanceParams, seed: int) -> dict[str, Any]:
    """Two stocks of a fictional reservoir project: usable storage (eroded by trapped sediment) and a condition
    score (0-100) that declines with age and is restored by maintenance and rehabilitation. Deterministic."""
    dt = 0.25
    steps = int(p.horizon_years / dt)
    storage, condition, rehab = 100.0, 90.0, False
    t_out, s_out, c_out, m_out = [], [], [], []
    rehab_years, below = 0.0, 0.0
    for i in range(steps):
        t = i * dt
        trapped = p.sediment_inflow_pct * (1 - p.watershed_conservation) * p.trap_efficiency * (1 - p.sediment_management)
        if condition < p.rehabilitation_threshold:
            rehab = True
        if rehab and condition >= min(95.0, p.rehabilitation_threshold + 25):
            rehab = False
        gain = p.maintenance_effort + (p.rehabilitation_capacity if rehab else 0.0)
        loss = p.deterioration_rate * (1 + max(0.0, 70 - condition) / 100)  # deterioration accelerates as condition falls
        if i % int(1 / dt) == 0:
            t_out.append(int(t)); s_out.append(round(storage, 2)); c_out.append(round(condition, 2)); m_out.append(round(gain, 2))
        storage = max(0.0, storage - trapped * dt)
        condition = min(100.0, max(0.0, condition + (gain - loss) * dt))
        rehab_years += dt if rehab else 0.0
        below += dt if condition < p.rehabilitation_threshold else 0.0
    return {
        "time": t_out, "time_label": "Year",
        "series": {"usable_storage": {"mean": s_out}, "condition_score": {"mean": c_out}, "maintenance_and_rehabilitation": {"mean": m_out}},
        "summary": {
            "usable_storage_at_end_pct": s_out[-1], "storage_lost_pct": round(100 - s_out[-1], 1),
            "minimum_condition": round(min(c_out), 1), "years_in_rehabilitation": round(rehab_years, 1),
            "years_below_threshold": round(below, 1),
        },
        "headline": {"label": f"Usable storage remaining after {p.horizon_years} years", "value": s_out[-1], "unit": "%"},
        "units": "storage in % of original capacity; condition as a 0-100 score",
        "deterministic": True,
    }


# --------------------------------------------------------------------------- 3. Network redundancy of basin services
class NetworkRedundancyParams(BaseModel):
    suppliers: int = Field(4, ge=2, le=8, title="Fictional reservoirs")
    plants: int = Field(6, ge=2, le=10, title="Fictional powerhouses and water intakes")
    hubs: int = Field(5, ge=2, le=10, title="Fictional substations and treatment plants")
    customers: int = Field(14, ge=4, le=30, title="Fictional communities")
    redundancy: float = Field(0.3, ge=0, le=1, title="Added redundancy (probability of an extra link per node)")
    trials: int = Field(200, ge=50, le=1000, title="Random trials per failure level")


def _layered_network(rng: np.random.Generator, p: NetworkRedundancyParams, extra: float) -> nx.DiGraph:
    g = nx.DiGraph()
    layers = [("R", "Reservoir", p.suppliers), ("P", "Powerhouse or intake", p.plants), ("H", "Substation or treatment plant", p.hubs), ("C", "Community", p.customers)]
    names: list[list[str]] = []
    for li, (prefix, label, count) in enumerate(layers):
        row = [f"{prefix}{i + 1}" for i in range(count)]
        names.append(row)
        for i, nid in enumerate(row):
            g.add_node(nid, layer=li, label=f"{label} {i + 1}")
    for li in range(1, 4):
        for nid in names[li]:
            upstream = names[li - 1]
            first = upstream[int(rng.integers(len(upstream)))]
            g.add_edge(first, nid, base=True)
            for other in upstream:
                if other != first and rng.random() < extra / max(1, len(upstream) - 1) * 2:
                    g.add_edge(other, nid, base=False)
    for li in range(3):  # every upstream node feeds at least one downstream node
        for nid in names[li]:
            if g.out_degree(nid) == 0:
                g.add_edge(nid, names[li + 1][int(rng.integers(len(names[li + 1])))], base=True)
    return g


def _served_curve(rng: np.random.Generator, g: nx.DiGraph, fractions: np.ndarray, trials: int) -> np.ndarray:
    edges = list(g.edges())
    suppliers = [n for n, d in g.nodes(data=True) if d["layer"] == 0]
    customers = [n for n, d in g.nodes(data=True) if d["layer"] == 3]
    out = np.empty((trials, len(fractions)))
    for fi, f in enumerate(fractions):
        k = int(round(f * len(edges)))
        for tr in range(trials):
            keep = np.ones(len(edges), dtype=bool)
            if k:
                keep[rng.choice(len(edges), size=k, replace=False)] = False  # random, independent interruptions
            h = nx.DiGraph()
            h.add_nodes_from(g.nodes())
            h.add_edges_from(e for e, kp in zip(edges, keep) if kp)
            reach: set[str] = set()
            for s in suppliers:
                reach |= nx.descendants(h, s)
            out[tr, fi] = sum(c in reach for c in customers) / len(customers)
    return out


def network_redundancy(p: NetworkRedundancyParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    base = _layered_network(np.random.default_rng(seed), p, 0.0)
    redundant = _layered_network(np.random.default_rng(seed), p, p.redundancy)  # same seed: same backbone
    fractions = np.round(np.linspace(0, 0.6, 13), 2)
    cb = _served_curve(rng, base, fractions, p.trials)
    cr = _served_curve(rng, redundant, fractions, p.trials)
    at30 = int(np.argmin(np.abs(fractions - 0.3)))
    return {
        "time": fractions.tolist(),
        "time_label": "Share of links interrupted at random",
        "series": {"baseline": _band(cb), "with_redundancy": _band(cr)},
        "network": {
            "nodes": [{"id": n, "label": d["label"], "layer": d["layer"]} for n, d in redundant.nodes(data=True)],
            "edges": [{"source": a, "target": b, "added": not d["base"]} for a, b, d in redundant.edges(data=True)],
        },
        "summary": {
            "links_baseline": base.number_of_edges(), "links_with_redundancy": redundant.number_of_edges(),
            "communities_served_at_30pct_baseline": _stat(cb[:, at30]), "communities_served_at_30pct_with_redundancy": _stat(cr[:, at30]),
            "improvement_at_30pct_points": round(float((cr[:, at30].mean() - cb[:, at30].mean()) * 100), 1),
        },
        "headline": {"label": "Communities still served when 30% of links are interrupted (with redundancy)", "value": round(float(cr[:, at30].mean()) * 100, 1), "unit": "%"},
        "units": "share of fictional communities with at least one remaining path to a reservoir",
    }


# --------------------------------------------------------------------------- 4. Discrete-event post-flood inspection queue
class RecoveryQueueParams(BaseModel):
    horizon_days: int = Field(30, ge=10, le=90, title="Horizon (days)")
    orders_per_day: float = Field(4, ge=1, le=100, title="Inspection requests per day")
    crews: int = Field(3, ge=1, le=12, title="Inspection teams")
    process_hours: float = Field(8.0, ge=0.25, le=24, title="Average inspection time incl. travel (hours)")
    outage_start_day: int = Field(5, ge=1, le=60, title="Flood event starts on day")
    outage_days: float = Field(3, ge=0, le=30, title="Days field work is suspended during the event")
    workforce_availability: float = Field(1.0, ge=0.3, le=1, title="Team availability after the event (share)")
    surge_crews: int = Field(0, ge=0, le=6, title="Mutual-aid teams added after the event")
    post_event_surge: float = Field(3.0, ge=1, le=10, title="Request rate after the event (multiple of normal)")
    surge_days: float = Field(5, ge=0, le=30, title="Days the higher request rate lasts")
    replications: int = Field(30, ge=10, le=200, title="Replications")


def _queue_once(p: RecoveryQueueParams, rng: np.random.Generator) -> tuple[np.ndarray, list[float]]:
    env = simpy.Environment()
    horizon = p.horizon_days * 24.0
    out_start, out_end = p.outage_start_day * 24.0, (p.outage_start_day + p.outage_days) * 24.0
    crews_after = max(1, int(round(p.crews * p.workforce_availability)) + p.surge_crews)
    capacity = max(p.crews, crews_after)
    res = simpy.PriorityResource(env, capacity=capacity)
    backlog = np.zeros(p.horizon_days * 4)  # sampled every six hours
    waits: list[float] = []
    state = {"queue": 0}

    def blocker(start: float, end: float):
        """Occupies one crew slot between start and end (models unavailable capacity)."""
        yield env.timeout(start)
        with res.request(priority=-1) as req:
            yield req
            yield env.timeout(max(0.0, end - env.now))

    for _ in range(capacity):  # outage: every slot is blocked
        if p.outage_days > 0:
            env.process(blocker(out_start, out_end))
    for _ in range(capacity - p.crews):  # before the outage only the normal crews work
        env.process(blocker(0.0, out_start))
    for _ in range(capacity - crews_after):  # after the outage reduced staffing may apply
        env.process(blocker(out_end, horizon))

    def order():
        arrived = env.now
        state["queue"] += 1
        with res.request(priority=0) as req:
            yield req
            waits.append(env.now - arrived)
            yield env.timeout(rng.exponential(p.process_hours))
        state["queue"] -= 1

    def arrivals():
        while True:
            busy = out_end <= env.now < out_end + p.surge_days * 24.0
            rate = p.orders_per_day * (p.post_event_surge if busy else 1.0)
            yield env.timeout(rng.exponential(24.0 / rate))
            env.process(order())

    def sampler():
        for i in range(len(backlog)):
            backlog[i] = state["queue"]
            yield env.timeout(6.0)

    env.process(arrivals())
    env.process(sampler())
    env.run(until=horizon)
    return backlog, waits


def recovery_queue(p: RecoveryQueueParams, seed: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    runs, all_waits, clear_days = [], [], []
    end_idx = int((p.outage_start_day + p.outage_days) * 4)
    for _ in range(p.replications):
        backlog, waits = _queue_once(p, rng)
        runs.append(backlog)
        all_waits.extend(waits)
        normal = max(1.0, float(np.percentile(backlog[: max(1, p.outage_start_day * 4)], 90)))
        after = np.nonzero(backlog[end_idx:] <= normal)[0]
        clear_days.append(after[0] / 4 if len(after) else float("nan"))
    arr = np.array(runs)
    waits_a = np.array(all_waits) if all_waits else np.zeros(1)
    clear = np.array(clear_days)
    cleared = clear[~np.isnan(clear)]
    utilisation = p.orders_per_day * p.process_hours / (24.0 * p.crews)
    return {
        "time": [round(i / 4, 2) for i in range(arr.shape[1])],
        "time_label": "Day",
        "series": {"backlog": _band(arr)},
        "summary": {
            "average_wait_hours": round(float(waits_a.mean()), 2), "p95_wait_hours": round(float(np.percentile(waits_a, 95)), 2),
            "peak_backlog": _stat(arr.max(axis=1), 1),
            "days_to_clear_backlog_after_event": _stat(cleared, 2) if len(cleared) else None,
            "share_of_replications_cleared_within_horizon": round(len(cleared) / len(clear), 3),
            "normal_utilisation": round(utilisation, 2),
        },
        "headline": {"label": "Average days to clear the inspection backlog after the event",
                     "value": round(float(cleared.mean()), 1) if len(cleared) else None, "unit": "days"},
        "units": "inspection requests waiting or in progress",
    }


# --------------------------------------------------------------------------- registry and helpers
MODELS: dict[str, tuple[type[BaseModel], Any]] = {
    "reservoir-flood-operations": (ReservoirFloodParams, reservoir_flood),
    "sediment-and-maintenance": (SedimentMaintenanceParams, sediment_maintenance),
    "basin-service-network": (NetworkRedundancyParams, network_redundancy),
    "post-flood-inspections": (RecoveryQueueParams, recovery_queue),
}
# Parameters that are defensive levers (highlighted in the UI and varied by the sensitivity analysis).
LEVERS = {
    "reservoir-flood-operations": ["flood_pool_share", "outlet_capacity", "forecast_lead_days", "pre_release_share"],
    "sediment-and-maintenance": ["sediment_management", "watershed_conservation", "maintenance_effort", "rehabilitation_capacity"],
    "basin-service-network": ["redundancy"],
    "post-flood-inspections": ["surge_crews", "workforce_availability", "crews"],
}


def parameter_schema(slug: str) -> list[dict[str, Any]]:
    cls, _ = MODELS[slug]
    out = []
    for name, f in cls.model_fields.items():
        meta = {type(x).__name__: x for x in f.metadata}
        lo = getattr(meta.get("Ge"), "ge", None)
        hi = getattr(meta.get("Le"), "le", None)
        is_int = f.annotation is int
        out.append({"name": name, "title": f.title or name, "type": "integer" if is_int else "number", "default": f.default,
                    "min": lo, "max": hi, "step": 1 if is_int else (0.01 if (hi is not None and hi <= 1) else 0.5),
                    "lever": name in LEVERS.get(slug, [])})
    return out


def run_model(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    if slug not in MODELS:
        raise KeyError(slug)
    cls, fn = MODELS[slug]
    p = cls(**params)
    result = fn(p, int(seed))
    result.update({"model": slug, "seed": int(seed), "params": p.model_dump(), "synthetic": True,
                   "notice": "Synthetic, illustrative simulation on a fictional system. Not a prediction about any real dam, reservoir, river basin, utility or community."})
    return result


def _headline_number(result: dict[str, Any]) -> float | None:
    return result["headline"]["value"]


def sensitivity(slug: str, params: dict[str, Any], seed: int) -> dict[str, Any]:
    """One-at-a-time sensitivity of the headline result to each defensive lever (low / base / high)."""
    cls, _ = MODELS[slug]
    base_params = cls(**params)
    light = {"runs": 150, "trials": 60, "replications": 12}
    def run(overrides: dict[str, Any]) -> float | None:
        merged = base_params.model_dump() | {k: v for k, v in light.items() if k in cls.model_fields} | overrides
        return _headline_number(run_model(slug, merged, seed))
    base_value = run({})
    rows = []
    for field in parameter_schema(slug):
        if not field["lever"]:
            continue
        name, lo, hi = field["name"], field["min"], field["max"]
        cur = getattr(base_params, name)
        span = (hi - lo) * 0.25
        low_v, high_v = max(lo, cur - span), min(hi, cur + span)
        if field["type"] == "integer":
            low_v, high_v = int(round(low_v)), int(round(high_v))
        rows.append({"parameter": name, "title": field["title"], "low_setting": round(low_v, 3), "high_setting": round(high_v, 3),
                     "low_result": run({name: low_v}), "high_result": run({name: high_v})})
    rows.sort(key=lambda r: -abs((r["high_result"] or 0) - (r["low_result"] or 0)))
    return {"model": slug, "seed": seed, "base_result": base_value, "rows": rows, "synthetic": True,
            "method": "One-at-a-time: each defensive lever is moved a quarter of its allowed range down and up while everything else stays at your settings."}
