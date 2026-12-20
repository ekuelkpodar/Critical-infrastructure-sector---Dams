"""Ingestion parsers (pure functions), simulations and assessment scoring."""
from atlas_analytics.assessment import score
from atlas_ingestion.cbp import parse_cbp
from atlas_ingestion.eia import parse_capacity, parse_generation
from atlas_ingestion.nid import parse_summary
from atlas_ingestion.qcew import parse_qcew
from atlas_simulation.models import MODELS, parameter_schema, run_model, sensitivity

# Small hand-made inputs that mimic each source's layout. They test parsing rules, not real figures.
CBP = """fipstate,naics,lfo,emp_nf,emp,qp1_nf,qp1,ap_nf,ap,est
41,221111,-,G,900,G,1,G,90000,30
41,221310,-,D,0,D,0,D,0,40
41,221111,C,G,100,G,1,G,1,5
41,311///,-,G,5,G,1,G,1,9
"""


def test_cbp_parser_keeps_dam_industries_and_marks_withheld_cells_missing():
    rows = parse_cbp(CBP, 2023, national=False)
    assert rows and not any(r.entity_key.startswith("naics:311") for r in rows)      # food manufacturing is ignored
    st = [r for r in rows if r.region_code == "41"]
    est = [r for r in st if r.metric == "establishments" and r.entity_key == "naics:221111"]
    assert len(est) == 1 and est[0].value == 30            # the legal-form sub-row (lfo=C) is not double counted
    emp = [r for r in st if r.metric == "employment" and r.entity_key == "naics:221310"]
    assert emp and emp[0].value is None and emp[0].suppression_status == "suppressed_by_source"   # withheld is missing, never zero
    absent = [r for r in rows if r.region_code == "01"]
    assert absent and all(r.value is None and r.suppression_status == "suppressed_by_source" for r in absent)


NID_DOC = {
    "totalNumberOfSystems": 120, "averageAgeYears": 61.456,
    "purpose": {"hydro": 10, "floodControl": 20, "recreation": None, "hydro_1": 10},
    "height": {"gt100ft": 3, "0ft": 7},
    "hazard": {"high": 5, "significant": 6, "low": 7}, "eap": {"yes": 4}, "highHazard": 5, "incident": 1,
}


def test_nid_parser_reads_counts_and_never_hazard_or_eap():
    recs = parse_summary(NID_DOC, "41", "2026-12", "2026-12-19")
    keys = {(r.metric, r.entity_key): r for r in recs}
    assert keys[("dam-count", "nid:total")].value == 120
    assert keys[("dam-average-age", "nid:total")].value == 61.46
    assert keys[("dam-count", "nid:purpose/hydro")].value == 10
    assert keys[("dam-count", "nid:purpose/recreation")].value is None          # missing stays missing, never zero
    assert keys[("dam-count", "nid:purpose/recreation")].suppression_status == "not_available"
    assert ("dam-count", "nid:purpose/hydro_1") not in keys and ("dam-count", "nid:height/0ft") not in keys   # duplicate keys dropped
    text = " ".join(f"{r.entity_key} {r.entity_label}" for r in recs).lower()
    assert "hazard" not in text and "eap" not in text and "incident" not in text   # deliberately never read
    assert all(r.period_type == "as_of" and r.region_code == "41" for r in recs)


def test_nid_parser_rejects_a_summary_without_a_total():
    import pytest
    with pytest.raises(ValueError):
        parse_summary({"purpose": {"hydro": 1}}, "41", "2026-12", "2026-12-19")


def test_eia_generation_keeps_signed_pumped_storage_and_skips_other_producers():
    rows = [["YEAR", "STATE", "TYPE OF PRODUCER", "ENERGY SOURCE", "GENERATION (Megawatthours)"],
            [2024, "OR", "Total Electric Power Industry", "Hydroelectric Conventional", 1000.0],
            [2024, "OR", "Total Electric Power Industry", "Pumped Storage", -50.0],
            [2024, "OR", "Total Electric Power Industry", "Total", 2000.0],
            [2024, "OR", "Electric Generators, Electric Utilities", "Hydroelectric Conventional", 900.0],
            [2024, "OR", "Total Electric Power Industry", "Coal", 10.0],
            [2024, "US-TOTAL", "Total Electric Power Industry", "Hydroelectric Conventional", 5000.0],
            [1985, "OR", "Total Electric Power Industry", "Hydroelectric Conventional", 1.0]]
    recs = parse_generation(rows)
    got = {(r.region_code, r.entity_key): r.value for r in recs}
    assert got[("41", "eia:hydro-conventional")] == 1000.0 and got[("41", "eia:pumped-storage")] == -50.0
    assert got[("US", "eia:hydro-conventional")] == 5000.0 and got[("41", "eia:all-sources")] == 2000.0
    assert len(recs) == 4                      # utilities-only rows, coal and pre-1990 rows are ignored


def test_eia_capacity_produces_three_metrics_per_source():
    rows = [("Year", "State Code", "Producer Type", "Fuel Source", "Generators", "Facilities", "Nameplate Capacity (Megawatts)", "Summer Capacity (Megawatts)"),
            (2024, "WA", "Total Electric Power Industry", "Hydroelectric", 300, 70, 21000.5, 20500.0),
            (2024, "WA", "Total Electric Power Industry", "Pumped Storage", 2, 1, 300.0, None)]
    recs = parse_capacity(rows)
    by = {(r.entity_key, r.metric): r for r in recs}
    assert by[("eia:hydro-conventional", "nameplate-capacity")].value == 21000.5
    assert by[("eia:hydro-conventional", "generating-plants")].value == 70
    assert by[("eia:pumped-storage", "summer-capacity")].value is None and by[("eia:pumped-storage", "summer-capacity")].suppression_status == "not_available"


QCEW = """area_fips,own_code,industry_code,agglvl_code,size_code,year,qtr,disclosure_code,annual_avg_estabs,annual_avg_emplvl,total_annual_wages,avg_annual_pay
"US000","1","221111","18","0","2023","A","",50,9000,900000000,100000
"41000","5","221111","58","0","2023","A","N",19,0,0,0
"41000","8","221111","58","0","2023","A","",19,10,10,10
"41001","1","221111","78","0","2023","A","",1,1,1,1
"""


def test_qcew_keeps_ownership_series_apart_and_honours_disclosure():
    recs = parse_qcew(QCEW, "221111")
    us = {r.metric: r for r in recs if r.region_code == "US"}
    assert us["employment"].value == 9000 and us["employment"].entity_key == "naics:221111/own:1"
    orp = {r.metric: r for r in recs if r.region_code == "41"}
    assert orp["establishments"].value == 19                                       # counts are published even when wages are withheld
    assert orp["employment"].value is None and orp["employment"].suppression_status == "suppressed_by_source"
    assert all(r.entity_key.endswith(("own:1", "own:5")) for r in recs)            # own code 8 and county rows are ignored


def test_every_simulation_is_reproducible_and_labelled_synthetic():
    for slug in MODELS:
        a, b, c = run_model(slug, {}, 7), run_model(slug, {}, 7), run_model(slug, {}, 8)
        assert a["series"] == b["series"] and a["summary"] == b["summary"], slug
        assert a["synthetic"] is True and "synthetic" in a["notice"].lower()
        assert a["seed"] == 7 and a["headline"]["label"]
        if slug != "sediment-and-maintenance":              # the system-dynamics model is deterministic
            assert a["series"] != c["series"], slug


def test_simulation_parameters_are_bounded_and_levers_are_defensive():
    import pytest
    for slug in MODELS:
        schema = parameter_schema(slug)
        assert schema and all(p["min"] <= p["default"] <= p["max"] for p in schema)
        with pytest.raises(Exception):
            run_model(slug, {schema[0]["name"]: schema[0]["max"] * 1000 + 1e9}, 1)
        s = sensitivity(slug, {}, 3)
        levers = {p["name"] for p in schema if p["lever"]}
        assert {r["parameter"] for r in s["rows"]} <= levers and s["rows"]


def test_a_larger_flood_pool_does_not_reduce_flood_protection():
    low = run_model("reservoir-flood-operations", {"flood_pool_share": 0.1}, 11)["headline"]["value"]
    high = run_model("reservoir-flood-operations", {"flood_pool_share": 0.6}, 11)["headline"]["value"]
    assert high >= low


def test_mutual_aid_crews_do_not_slow_post_flood_inspections():
    base = run_model("post-flood-inspections", {"surge_crews": 0}, 11)["headline"]["value"]
    aid = run_model("post-flood-inspections", {"surge_crews": 4}, 11)["headline"]["value"]
    assert aid <= base


TEMPLATE = {"scale": [{"level": i, "name": n} for i, n in enumerate(["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"])],
            "disclaimer": "educational", "domains": [
                {"key": "a", "name": "A", "practices": [{"key": "a1", "text": "A1", "evidence": "doc"}, {"key": "a2", "text": "A2"}]},
                {"key": "b", "name": "B", "practices": [{"key": "b1", "text": "B1"}]}]}


def test_assessment_scoring_treats_unrated_as_missing_not_zero():
    r = score(TEMPLATE, {"a1": {"level": 4, "evidence_checked": True}, "ghost": {"level": 5}})
    a, b = r["domains"]
    assert a["average"] == 4 and a["assessed"] == 1          # a2 is unrated and excluded, not averaged in as 0
    assert b["average"] is None and b["level_name"] == "Not assessed"
    assert r["overall"] == 4 and r["completion"]["assessed"] == 1 and r["completion"]["practices"] == 3
    empty = score(TEMPLATE, {})
    assert empty["overall"] is None and all(not v for v in empty["roadmap"].values())


def test_assessment_roadmap_prioritises_lowest_practices():
    r = score(TEMPLATE, {"a1": {"level": 1}, "a2": {"level": 2}, "b1": {"level": 3}})
    assert [x["practice"] for x in r["roadmap"]["Now"]] == ["A1"]
    assert [x["practice"] for x in r["roadmap"]["Next"]] == ["A2"]
    assert [x["practice"] for x in r["roadmap"]["Later"]] == ["B1"]
