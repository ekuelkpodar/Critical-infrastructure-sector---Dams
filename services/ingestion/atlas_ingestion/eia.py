"""EIA state electricity tables: hydroelectric net generation and generating capacity by state.

Uses EIA's keyless "State Electricity Data" historical files (the EIA Open Data API needs a key):

* ``annual_generation_state.xls`` - net generation by state, type of producer and energy source (EIA-906/920/923).
* ``existcapacity_annual.xlsx`` - existing nameplate and net summer capacity by state, producer type and
  energy source, with the number of generators and facilities (EIA-860).

Only the "Total Electric Power Industry" producer rows are read, for conventional hydroelectric, pumped
storage and all sources (so a hydro share can be computed). The files are already aggregated to state
level by EIA; no plant-level data is read.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import ABBREV_TO_FIPS

GEN_URL = "https://www.eia.gov/electricity/data/state/annual_generation_state.xls"
CAP_URL = "https://www.eia.gov/electricity/data/state/existcapacity_annual.xlsx"
PRODUCER = "Total Electric Power Industry"

GEN_SOURCES = {"Hydroelectric Conventional": ("eia:hydro-conventional", "Conventional hydroelectric"),
               "Pumped Storage": ("eia:pumped-storage", "Pumped-storage hydroelectric"),
               "Total": ("eia:all-sources", "All energy sources")}
CAP_SOURCES = {"Hydroelectric": ("eia:hydro-conventional", "Conventional hydroelectric"),
               "Pumped Storage": ("eia:pumped-storage", "Pumped-storage hydroelectric"),
               "All Sources": ("eia:all-sources", "All energy sources")}


def _region(code: str) -> str | None:
    code = (code or "").strip().upper()
    if code in ("US", "US-TOTAL", "US-TOT"):
        return "US"
    return ABBREV_TO_FIPS.get(code)  # territories (PR) and anything unrecognised are skipped


def _num(v) -> float | None:
    if v is None or v == "" or (isinstance(v, str) and v.strip() in (".", "-", "NA", "W")):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def parse_generation(rows: list[list], first_year: int = 1990) -> list[ObservationRecord]:
    """Rows of (YEAR, STATE, TYPE OF PRODUCER, ENERGY SOURCE, GENERATION MWh). Pure; unit-tested."""
    out: list[ObservationRecord] = []
    seen: set[tuple] = set()
    for r in rows:
        if len(r) < 5 or not isinstance(r[0], (int, float)) or str(r[2]).strip() != PRODUCER:
            continue
        src = GEN_SOURCES.get(str(r[3]).strip())
        region = _region(str(r[1]))
        year = int(r[0])
        if not src or not region or year < first_year or (year, region, src[0]) in seen:
            continue
        seen.add((year, region, src[0]))
        v = _num(r[4])
        out.append(ObservationRecord(
            metric="net-generation", unit="MWh", entity_type="energy_source", entity_key=src[0], entity_label=src[1],
            region_code=region, period=str(year), value=v, suppression_status="none" if v is not None else "not_available",
            coverage="EIA State Historical Tables, Total Electric Power Industry; net generation (pumped storage is usually negative because pumping uses more electricity than it returns)"))
    return out


def parse_capacity(rows: list[tuple], first_year: int = 1990) -> list[ObservationRecord]:
    """Rows of (Year, State Code, Producer Type, Fuel Source, Generators, Facilities, Nameplate MW, Summer MW). Pure."""
    out: list[ObservationRecord] = []
    seen: set[tuple] = set()
    for r in rows:
        if len(r) < 8 or not isinstance(r[0], (int, float)) or str(r[2]).strip() != PRODUCER:
            continue
        src = CAP_SOURCES.get(str(r[3]).strip())
        region = _region(str(r[1]))
        year = int(r[0])
        if not src or not region or year < first_year or (year, region, src[0]) in seen:
            continue
        seen.add((year, region, src[0]))
        cov = "EIA-860 existing capacity, Total Electric Power Industry"
        common = dict(entity_type="energy_source", entity_key=src[0], entity_label=src[1], region_code=region, period=str(year), coverage=cov)
        for metric, unit, val in (("nameplate-capacity", "MW", _num(r[6])), ("summer-capacity", "MW", _num(r[7])), ("generating-plants", "plants", _num(r[5]))):
            out.append(ObservationRecord(metric=metric, unit=unit, value=val, suppression_status="none" if val is not None else "not_available", **common))
    return out


def read_generation(path: Path) -> list[list]:
    import xlrd
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    return [sheet.row_values(i) for i in range(sheet.nrows)]


def read_capacity(path: Path) -> list[tuple]:
    import openpyxl
    wb = openpyxl.load_workbook(str(path), read_only=True)
    try:
        return list(wb.active.iter_rows(values_only=True))
    finally:
        wb.close()


def fetch() -> Snapshot:
    raw = get_settings().raw_dir / "eia"
    today = date.today()
    gen = Snapshot(dataset="eia-hydro-generation", adapter="eia", version_label=today.isoformat(), retrieved_at=today, source_urls=[GEN_URL])
    with http_client(180) as client:
        gp = download(client, GEN_URL, raw / f"annual_generation_state-{today.isoformat()}.xls")
        cp = download(client, CAP_URL, raw / f"existcapacity_annual-{today.isoformat()}.xlsx")
    gen.raw_checksums[GEN_URL.rsplit("/", 1)[1]] = sha256_file(gp)
    gen.raw_checksums[CAP_URL.rsplit("/", 1)[1]] = sha256_file(cp)
    gen.source_urls.append(CAP_URL)
    gen.records = parse_generation(read_generation(gp)) + parse_capacity(read_capacity(cp))
    gen.notes.append("Total Electric Power Industry rows only; conventional hydroelectric, pumped storage and all sources. Puerto Rico rows are not stored (no region defined).")
    gen.notes.append("Generation is the final annual series as published; the latest capacity year may be preliminary in the source.")
    return gen
