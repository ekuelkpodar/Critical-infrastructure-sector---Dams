"""BLS Quarterly Census of Employment and Wages (QCEW): NAICS 221111 Hydroelectric Power Generation.

Uses the keyless QCEW open-data CSV slices (``data.bls.gov/cew/data/api/{year}/a/industry/{naics}.csv``).
Annual averages are read for the nation (agglvl 18) and each state (agglvl 58), separately for each
ownership: federal, state and local government and private. Much U.S. hydropower is publicly owned
(federal power agencies, state authorities, municipal utilities), which County Business Patterns does not
cover, so QCEW is the better economic picture for hydropower. Cells the source does not disclose
(disclosure code ``N``) are stored as suppressed - never as zero.
"""
from __future__ import annotations

import csv
import io
from datetime import date

from .core import ObservationRecord, RateLimiter, Snapshot, http_client, request_with_retry
from .regions import STATE_FIPS

URL = "https://data.bls.gov/cew/data/api/{year}/a/industry/{naics}.csv"
INDUSTRIES = {"221111": "Hydroelectric power generation"}
OWNERSHIP = {"1": "federal government", "2": "state government", "3": "local government", "5": "private"}
AGGLVL = {"18": "national", "58": "state"}


def entity_key(naics: str, own: str) -> str:
    return f"naics:{naics}/own:{own}"


def parse_qcew(text: str, naics: str) -> list[ObservationRecord]:
    """Parse one annual industry CSV slice (pure; unit-tested)."""
    out: list[ObservationRecord] = []
    for row in csv.DictReader(io.StringIO(text)):
        if row.get("agglvl_code") not in AGGLVL or row.get("own_code") not in OWNERSHIP or row.get("industry_code") != naics or row.get("qtr") != "A":
            continue
        area = row["area_fips"]
        region = "US" if area == "US000" else area[:2] if area.endswith("000") else None
        if region is None or (region != "US" and region not in STATE_FIPS):
            continue
        withheld = (row.get("disclosure_code") or "").strip() == "N"
        label = f"{INDUSTRIES[naics]} - {OWNERSHIP[row['own_code']]}"
        common = dict(entity_type="industry", entity_key=entity_key(naics, row["own_code"]), entity_label=label, region_code=region,
                      period=row["year"], coverage=f"QCEW {row['year']} annual averages, NAICS {naics}, {OWNERSHIP[row['own_code']]} ownership")
        for metric, col, unit in (("establishments", "annual_avg_estabs", "establishments"), ("employment", "annual_avg_emplvl", "employees"),
                                  ("annual-wages", "total_annual_wages", "USD"), ("average-annual-pay", "avg_annual_pay", "USD")):
            raw = (row.get(col) or "").strip()
            # Establishment counts are published even when employment and wages are withheld.
            hide = withheld and metric != "establishments"
            val = None if hide or raw == "" else float(raw)
            out.append(ObservationRecord(metric=metric, unit=unit, value=val,
                                         suppression_status="suppressed_by_source" if hide else ("none" if val is not None else "not_available"),
                                         quality_flag="N: not disclosed by source" if hide else None, **common))
    return out


def fetch(years: tuple[int, ...] = (2019, 2020, 2021, 2022, 2023, 2024)) -> Snapshot:
    today = date.today()
    snap = Snapshot(dataset="bls-qcew-hydro", adapter="qcew", version_label=today.isoformat(), retrieved_at=today)
    limiter = RateLimiter(1)
    with http_client(60) as client:
        for naics in INDUSTRIES:
            for year in years:
                limiter.wait()
                url = URL.format(year=year, naics=naics)
                try:
                    text = request_with_retry(client, "GET", url).text
                except Exception as exc:
                    snap.notes.append(f"{year}: request failed ({type(exc).__name__})")
                    continue
                snap.source_urls.append(url)
                snap.records.extend(parse_qcew(text, naics))
    snap.notes.append("Annual averages; national and state rows; federal, state, local and private ownership kept separate (they are never summed here).")
    return snap
