"""Check that every URL the Atlas cites still answers.

Collects URLs from data/seeds/sources.yaml (sources and datasets), the top-level `sources:` lists of the content
files, `official_url` fields of content records and the snapshot `source_urls`, then requests each one politely
(HEAD, falling back to GET; one request at a time per host). Writes a dated report to docs/SOURCE_VERIFICATION.md.

    uv run python scripts/check_sources.py            # check and write the report
    uv run python scripts/check_sources.py --quiet    # only print failures

A failing URL is not removed automatically: some publishers block automated clients (HTTP 403) while the page is
fine in a browser. The report separates "answered", "blocked automated client" and "failed" so a person can decide.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import httpx
import yaml

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "data" / "seeds"
UA = "DamsIntelligenceAtlas/0.1 (educational research client; link check)"
# URLs that refuse automated clients but were confirmed to exist by another route (date, method).
CONFIRMED = {
    "https://www.ferc.gov/dam-safety-and-inspections": "2026-12-19, found in a web search index on ferc.gov",
    "https://www.ferc.gov/dam-safety-and-inspections/regulations-guidelines-manuals": "2026-12-19, found in a web search index on ferc.gov",
}


def collect() -> dict[str, set[str]]:
    """url -> where it is cited."""
    where: dict[str, set[str]] = defaultdict(set)
    reg = yaml.safe_load((SEEDS / "sources.yaml").read_text())
    for s in reg.get("sources", []):
        if s.get("url"):  # editorial and synthetic sources have no URL
            where[s["url"]].add(f"source:{s['slug']}")
    for d in reg.get("datasets", []):
        for k in ("url", "documentation_url"):
            if d.get(k):
                where[d[k]].add(f"dataset:{d['slug']}")
    for f in sorted((SEEDS / "content").glob("*.yaml")):
        doc = yaml.safe_load(f.read_text()) or {}
        for s in doc.get("sources", []) or []:
            if s.get("url"):
                where[s["url"]].add(f"source:{s['slug']} ({f.name})")
        for item in doc.get("items", []) or []:
            if item.get("official_url"):
                where[item["official_url"]].add(f"{f.stem}:{item['slug']}")
    for p in sorted((SEEDS / "snapshots").glob("*/*.json")):
        snap = json.loads(p.read_text())
        for u in snap.get("source_urls", [])[:3]:      # one or two representative files per snapshot is enough
            where[u].add(f"snapshot:{snap['dataset']}")
    return where


def check(url: str, client: httpx.Client) -> tuple[str, int | None, str]:
    for method in ("HEAD", "GET"):
        try:
            r = client.request(method, url)
            if method == "HEAD" and r.status_code in (403, 404, 405, 501):
                continue  # many servers mishandle HEAD; confirm with GET
            return url, r.status_code, str(r.url) if str(r.url) != url else ""
        except httpx.HTTPError as e:
            err = type(e).__name__
            if method == "GET":
                return url, None, err
    return url, r.status_code, ""


def classify(code: int | None) -> str:
    if code is not None and code < 400:
        return "answered"
    if code in (401, 403, 429):
        return "blocked automated client"
    return "failed"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--no-report", action="store_true")
    args = ap.parse_args()
    where = collect()
    by_host: dict[str, list[str]] = defaultdict(list)
    for u in where:
        by_host[urlparse(u).netloc].append(u)
    results: dict[str, tuple[int | None, str]] = {}

    def run_host(urls: list[str]) -> list[tuple[str, int | None, str]]:
        out = []
        with httpx.Client(headers={"User-Agent": UA, "Accept": "text/html,application/json,*/*"}, follow_redirects=True, timeout=25) as c:
            for u in urls:
                out.append(check(u, c))
                time.sleep(0.4)
        return out

    with ThreadPoolExecutor(max_workers=8) as pool:
        for batch in pool.map(run_host, by_host.values()):
            for u, code, note in batch:
                results[u] = (code, note)

    groups: dict[str, list[str]] = defaultdict(list)
    for u, (code, _) in results.items():
        groups[classify(code)].append(u)
    for u in sorted(groups["failed"] + groups["blocked automated client"]):
        code, note = results[u]
        print(f"{code or note:>6}  {u}  <- {', '.join(sorted(where[u]))}")
    if not args.quiet:
        print({k: len(v) for k, v in groups.items()}, f"of {len(results)} URLs")

    if not args.no_report:
        lines = ["# Source verification\n", f"Generated by `scripts/check_sources.py` on {date.today().isoformat()}. "
                 f"{len(results)} distinct URLs: {len(groups['answered'])} answered, {len(groups['blocked automated client'])} refused an automated client "
                 f"(usually fine in a browser), {len(groups['failed'])} failed.\n",
                 "An answer means the address responded; it does not re-verify the facts summarised from it. "
                 "Every content record carries its own `last_verified` date.\n"]
        for g in ("failed", "blocked automated client", "answered"):
            lines.append(f"\n## {g.capitalize()} ({len(groups[g])})\n\n| Status | URL | Cited by |\n|---|---|---|")
            for u in sorted(groups[g]):
                code, note = results[u]
                confirmed = f" (confirmed {CONFIRMED[u]})" if u in CONFIRMED else ""
                lines.append(f"| {code if code is not None else note}{confirmed} | {u} | {', '.join(sorted(where[u]))[:160]} |")
        (ROOT / "docs").mkdir(exist_ok=True)
        (ROOT / "docs" / "SOURCE_VERIFICATION.md").write_text("\n".join(lines) + "\n")
    return 1 if groups["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
