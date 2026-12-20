"""Public read-only endpoints. Everything here passes the server-side disclosure filter."""
from __future__ import annotations

import csv
import io
from collections import Counter, defaultdict
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import func, or_, select

from atlas_analytics import observations as obs
from atlas_research.index import get_index
from sector_core import models as m
from sector_core.disclosure import public_filter, scrub
from sector_core.registry import CONTENT_TYPES, PREFIX_TO_TYPE, parse_related
from sector_core.settings import get_settings

from ..deps import Db

router = APIRouter()


# ----------------------------------------------------------------------------- helpers
def _sources(db, slugs: list[str]) -> list[dict]:
    if not slugs:
        return []
    rows = {s.slug: s for s in db.scalars(select(m.Source).where(m.Source.slug.in_(slugs)))}
    return [{"slug": s, "name": rows[s].name, "publisher": rows[s].publisher, "url": rows[s].url or None, "license": rows[s].license}
            for s in slugs if s in rows]


def _node_lookup(db, keys: list[str]) -> dict[str, m.KnowledgeGraphNode]:
    if not keys:
        return {}
    return {n.key: n for n in db.scalars(select(m.KnowledgeGraphNode).where(m.KnowledgeGraphNode.key.in_(keys), public_filter(m.KnowledgeGraphNode)))}


def _list_item(ct, rec) -> dict:
    d = {"slug": rec.slug, "name": rec.name, "category": rec.category, "summary": rec.summary, "route": ct.route_for(rec),
         "classification": rec.classification, "last_verified": rec.last_verified.isoformat() if rec.last_verified else None}
    for col in ct.columns:
        d[col] = getattr(rec, col)
    if ct.table == "technologies":
        d["layer"] = (rec.details or {}).get("layer")
    if ct.table == "security_controls":
        d["csf_function"] = (rec.details or {}).get("csf_function")
        d["threats_addressed"] = (rec.details or {}).get("threats_addressed") or []
    if ct.table == "segments":
        d["naics"] = (rec.extra or {}).get("naics") or []
    if ct.table == "learning_courses":
        d["lessons"] = len(rec.modules)
        d["questions"] = len(rec.quizzes)
    if ct.table == "organizations":
        d["parent"] = rec.parent_slug
    return d


# ----------------------------------------------------------------------------- generic content
@router.get("/content/{table}", tags=["content"])
def list_content(table: str, db: Db, q: str | None = None, category: str | None = None, module: str | None = None,
                 topic: str | None = None, doc_type: str | None = None) -> dict:
    ct = CONTENT_TYPES.get(table)
    if ct is None:
        raise HTTPException(404, "Unknown content type")
    query = select(ct.model).where(public_filter(ct.model)).order_by(ct.model.id)
    if category:
        query = query.where(ct.model.category == category)
    if module and hasattr(ct.model, "module"):
        query = query.where(ct.model.module == module)
    if doc_type and hasattr(ct.model, "doc_type"):
        query = query.where(ct.model.doc_type == doc_type)
    if q:
        like = f"%{q.lower()}%"
        conds = [func.lower(ct.model.name).like(like), func.lower(ct.model.summary).like(like)]
        query = query.where(or_(*conds))
    rows = list(db.scalars(query))
    if topic and table == "encyclopedia_entries":
        rows = [r for r in rows if topic in (r.topics or [])]
    if q and table == "encyclopedia_entries":
        ql = q.lower()
        extra = [r for r in db.scalars(select(ct.model).where(public_filter(ct.model))) if r not in rows and any(ql in s.lower() for s in (r.synonyms or []))]
        rows += [r for r in extra if not topic or topic in (r.topics or [])]
    cats = Counter(r.category for r in db.scalars(select(ct.model).where(public_filter(ct.model))) if r.category)
    return {"type": table, "label": ct.label, "count": len(rows), "categories": [{"name": k, "count": v} for k, v in cats.items()],
            "items": [_list_item(ct, r) for r in rows]}


@router.get("/content/{table}/{slug}", tags=["content"])
def get_content(table: str, slug: str, db: Db) -> dict:
    ct = CONTENT_TYPES.get(table)
    if ct is None:
        raise HTTPException(404, "Unknown content type")
    rec = db.scalar(select(ct.model).where(ct.model.slug == slug, public_filter(ct.model)))
    if rec is None:
        raise HTTPException(404, "Not found")
    key = f"{ct.prefix}:{slug}"
    out = _list_item(ct, rec) | {"key": key, "type": table, "type_label": ct.label, "details": rec.details or {}, "sources": _sources(db, rec.source_refs or [])}
    # Related entities come from the knowledge graph (both directions), so they always resolve to real, public records.
    edges = list(db.scalars(select(m.KnowledgeGraphEdge).where(
        or_(m.KnowledgeGraphEdge.source_key == key, m.KnowledgeGraphEdge.target_key == key), public_filter(m.KnowledgeGraphEdge))))
    others = [e.target_key if e.source_key == key else e.source_key for e in edges]
    nodes = _node_lookup(db, others)
    related = []
    for e in edges:
        other = e.target_key if e.source_key == key else e.source_key
        n = nodes.get(other)
        if n is None or n.type == "Source":
            continue
        related.append({"key": other, "label": n.label, "type": n.type, "route": n.route, "rel": e.rel_type,
                        "direction": "out" if e.source_key == key else "in", "confidence": e.confidence})
    out["related"] = related
    if table == "regulatory_documents":
        out["versions"] = [{"label": v.label, "date": v.date, "change_summary": v.change_summary} for v in rec.versions]
    elif table == "incidents":
        out["lessons"] = [{"lesson": l.lesson, "kind": l.kind, "evidence_status": l.evidence_status} for l in rec.lessons]
    elif table == "learning_courses":
        out["modules"] = [{"slug": x.slug, "title": x.title, "body": x.body, "key_terms": x.key_terms, "see_also": x.see_also} for x in rec.modules]
        out["quiz"] = [{"id": x.id, "question": x.question, "options": x.options} for x in rec.quizzes]  # answers are checked server-side
    elif table == "encyclopedia_entries":
        topics = {t.slug: t.name for t in db.scalars(select(m.EncyclopediaTopic).where(public_filter(m.EncyclopediaTopic)))}
        out["topic_names"] = [{"slug": t, "name": topics.get(t, t)} for t in rec.topics or []]
    elif table == "industry_categories":
        out["crosswalk"] = [{"system": c.system, "code": c.code, "title": c.title, "note": c.note}
                            for c in db.scalars(select(m.IndustryClassification).where(m.IndustryClassification.industry_category_id == rec.id))]
    elif table == "segments":
        out["naics"] = (rec.extra or {}).get("naics") or []
    return scrub(out)


@router.post("/courses/{slug}/check", tags=["content"])
def check_quiz(slug: str, answers: dict[str, int], db: Db) -> dict:
    """Score a quiz attempt. Nothing is stored: guest progress lives in the browser."""
    course = db.scalar(select(m.LearningCourse).where(m.LearningCourse.slug == slug, public_filter(m.LearningCourse)))
    if course is None:
        raise HTTPException(404, "Not found")
    results, correct = [], 0
    for q in course.quizzes:
        chosen = answers.get(str(q.id))
        ok = chosen == q.answer_index
        correct += ok
        results.append({"id": q.id, "chosen": chosen, "correct": ok, "answer_index": q.answer_index, "explanation": q.explanation})
    total = len(course.quizzes)
    return {"course": slug, "correct": correct, "total": total, "passed": total > 0 and correct / total >= 0.7, "results": results}


# ----------------------------------------------------------------------------- overview
@router.get("/overview", tags=["statistics"])
def overview(db: Db) -> dict:
    regions = obs.region_names(db)
    sector = db.scalar(select(m.Sector).where(m.Sector.is_primary.is_(True)))

    def kpi(id_: str, label: str, metric: str, entity: str, *, dataset: str | None = None, period: str | None = None, group: str = "Economy", note: str | None = None):
        if period:
            rows = obs.fetch(db, metric=metric, entity_key=entity, region="US", dataset=dataset, period=period)
            o = rows[0] if rows else None
        else:
            o = obs.latest(db, metric, entity, dataset=dataset)
        if o is None:
            return None
        return {"id": id_, "label": label, "group": group, "note": note, "observation": obs.full(o, regions)}

    specs = [
        ("nid-total", "Dams in the National Inventory of Dams", "dam-count", "nid:total", dict(group="Infrastructure", note="Inventory listing count as of the retrieval date. A count says nothing about the safety or condition of any dam.")),
        ("nid-age", "Average age of inventoried dams", "dam-average-age", "nid:total", dict(group="Infrastructure", note="Dams without a completion year are excluded by the source.")),
        ("nid-private", "Privately owned dams", "dam-count", "nid:owner/private", dict(group="Infrastructure")),
        ("nid-federal", "Federally owned dams", "dam-count", "nid:owned/federal", dict(group="Infrastructure")),
        ("nid-tall", "Dams taller than 100 feet", "dam-count", "nid:height/gt100ft", dict(group="Infrastructure")),
        ("nid-hydro", "Dams whose primary purpose is hydropower", "dam-count", "nid:purpose/hydro", dict(group="Infrastructure", note="Primary purpose only; many dams serve several purposes.")),
        ("nid-flood", "Dams whose primary purpose is flood risk reduction", "dam-count", "nid:purpose/floodControl", dict(group="Infrastructure")),
        ("nid-recreation", "Dams whose primary purpose is recreation", "dam-count", "nid:purpose/recreation", dict(group="Infrastructure")),
        ("eia-hydro-gen", "Conventional hydroelectric net generation", "net-generation", "eia:hydro-conventional", dict(group="Hydropower", note="Hydro output varies with precipitation and snowpack from year to year.")),
        ("eia-hydro-cap", "Conventional hydroelectric nameplate capacity", "nameplate-capacity", "eia:hydro-conventional", dict(group="Hydropower")),
        ("eia-ps-cap", "Pumped-storage nameplate capacity", "nameplate-capacity", "eia:pumped-storage", dict(group="Hydropower")),
        ("eia-ps-gen", "Pumped-storage net generation", "net-generation", "eia:pumped-storage", dict(group="Hydropower", note="Negative: pumping uses more electricity than generation returns. Pumped storage is valued for flexibility, not net energy.")),
        ("eia-hydro-plants", "Plants with conventional hydroelectric generators", "generating-plants", "eia:hydro-conventional", dict(group="Hydropower", note="A plant is not a dam: most dams have no power plant.")),
        ("qcew-fed", "Hydroelectric generation employment - federal government", "employment", "naics:221111/own:1", dict(group="Economy", note="QCEW annual average; ownership series are never summed. The federal series falls sharply in 2024 as published by BLS (fewer establishments coded to this industry); QCEW codes can change when establishments are reclassified, so read year-to-year changes with care.")),
        ("qcew-priv", "Hydroelectric generation employment - private", "employment", "naics:221111/own:5", dict(group="Economy")),
        ("qcew-local", "Hydroelectric generation employment - local government", "employment", "naics:221111/own:3", dict(group="Economy")),
        ("qcew-pay", "Average annual pay - federal hydroelectric generation", "average-annual-pay", "naics:221111/own:1", dict(group="Economy")),
        ("cbp-221111", "Private hydroelectric generation establishments (CBP)", "establishments", "naics:221111", dict(group="Economy", dataset="census-cbp-dams", note="County Business Patterns covers private establishments only.")),
        ("cbp-237990", "Heavy and civil engineering construction n.e.c. establishments (includes dam construction)", "establishments", "naics:237990", dict(group="Economy", dataset="census-cbp-dams", note="A broad industry: context, not a count of dam builders.")),
    ]
    kpis = [k for k in (kpi(i, l, mt, e, **kw) for i, l, mt, e, kw in specs) if k]

    comparison = [obs.full(o, regions) for o in obs.fetch(db, metric="dam-count", region="US", dataset="usace-nid-summaries")
                  if o.entity_key.startswith("nid:owner/")]

    not_available = [
        {"label": "Levee systems and miles", "reason": "Planned: National Levee Database summary statistics are not yet ingested.", "source": "usace-nld"},
        {"label": "Dams by hazard potential or condition", "reason": "Deliberately not published. Counts by hazard class and condition are not needed for education and are excluded by the Atlas disclosure policy.", "source": "usace-nid"},
        {"label": "State dam safety programme staffing and budgets", "reason": "Not ingested. Reported by state programmes to ASDSO; no machine-readable public series identified.", "source": "asdso"},
        {"label": "FERC-licensed hydropower projects", "reason": "Not ingested. FERC publishes licence lists, but no stable keyless data file has been verified.", "source": "ferc-hydropower"},
        {"label": "Dam incidents and failures per year", "reason": "Not ingested. Historical incident databases exist (e.g. Stanford NPDP) but their reuse terms and coverage have not been reviewed.", "source": "npdp"},
        {"label": "Reservoir storage capacity", "reason": "The NID summary endpoint does not provide aggregated storage; single-dam records are never requested.", "source": "usace-nid"},
    ]
    have = {k["id"] for k in kpis}
    if "nid-total" not in have:
        not_available.insert(0, {"label": "National Inventory of Dams counts", "reason": "NID snapshot not loaded in this database.", "source": "usace-nid"})

    dims = obs.distinct_dimensions(db)
    years = sorted({d["period"][:4] for d in dims if d["period"][:4].isdigit()})
    datasets = []
    for ds in db.scalars(select(m.Dataset).order_by(m.Dataset.name)):
        pub = [v for v in ds.versions if v.status == "published"]
        latest = pub[-1] if pub else None
        datasets.append({"slug": ds.slug, "name": ds.name, "source": ds.source.name, "loaded": latest is not None,
                         "retrieved_at": latest.retrieved_at.isoformat() if latest else None, "row_count": latest.row_count if latest else None,
                         "update_frequency": ds.update_frequency})
    industries = db.scalar(select(func.count()).select_from(m.Industry)) or 0
    return {
        "sector": {"slug": sector.slug, "name": sector.name, "number": sector.number, "description": sector.description, "srma": sector.srma,
                   "sources": _sources(db, ["cisa-dams-sector", "cisa-sectors", "cisa-dams-ssp"])},
        "kpis": kpis, "comparison": comparison, "not_available": not_available,
        "coverage": {
            "industry_categories": industries,
            "industry_groups": db.scalar(select(func.count()).select_from(m.Industry).where(m.Industry.level == 4)) or 0,
            "concepts_profiled": db.scalar(select(func.count()).select_from(m.EncyclopediaEntry).where(public_filter(m.EncyclopediaEntry))) or 0,
            "dam_types_profiled": db.scalar(select(func.count()).select_from(m.FacilityType).where(public_filter(m.FacilityType))) or 0,
            "observations": sum(d["n"] for d in dims),
            "first_year": years[0] if years else None, "last_year": years[-1] if years else None,
            "datasets_loaded": sum(1 for d in datasets if d["loaded"]), "datasets_registered": len(datasets),
        },
        "datasets": datasets,
    }


# ----------------------------------------------------------------------------- observations
@router.get("/metrics", tags=["statistics"])
def metrics(db: Db) -> dict:
    dims = obs.distinct_dimensions(db)
    by_metric: dict[str, dict[str, Any]] = {}
    for d in dims:
        e = by_metric.setdefault(d["metric"], {"entities": {}, "levels": set(), "periods": set(), "n": 0})
        e["entities"][d["entity_key"]] = d["entity_label"]
        e["levels"].add(d["level"]); e["periods"].add(d["period"]); e["n"] += d["n"]
    out = []
    for mt in db.scalars(select(m.Metric).order_by(m.Metric.domain, m.Metric.name)):
        e = by_metric.get(mt.slug)
        out.append({"slug": mt.slug, "name": mt.name, "definition": mt.definition, "unit": mt.unit, "domain": mt.domain,
                    "methodology": mt.methodology, "limitations": mt.limitations, "observations": e["n"] if e else 0,
                    "entities": [{"key": k, "label": v} for k, v in sorted(e["entities"].items())] if e else [],
                    "levels": sorted(e["levels"]) if e else [], "periods": sorted(e["periods"]) if e else []})
    return {"metrics": out}


@router.get("/observations", tags=["statistics"])
def observations(db: Db, metric: str | None = None, entity: str | None = None, region: str | None = None, level: str | None = None,
                 period: str | None = None, dataset: str | None = None, domain: str | None = None, version: int | None = None,
                 format: str = Query("json", pattern="^(json|csv)$"), limit: int = Query(2000, ge=1, le=20000)) -> Any:
    rows = obs.fetch(db, limit=limit, metric=metric, entity_key=entity, region=region, region_level=level, period=period,
                     dataset=dataset, domain=domain, version_id=version)
    regions = obs.region_names(db)
    if format == "csv":
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["metric", "metric_definition", "entity_key", "entity_label", "region_code", "region_name", "period", "value", "unit",
                    "suppression_status", "quality_flag", "coverage", "note", "source", "source_url", "dataset", "dataset_version", "retrieved_at",
                    "last_verified", "methodology", "limitations"])
        for o in rows:
            v, ds = o.dataset_version, o.dataset_version.dataset
            # An empty value cell means "missing/suppressed" (see suppression_status). It is never written as 0.
            w.writerow([o.metric.slug, o.metric.definition, o.entity_key, o.entity_label, o.region_code, regions[o.region_code].name, o.period,
                        "" if o.value is None else repr(o.value) if o.value != int(o.value) else int(o.value), o.unit, o.suppression_status,
                        o.quality_flag or "", o.coverage or "", o.note or "", o.source.name, o.source.url or "", ds.slug, v.version_label,
                        v.retrieved_at.isoformat(), v.verified_at.isoformat() if v.verified_at else "", ds.methodology or "", ds.limitations or ""])
        name = "-".join(filter(None, ["atlas", metric, entity.replace(":", "") if entity else None, period])) or "atlas-observations"
        return Response(buf.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{name}.csv"'})
    prov: dict[str, dict] = {}
    for o in rows:
        prov.setdefault(o.dataset_version.dataset.slug, obs.provenance(o) | {"metric": None})
    return {"count": len(rows), "truncated": len(rows) == limit, "rows": [obs.compact(o) | {"region_name": regions[o.region_code].name} for o in rows],
            "provenance": prov}


@router.get("/observations/{obs_id}", tags=["statistics"])
def observation(obs_id: int, db: Db) -> dict:
    o = db.scalar(select(m.StatisticalObservation).where(m.StatisticalObservation.id == obs_id, public_filter(m.StatisticalObservation)))
    if o is None or o.dataset_version.status != "published":
        raise HTTPException(404, "Not found")
    return obs.full(o, obs.region_names(db))


# ----------------------------------------------------------------------------- industries
@router.get("/industries", tags=["taxonomy"])
def industries(db: Db) -> dict:
    est: dict[str, Any] = {}
    period = None
    latest = obs.latest(db, "establishments", "naics:221111", dataset="census-cbp-dams")
    if latest is not None:
        period = latest.period
        for o in obs.fetch(db, metric="establishments", region="US", dataset="census-cbp-dams", period=period):
            est[o.entity_key.split(":")[1]] = o.value
    rows = list(db.scalars(select(m.Industry).order_by(m.Industry.code)))
    cats = list(db.scalars(select(m.IndustryCategory).where(public_filter(m.IndustryCategory)).order_by(m.IndustryCategory.id)))
    cw = defaultdict(list)
    for c in db.scalars(select(m.IndustryClassification)):
        cw[c.industry_category_id].append({"system": c.system, "code": c.code, "title": c.title, "note": c.note})
    prov = obs.provenance(latest) if latest else None
    return {
        "classification_system": rows[0].classification_system if rows else None,
        "industries": [{"code": r.code, "title": r.title, "level": r.level, "parent": r.parent_code, "description": r.description, "examples": r.examples,
                        "establishments": est.get(r.code)} for r in rows],
        "establishments_period": period, "establishments_provenance": prov,
        "ecosystem": [{"slug": c.slug, "name": c.name, "summary": c.summary, "details": c.details, "crosswalk": cw.get(c.id, []), "route": f"/ecosystem/{c.slug}"} for c in cats],
        "note": "No single NAICS code covers the Dams Sector. These industries are what official statistics can measure: hydropower generation, water supply and irrigation, dam construction (within a broad construction industry) and engineering services. Establishment counts are County Business Patterns (private establishments only).",
        "sources": _sources(db, ["census-naics"]),
    }


@router.get("/industries/{code}", tags=["taxonomy"])
def industry(code: str, db: Db) -> dict:
    ind = db.scalar(select(m.Industry).where(m.Industry.code == code))
    if ind is None:
        raise HTTPException(404, "Not found")
    regions = obs.region_names(db)
    children = list(db.scalars(select(m.Industry).where(m.Industry.parent_code == code).order_by(m.Industry.code)))
    chain, cur = [], ind
    while cur.parent_code:
        cur = db.scalar(select(m.Industry).where(m.Industry.code == cur.parent_code))
        if cur is None:
            break
        chain.insert(0, {"code": cur.code, "title": cur.title})
    national = obs.fetch(db, entity_key=f"naics:{code}", region="US")
    for own in ("1", "2", "3", "5"):  # QCEW keeps each ownership as its own series
        national += obs.fetch(db, entity_key=f"naics:{code}/own:{own}", region="US")
    series: dict[str, list] = defaultdict(list)
    for o in national:
        series[f"{o.metric.slug}|{o.dataset_version.dataset.slug}|{o.entity_key}"].append(o)
    stats = []
    for key, rows in series.items():
        last = [r for r in rows if r.value is not None][-1:] or rows[-1:]
        stats.append({"metric": rows[0].metric.slug, "dataset": rows[0].dataset_version.dataset.slug, "entity_label": rows[0].entity_label, "latest": obs.full(last[0], regions),
                      "series": [{"period": r.period, "value": r.value, "suppression_status": r.suppression_status, "quality_flag": r.quality_flag} for r in rows]})
    segs = [{"slug": s.slug, "name": s.name, "route": CONTENT_TYPES["segments"].route_for(s)} for s in db.scalars(select(m.Segment).where(public_filter(m.Segment)))
            if any(str(n) == code or code.startswith(str(n)) for n in (s.extra or {}).get("naics") or [])]
    return {"code": ind.code, "title": ind.title, "level": ind.level, "classification_system": ind.classification_system, "description": ind.description,
            "examples": ind.examples, "ancestors": chain, "children": [{"code": c.code, "title": c.title, "description": c.description} for c in children],
            "statistics": stats, "segments": segs, "has_state_data": any(s["dataset"] in ("census-cbp-dams", "bls-qcew-hydro") for s in stats),
            "sources": _sources(db, ind.source_refs or [])}


# ----------------------------------------------------------------------------- atlas (state-level only)
@router.get("/atlas/options", tags=["atlas"])
def atlas_options(db: Db) -> dict:
    dims = [d for d in obs.distinct_dimensions(db) if d["level"] == "state"]
    metrics_ = {x.slug: x for x in db.scalars(select(m.Metric))}
    layers: dict[str, dict] = {}
    for d in dims:
        mt = metrics_[d["metric"]]
        layer = layers.setdefault(d["metric"], {"metric": mt.slug, "name": mt.name, "unit": mt.unit, "domain": mt.domain, "definition": mt.definition,
                                                "limitations": mt.limitations, "periods": set(), "entities": {}})
        layer["periods"].add(d["period"])
        layer["entities"][d["entity_key"]] = d["entity_label"]
    out = []
    for layer in layers.values():
        layer["periods"] = sorted(layer["periods"])
        layer["entities"] = [{"key": k, "label": v} for k, v in sorted(layer["entities"].items())]
        out.append(layer)
    derived = []
    if "net-generation" in layers:
        derived.append({"metric": "hydro-share", "name": "Conventional hydro share of net generation", "unit": "percent", "domain": "production",
                        "definition": "Conventional hydroelectric net generation divided by net generation from all energy sources in the state, computed by the Atlas from the two EIA figures for the same year.",
                        "limitations": "Computed only where both values are published. Shares swing with wet and dry years.", "derived": True,
                        "periods": layers["net-generation"]["periods"], "entities": [{"key": "eia:hydro-conventional", "label": "Conventional hydroelectric"}]})
    return {"layers": sorted(out, key=lambda x: (x["domain"], x["name"])), "derived": derived,
            "geography": "States and the District of Columbia. The Atlas does not publish statistics below state level.",
            "planned_layers": ["Levee systems and miles (National Levee Database summaries)", "State dam safety programme resources", "Hydropower licensing activity", "Climate and hydrologic indicators by state"]}


@router.get("/atlas/data", tags=["atlas"])
def atlas_data(db: Db, metric: str, period: str, entity: str = "nid:total", base_period: str | None = None) -> dict:
    regions = obs.region_names(db)
    if metric == "hydro-share":
        hydro = {o.region_code: o for o in obs.fetch(db, metric="net-generation", entity_key="eia:hydro-conventional", period=period, dataset="eia-hydro-generation")}
        total = {o.region_code: o for o in obs.fetch(db, metric="net-generation", entity_key="eia:all-sources", period=period, dataset="eia-hydro-generation")}
        if not total:
            raise HTTPException(404, "No data for this selection")
        rows, national, sample = [], None, next(iter(total.values()))
        for code, t in total.items():
            h = hydro.get(code)
            v = None
            if h is not None and h.value is not None and t.value:
                v = round(h.value / t.value * 100, 2)
            elif h is None and t.value is not None:
                v = None  # EIA lists no conventional hydro row: shown as not reported, never as zero
            row = {"code": code, "abbrev": regions[code].abbrev, "name": regions[code].name, "value": v,
                   "suppression_status": "none" if v is not None else "not_available", "quality_flag": None,
                   "detail": "No conventional hydroelectric row published for this state and year." if h is None else None}
            if code == "US":
                national = row
            elif regions[code].level == "state":
                rows.append(row)
        return {"metric": {"slug": metric, "name": f"Conventional hydro share of net generation, {period}", "unit": "percent", "domain": "production",
                           "definition": "Computed by the Atlas: conventional hydroelectric net generation / all-source net generation (EIA).",
                           "limitations": "Only where both values are published."},
                "period": period, "entity": {"key": "eia:hydro-conventional", "label": "Conventional hydroelectric"}, "rows": rows, "national": national,
                "provenance": obs.provenance(sample) | {"metric": None}, "derived": True, "diverging": False}
    data = obs.fetch(db, metric=metric, entity_key=entity, period=period)
    if not data:
        raise HTTPException(404, "No data for this selection")
    rows, national = [], None
    for o in data:
        r = regions[o.region_code]
        row = {"code": o.region_code, "abbrev": r.abbrev, "name": r.name, "value": o.value, "suppression_status": o.suppression_status,
               "quality_flag": o.quality_flag, "detail": o.note}
        if r.level == "nation":
            national = row
        elif r.level == "state":
            rows.append(row)
    sample = data[0]
    p = obs.provenance(sample)
    return {"metric": p["metric"], "period": period, "entity": {"key": entity, "label": sample.entity_label}, "rows": rows, "national": national,
            "coverage": sample.coverage, "provenance": p, "derived": False, "diverging": False}


REGION_HEADLINE_ENTITIES = ("nid:total", "nid:owner/private", "nid:owned/federal", "nid:height/gt100ft", "eia:hydro-conventional", "eia:pumped-storage")
REGION_HEADLINE_METRICS = ("dam-count", "dam-average-age", "net-generation", "nameplate-capacity")


@router.get("/atlas/region/{code}", tags=["atlas"])
def atlas_region(code: str, db: Db) -> dict:
    regions = obs.region_names(db)
    r = regions.get(code)
    if r is None or r.level not in ("state", "nation"):
        raise HTTPException(404, "Unknown region")
    data = obs.fetch(db, region=code)
    by: dict[tuple[str, str], list] = defaultdict(list)
    for o in data:
        by[(o.metric.slug, o.entity_key)].append(o)
    headline, composition, history = [], [], []
    for (metric, entity), rows in by.items():
        last = rows[-1]
        if entity in REGION_HEADLINE_ENTITIES and metric in REGION_HEADLINE_METRICS:
            headline.append(obs.full(last, regions))
            if len(rows) > 1:
                history.append({"metric": metric, "name": f"{last.metric.name} - {last.entity_label}", "unit": last.unit, "dataset": last.dataset_version.dataset.slug,
                                "series": [{"period": x.period, "value": x.value, "suppression_status": x.suppression_status} for x in rows]})
        elif metric == "dam-count" and entity.startswith("nid:purpose/"):
            composition.append({"entity_key": entity, "label": last.entity_label, "period": last.period, "value": last.value,
                                "suppression_status": last.suppression_status})
    return {"region": {"code": r.code, "abbrev": r.abbrev, "name": r.name, "level": r.level, "census_region": r.census_region},
            "headline": sorted(headline, key=lambda x: (x["metric"]["domain"], x["metric"]["name"])),
            "composition": sorted(composition, key=lambda x: -(x["value"] or 0)), "composition_label": "Dams by primary purpose",
            "history": history,
            "note": "Blank cells are withheld or unavailable values, not zeros."}


# ----------------------------------------------------------------------------- knowledge graph
GUIDED_PATHS = [
    {"slug": "from-rain-to-grid", "title": "From rain to the grid",
     "description": "How a reservoir turns water into electricity and grid flexibility, and which sectors depend on it.",
     "keys": ["material:water-resource", "facility:storage-hydropower", "concept:penstock", "concept:francis-turbine", "segment:hydropower", "industry:221111", "sector:energy"]},
    {"slug": "defending-the-control-room", "title": "Defending the control room",
     "description": "Follow threat categories to the controls that address them, the manual fallback that keeps gates safe, and the standards behind them.",
     "keys": ["threat:remote-access-compromise", "threat:ransomware", "control:secure-remote-access", "control:network-segmentation", "control:manual-operation-fallback", "technology:gate-control-systems", "regulation:nist-sp-800-82r3", "incident:bowman-avenue-dam-intrusion-2013"]},
    {"slug": "learning-from-failures", "title": "Learning from dam failures",
     "description": "From historic failures to the dam safety practices and laws they shaped.",
     "keys": ["incident:teton-dam-1976", "incident:kelly-barnes-dam-1977", "safety:dam-safety-programs", "regulation:national-dam-safety-program-act", "regulation:federal-guidelines-for-dam-safety", "concept:internal-erosion"]},
    {"slug": "spillways-and-floods", "title": "Spillways, floods and warning",
     "description": "How designers size spillways for extreme floods and how owners warn people downstream.",
     "keys": ["concept:probable-maximum-flood", "concept:inflow-design-flood", "concept:spillway", "incident:oroville-spillway-2017", "safety:emergency-action-plans", "technology:flood-early-warning-systems", "guidance:warning-and-notification"]},
    {"slug": "rivers-and-fish", "title": "Rivers, fish and stewardship",
     "description": "The environmental side of dams: flows, fish passage, sediment and dam removal.",
     "keys": ["segment:environmental-stewardship", "concept:fish-ladder", "concept:minimum-flow", "concept:reservoir-sedimentation", "safety:rehabilitation-and-removal", "regulation:clean-water-act-section-401", "org:noaa-fisheries"]},
]


def _graph_payload(db, nodes: list[m.KnowledgeGraphNode], edges: list[m.KnowledgeGraphEdge]) -> dict:
    keys = {n.key for n in nodes}
    return {
        "nodes": [{"key": n.key, "type": n.type, "label": n.label, "route": n.route, "classification": n.classification} for n in nodes],
        "edges": [{"id": e.id, "source": e.source_key, "target": e.target_key, "rel": e.rel_type, "confidence": e.confidence,
                   "verification_status": e.verification_status} for e in edges if e.source_key in keys and e.target_key in keys],
    }


@router.get("/graph", tags=["knowledge graph"])
def graph(db: Db, types: str | None = None, rels: str | None = None, q: str | None = None, center: str | None = None,
          depth: int = Query(1, ge=1, le=2), path: str | None = None, limit: int = Query(350, ge=10, le=1500)) -> dict:
    all_nodes = list(db.scalars(select(m.KnowledgeGraphNode).where(public_filter(m.KnowledgeGraphNode))))
    all_edges = list(db.scalars(select(m.KnowledgeGraphEdge).where(public_filter(m.KnowledgeGraphEdge))))
    meta = {"types": dict(Counter(n.type for n in all_nodes)), "rels": dict(Counter(e.rel_type for e in all_edges)),
            "total_nodes": len(all_nodes), "total_edges": len(all_edges),
            "guided_paths": [{k: p[k] for k in ("slug", "title", "description")} for p in GUIDED_PATHS]}
    by_key = {n.key: n for n in all_nodes}
    type_set = set(types.split(",")) if types else None
    rel_set = set(rels.split(",")) if rels else None
    edges = [e for e in all_edges if not rel_set or e.rel_type in rel_set]
    adj: dict[str, list[m.KnowledgeGraphEdge]] = defaultdict(list)
    for e in edges:
        adj[e.source_key].append(e); adj[e.target_key].append(e)

    highlight: list[str] = []
    if path:
        gp = next((p for p in GUIDED_PATHS if p["slug"] == path), None)
        if gp is None:
            raise HTTPException(404, "Unknown guided path")
        highlight = [k for k in gp["keys"] if k in by_key]
        keep = set(highlight)
        for k in highlight:
            for e in adj[k]:
                other = e.target_key if e.source_key == k else e.source_key
                if by_key[other].type not in ("Source", "Dataset"):
                    keep.add(other)
                if len(keep) > 90:
                    break
    elif center:
        if center not in by_key:
            raise HTTPException(404, "Unknown node")
        keep, frontier = {center}, {center}
        for _ in range(depth):
            nxt = set()
            for k in frontier:
                for e in adj[k]:
                    other = e.target_key if e.source_key == k else e.source_key
                    if not type_set or by_key[other].type in type_set:
                        nxt.add(other)
            frontier = nxt - keep
            keep |= nxt
    else:
        cand = [n for n in all_nodes if (not type_set or n.type in type_set)]
        if not type_set:
            cand = [n for n in cand if n.type not in ("Source", "Dataset")]  # provenance nodes are opt-in to keep the default view legible
        if q:
            ql = q.lower()
            cand = [n for n in cand if ql in n.label.lower() or ql in n.key]
        keep = {n.key for n in cand}
    nodes = [by_key[k] for k in keep]
    truncated = len(nodes) > limit
    if truncated:
        deg = Counter()
        for e in edges:
            if e.source_key in keep and e.target_key in keep:
                deg[e.source_key] += 1; deg[e.target_key] += 1
        must = set(highlight) | ({center} if center else set())
        nodes = sorted(nodes, key=lambda n: (n.key not in must, -deg[n.key]))[:limit]
    return _graph_payload(db, nodes, edges) | {"meta": meta, "truncated": truncated, "highlight": highlight,
                                              "path": next((p for p in GUIDED_PATHS if p["slug"] == path), None) if path else None}


@router.get("/graph/node", tags=["knowledge graph"])
def graph_node(key: str, db: Db) -> dict:
    n = db.scalar(select(m.KnowledgeGraphNode).where(m.KnowledgeGraphNode.key == key, public_filter(m.KnowledgeGraphNode)))
    if n is None:
        raise HTTPException(404, "Unknown node")
    edges = list(db.scalars(select(m.KnowledgeGraphEdge).where(or_(m.KnowledgeGraphEdge.source_key == key, m.KnowledgeGraphEdge.target_key == key),
                                                               public_filter(m.KnowledgeGraphEdge))))
    others = _node_lookup(db, [e.target_key if e.source_key == key else e.source_key for e in edges])
    rels = []
    for e in edges:
        other = others.get(e.target_key if e.source_key == key else e.source_key)
        if other is None:
            continue
        rels.append({"id": e.id, "rel": e.rel_type, "direction": "out" if e.source_key == key else "in",
                     "other": {"key": other.key, "label": other.label, "type": other.type, "route": other.route},
                     "source_identifier": e.source_slug, "citation_url": e.citation_url, "evidence": e.evidence, "confidence": e.confidence,
                     "valid_from": e.valid_from, "valid_to": e.valid_to, "publication_date": e.publication_date,
                     "review_date": e.review_date.isoformat() if e.review_date else None, "verification_status": e.verification_status,
                     "disclosure_classification": e.classification})
    return {"key": n.key, "type": n.type, "label": n.label, "summary": n.summary, "route": n.route, "classification": n.classification, "relationships": rels}


@router.get("/graph/export", tags=["knowledge graph"])
def graph_export(db: Db, types: str | None = None, rels: str | None = None) -> Response:
    """Export of the approved public graph (published nodes and edges only) with edge provenance."""
    import json
    type_set = set(types.split(",")) if types else None
    rel_set = set(rels.split(",")) if rels else None
    nodes = [n for n in db.scalars(select(m.KnowledgeGraphNode).where(public_filter(m.KnowledgeGraphNode))) if not type_set or n.type in type_set]
    keys = {n.key for n in nodes}
    edges = [e for e in db.scalars(select(m.KnowledgeGraphEdge).where(public_filter(m.KnowledgeGraphEdge)))
             if e.source_key in keys and e.target_key in keys and (not rel_set or e.rel_type in rel_set)]
    payload = {"title": "Dams Intelligence Atlas - public knowledge graph", "publisher": "Applied Insight", "sector": {"slug": "dams", "number": 5},
               "notice": "Sector-, industry- and concept-level entities only. Contains no dam-level or facility-level data.",
               "nodes": [{"key": n.key, "type": n.type, "label": n.label, "summary": n.summary} for n in nodes],
               "edges": [{"source": e.source_key, "target": e.target_key, "type": e.rel_type, "source_identifier": e.source_slug, "citation_url": e.citation_url,
                          "evidence": e.evidence, "confidence": e.confidence, "verification_status": e.verification_status,
                          "review_date": e.review_date.isoformat() if e.review_date else None} for e in edges]}
    return Response(json.dumps(scrub(payload), indent=1), media_type="application/json",
                    headers={"Content-Disposition": 'attachment; filename="atlas-knowledge-graph.json"'})


# ----------------------------------------------------------------------------- relationships
@router.get("/cross-sector", tags=["relationships"])
def cross_sector(db: Db) -> dict:
    sectors = list(db.scalars(select(m.Sector).order_by(m.Sector.number)))
    primary = next((s.slug for s in sectors if s.is_primary), "dams")
    rels = list(db.scalars(select(m.IndustryRelationship).where(m.IndustryRelationship.kind == "cross_sector", public_filter(m.IndustryRelationship)).order_by(m.IndustryRelationship.id)))
    by: dict[str, dict] = {}
    for r in rels:
        slug = r.details.get("sector")
        e = by.setdefault(slug, {"flows": [], "profile": {}, "confidence": r.confidence, "evidence_status": r.evidence_status, "sources": _sources(db, r.source_refs or [])})
        e["flows"].append({"from": r.from_key.split(":")[1], "to": r.to_key.split(":")[1], "from_label": r.from_label, "to_label": r.to_label,
                           "type": r.rel_type, "exchanged": r.exchanged, "description": r.description,
                           "direction": "to_primary" if r.to_key == f"sector:{primary}" else "from_primary"})
        if r.details.get("profile"):
            prof = dict(r.details["profile"])
            prof["public_research"] = _sources(db, prof.get("public_research") or [])
            e["profile"] = prof
    return {"sectors": [{"slug": s.slug, "name": s.name, "number": s.number, "srma": s.srma, "is_primary": s.is_primary, **by.get(s.slug, {"flows": []})} for s in sectors],
            "primary": primary,
            "note": "Sector-level relationships only. The Atlas does not describe dependency chains of specific dams or facilities.",
            "sources": _sources(db, ["cisa-sectors", "cisa-dams-sector"])}


@router.get("/supply-chain", tags=["relationships"])
def supply_chain(db: Db) -> dict:
    rows = list(db.scalars(select(m.IndustryRelationship).where(m.IndustryRelationship.kind.in_(("supply_chain", "supply_chain_node")), public_filter(m.IndustryRelationship)).order_by(m.IndustryRelationship.id)))
    nodes = [{"key": r.from_key, "label": r.from_label, "layer": r.details.get("layer"), "description": r.description} for r in rows if r.kind == "supply_chain_node"]
    links = [{"from": r.from_key, "to": r.to_key, "from_label": r.from_label, "to_label": r.to_label, "exchanged": r.exchanged, "description": r.description,
              "confidence": r.confidence, "evidence_status": r.evidence_status, "sources": _sources(db, r.source_refs or [])} for r in rows if r.kind == "supply_chain"]
    strategies = [{"slug": g.slug, "name": g.name, "summary": g.summary, "details": g.details}
                  for g in db.scalars(select(m.GuidanceTopic).where(m.GuidanceTopic.category == "Supply chain strategy", public_filter(m.GuidanceTopic)))]
    return {"nodes": nodes, "links": links, "strategies": strategies,
            "note": "Industry-level categories only. Link widths in diagrams are uniform: no quantities are implied. Confidence and evidence status are shown for each link.",
            "quantitative_status": "No quantities are attached to lifecycle links. Input-output matrices (BEA) are not ingested."}


# ----------------------------------------------------------------------------- search, data registry, research, route resolution
@router.get("/search", tags=["search"])
def search(db: Db, q: str = Query(..., min_length=1, max_length=120), limit: int = Query(20, ge=1, le=50), types: str | None = None) -> dict:
    hits = get_index(db).search(q, limit=limit, types=set(types.split(",")) if types else None)
    return {"query": q, "count": len(hits), "results": [{"key": d.key, "type": d.type, "type_label": d.type_label, "title": d.title,
                                                         "summary": d.summary[:260], "route": d.route, "score": round(s, 4)} for d, s in hits]}


@router.get("/data/registry", tags=["data"])
def registry(db: Db) -> dict:
    datasets = []
    for ds in db.scalars(select(m.Dataset).order_by(m.Dataset.name)):
        versions = [{"id": v.id, "label": v.version_label, "retrieved_at": v.retrieved_at.isoformat(), "last_verified": v.verified_at.isoformat() if v.verified_at else None,
                     "row_count": v.row_count, "source_urls": (v.source_url or "").split("\n") if v.source_url else [], "snapshot_path": v.snapshot_path,
                     "quality": {k: v.quality_report.get(k) for k in ("rows_read", "rows_valid", "rows_rejected", "rejections", "missing_values", "notes") if k in (v.quality_report or {})}}
                    for v in ds.versions if v.status == "published" and v.classification != "rejected"]
        datasets.append({"slug": ds.slug, "name": ds.name, "description": ds.description, "methodology": ds.methodology, "limitations": ds.limitations,
                         "coverage": ds.coverage, "update_frequency": ds.update_frequency, "source": ds.source.slug, "versions": versions, "loaded": bool(versions)})
    used = Counter()
    for ct in CONTENT_TYPES.values():
        for refs in db.scalars(select(ct.model.source_refs).where(public_filter(ct.model))):
            used.update(refs or [])
    sources = [{"slug": s.slug, "name": s.name, "publisher": s.publisher, "url": s.url or None, "license": s.license, "access_method": s.access_method,
                "notes": s.notes, "content_records_citing": used.get(s.slug, 0), "datasets": [d["slug"] for d in datasets if d["source"] == s.slug]}
               for s in db.scalars(select(m.Source).order_by(m.Source.publisher, m.Source.name))]
    jobs = [{"id": j.id, "adapter": j.adapter, "dataset": j.dataset_slug, "status": j.status, "started_at": j.started_at.isoformat(),
             "rows_read": j.rows_read, "rows_loaded": j.rows_loaded, "rows_rejected": j.rows_rejected}
            for j in db.scalars(select(m.IngestionJob).order_by(m.IngestionJob.id.desc()).limit(25))]
    return {"sources": sources, "datasets": datasets, "ingestion_jobs": jobs,
            "pipeline": ["Source discovery", "Ingestion", "Validation", "Normalization", "Aggregation", "Disclosure review", "Entity resolution", "Storage", "Review", "Publication"],
            "classifications": ["public_educational", "public_statistical", "synthetic", "private_organizational", "restricted", "rejected"],
            "workflow": ["draft", "validated", "reviewed", "approved", "published", "archived"],
            "disclosure": {"min_cell_size": get_settings().min_cell_size, "finest_geography": "state"}}


@router.get("/research", tags=["research"])
def research(db: Db, q: str | None = None, theme: str | None = None, year_from: int | None = None, open_access: bool | None = None,
             limit: int = Query(60, ge=1, le=200)) -> dict:
    query = select(m.ResearchPublication).where(public_filter(m.ResearchPublication))
    if theme:
        query = query.where(m.ResearchPublication.theme == theme)
    if year_from:
        query = query.where(m.ResearchPublication.year >= year_from)
    if open_access is not None:
        query = query.where(m.ResearchPublication.is_open_access.is_(open_access))
    if q:
        like = f"%{q.lower()}%"
        query = query.where(or_(func.lower(m.ResearchPublication.title).like(like), m.ResearchPublication.openalex_id == q))
    rows = list(db.scalars(query.order_by(m.ResearchPublication.cited_by_count.desc()).limit(limit)))
    themes = Counter(db.scalars(select(m.ResearchPublication.theme).where(public_filter(m.ResearchPublication))))
    retrieved = db.scalar(select(func.max(m.ResearchPublication.retrieved_at)))
    return {"count": len(rows), "themes": [{"name": k, "count": v} for k, v in themes.items() if k], "retrieved_at": retrieved.isoformat() if retrieved else None,
            "items": [{"id": p.openalex_id, "title": p.title, "year": p.year, "venue": p.venue, "authors": p.authors, "cited_by_count": p.cited_by_count,
                       "topics": p.topics, "is_open_access": p.is_open_access, "url": p.url, "doi": p.doi, "theme": p.theme,
                       "openalex_url": f"https://openalex.org/{p.openalex_id}"} for p in rows],
            "sources": _sources(db, ["openalex"]),
            "note": "Bibliographic metadata from OpenAlex, selected by fixed search queries and ranked by citations. Inclusion is automated and is not an endorsement."}


@router.get("/resolve", tags=["search"])
def resolve(db: Db, paths: str = Query(..., max_length=4000)) -> dict:
    """Resolve application paths to public titles and summaries (used by collections and briefs)."""
    wanted = [p.strip() for p in paths.split(",") if p.strip()][:40]
    nodes = {n.route: n for n in db.scalars(select(m.KnowledgeGraphNode).where(m.KnowledgeGraphNode.route.in_(wanted), public_filter(m.KnowledgeGraphNode)))}
    out = []
    for p in wanted:
        n = nodes.get(p)
        item: dict[str, Any] = {"path": p, "found": n is not None}
        if n is not None:
            item.update(title=n.label, type=n.type, summary=n.summary)
            prefix, _, slug = n.key.partition(":")
            ct = PREFIX_TO_TYPE.get(prefix)
            if ct is not None:
                rec = db.scalar(select(ct.model).where(ct.model.slug == slug, public_filter(ct.model)))
                if rec is not None:
                    item["sources"] = _sources(db, rec.source_refs or [])
        out.append(item)
    return {"items": out}


# ----------------------------------------------------------------------------- interoperability (unified platform / Network Dynamics Engine)
INTEROP_SCHEMA = "ci-sector-atlas/1.0"


@router.get("/interop/manifest", tags=["interoperability"])
def interop_manifest(db: Db) -> dict:
    """Machine-readable description of this sector atlas for the unified 16-sector platform.

    Stable identifiers: the sector slug and number match the CISA list and the unified platform's taxonomy
    (``sector_id: dams``, ``number: 5``); dataset, metric and entity keys are the ones used by /observations.
    """
    from sector_core.disclosure import ALLOWED_GEO_LEVELS, ALLOWED_OBSERVATION_ENTITIES
    sector = db.scalar(select(m.Sector).where(m.Sector.is_primary.is_(True)))
    datasets = []
    for ds in db.scalars(select(m.Dataset).order_by(m.Dataset.slug)):
        pub = [v for v in ds.versions if v.status == "published"]
        datasets.append({"slug": ds.slug, "source": ds.source.slug, "name": ds.name, "loaded": bool(pub),
                         "latest_version": pub[-1].version_label if pub else None, "rows": pub[-1].row_count if pub else 0})
    return {
        "schema": INTEROP_SCHEMA,
        "sector": {"slug": sector.slug, "number": sector.number, "name": sector.name, "srma": sector.srma},
        "publisher": "Applied Insight",
        "endpoints": {"observations": "/api/v1/observations", "metrics": "/api/v1/metrics", "graph_export": "/api/v1/graph/export",
                      "dependencies": "/api/v1/interop/dependencies", "content": "/api/v1/content/{table}", "registry": "/api/v1/data/registry"},
        "datasets": datasets,
        "metrics": [{"slug": x.slug, "unit": x.unit, "domain": x.domain} for x in db.scalars(select(m.Metric).order_by(m.Metric.slug))],
        "content_types": [{"table": c.table, "prefix": c.prefix, "node_type": c.node_type} for c in CONTENT_TYPES.values()],
        "disclosure": {"finest_geography": "state", "geo_levels": list(ALLOWED_GEO_LEVELS), "observation_entities": list(ALLOWED_OBSERVATION_ENTITIES),
                       "public_statuses": ["published"], "no_facility_level_data": True},
    }


@router.get("/interop/dependencies", tags=["interoperability"])
def interop_dependencies(db: Db) -> dict:
    """Cross-sector dependency edges in a neutral node/edge form for network analysis (e.g. a Network Dynamics Engine).

    Edges are qualitative and sector-level: direction, what is exchanged, confidence and evidence status. No weights
    are invented; ``weight`` is null until a quantitative source is ingested.
    """
    sectors = list(db.scalars(select(m.Sector).order_by(m.Sector.number)))
    rels = list(db.scalars(select(m.IndustryRelationship).where(m.IndustryRelationship.kind == "cross_sector", public_filter(m.IndustryRelationship))))
    return {
        "schema": INTEROP_SCHEMA,
        "nodes": [{"id": f"sector:{s.slug}", "number": s.number, "label": s.name, "primary": s.is_primary} for s in sectors],
        "edges": [{"source": r.from_key, "target": r.to_key, "type": r.rel_type, "exchanged": r.exchanged, "description": r.description,
                   "confidence": r.confidence, "evidence_status": r.evidence_status, "weight": None, "sources": r.source_refs or []} for r in rels],
        "notice": "Sector-level, qualitative dependencies recorded by this atlas. Not a model of any specific dam, utility or facility.",
    }


_ = parse_related  # re-exported for tests
