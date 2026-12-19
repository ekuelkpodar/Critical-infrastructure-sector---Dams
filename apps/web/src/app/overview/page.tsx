import Link from "next/link";
import type { Metadata } from "next";
import type { Kpi, Observation } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList, StatCard, formatValue } from "@atlas/ui";
import { BarChart, LineChart, TreemapChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { Tour } from "@/components/Tour";
import { api } from "@/lib/api";
import { nidAxisLabel, nidGroup, nidLabel } from "@/lib/nid";
import { getObs, sourceLine, toSeries } from "@/lib/series";

export const metadata: Metadata = { title: "National Overview", description: "Executive dashboard for the U.S. dams sector: the National Inventory of Dams, hydroelectric generation and capacity, and hydropower employment, each with its source." };

const GROUPS = ["Infrastructure", "Hydropower", "Economy"];
const EIA_NAMES: Record<string, string> = { "eia:hydro-conventional": "Conventional hydroelectric", "eia:pumped-storage": "Pumped storage" };

export default async function Overview() {
  const [o, nid, gen, cap, qcew] = await Promise.all([
    api<{ sector: any; kpis: Kpi[]; comparison: Observation[]; not_available: { label: string; reason: string }[]; coverage: any; datasets: any[] }>("/overview"),
    getObs("dataset=usace-nid-summaries&region=US&metric=dam-count&limit=500"),
    getObs("metric=net-generation&region=US&dataset=eia-hydro-generation&limit=500"),
    getObs("metric=nameplate-capacity&region=US&dataset=eia-hydro-generation&limit=500"),
    getObs("metric=employment&region=US&dataset=bls-qcew-hydro&limit=500"),
  ]);
  const purpose = nidGroup(nid.rows, "purpose");
  const decades = nidGroup(nid.rows, "year");
  const owners = nidGroup(nid.rows, "owner");
  const nidSrc = sourceLine(nid.provenance["usace-nid-summaries"]);
  const genSeries = toSeries(gen.rows.filter((r) => r.entity_key === "eia:hydro-conventional"), "entity_key", EIA_NAMES);
  const capSeries = toSeries(cap.rows.filter((r) => r.entity_key !== "eia:all-sources"), "entity_key", EIA_NAMES, ["eia:hydro-conventional", "eia:pumped-storage"]);
  const qcewSeries = toSeries(qcew.rows, "entity_key", { "naics:221111/own:1": "Federal government", "naics:221111/own:2": "State government", "naics:221111/own:3": "Local government", "naics:221111/own:5": "Private" }, ["naics:221111/own:1", "naics:221111/own:5", "naics:221111/own:3", "naics:221111/own:2"]);

  return (
    <div className="space-y-6">
      <PageHeader title="National Overview" crumbs={crumbsFor("/overview")}
        description={<>The U.S. dams sector at a glance. Every figure is a dated observation from a named public source; open <em>Definition and source</em> on any card to see how it was measured and what it does not cover.</>}
        badges={<><Badge tone="accent">Public statistics</Badge><Badge>{o.coverage.observations.toLocaleString()} observations · {o.coverage.first_year}–{o.coverage.last_year}</Badge><Badge>{o.coverage.datasets_loaded} of {o.coverage.datasets_registered} registered datasets loaded</Badge></>} />
      <Tour />

      <Card id="tour-sector">
        <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
          <div>
            <h2 className="text-base font-semibold">What is the Dams Sector?</h2>
            <p className="mt-1 max-w-[80ch] text-[0.95rem]">{o.sector.description}</p>
            <p className="mt-2 text-sm text-muted">Sector Risk Management Agency: {o.sector.srma}</p>
          </div>
          <dl className="grid grid-cols-3 gap-4 self-start text-center lg:w-80">
            {[[o.coverage.concepts_profiled, "engineering concepts"], [o.coverage.dam_types_profiled, "dam and project types"], [16, "infrastructure sectors"]].map(([v, l]) => (
              <div key={l as string} className="rounded-md bg-surface-2 px-2 py-3"><dd className="num text-xl font-semibold">{v}</dd><dt className="text-xs text-muted">{l}</dt></div>
            ))}
          </dl>
        </div>
      </Card>

      {GROUPS.map((g) => {
        const ks = o.kpis.filter((k) => k.group === g);
        if (!ks.length) return null;
        return (
          <section key={g} aria-labelledby={`g-${g}`} id={g === "Infrastructure" ? "tour-kpis" : undefined}>
            <h2 id={`g-${g}`} className="mb-2 text-lg font-semibold">{g}</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{ks.map((k) => <StatCard key={k.id} kpi={k} />)}</div>
          </section>
        );
      })}

      <Callout tone="caution" title="A dam is not a power plant, and a count is not a condition">
        Most of the dams in the National Inventory have no hydroelectric plant, and many hydroelectric plants sit on dams counted once while holding several generators. The Atlas keeps NID inventory counts, EIA generation statistics and BLS employment series separate and never combines them. Counts by hazard potential or condition are deliberately not published.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2" id="tour-charts">
        <Card>
          <CardTitle sub="Dams in the National Inventory by primary purpose. Select a tile to explore the inventory." action={<Link className="link text-sm" href="/inventory">Dam Inventory</Link>}>What the nation's dams are for</CardTitle>
          <TreemapChart title="Dams in the National Inventory by primary purpose" unit="dams" height={300}
            data={purpose.filter((r) => r.value != null).map((r, n) => ({ name: nidLabel(r), value: r.value as number, slot: n % 8, href: "/inventory" }))} source={nidSrc} />
        </Card>
        <Card>
          <CardTitle sub="Dams in the National Inventory by decade of completion">Most dams were built between 1950 and 1980</CardTitle>
          <BarChart title="Dams by decade completed" unit="dams" categories={decades.map(nidAxisLabel)} series={[{ name: "Dams", data: decades.map((r) => r.value) }]} source={nidSrc} />
        </Card>
        <Card>
          <CardTitle sub="Annual net generation, all U.S. electric power industry (EIA). Year-to-year swings follow rain and snowpack." action={<Link className="link text-sm" href="/hydropower">Hydropower</Link>}>Conventional hydroelectric generation since 1990</CardTitle>
          <LineChart title="U.S. conventional hydroelectric net generation" unit="MWh" area zeroBased series={genSeries} source={sourceLine(gen.provenance["eia-hydro-generation"])} />
        </Card>
        <Card>
          <CardTitle sub="Nameplate capacity of generators in service at year end (EIA)">Hydroelectric and pumped-storage capacity</CardTitle>
          <LineChart title="U.S. hydroelectric and pumped-storage nameplate capacity" unit="MW" zeroBased series={capSeries} source={sourceLine(cap.provenance["eia-hydro-generation"])} />
        </Card>
        <Card>
          <CardTitle sub="Dams in the National Inventory by owner category">Who owns the nation's dams</CardTitle>
          <BarChart title="Dams by owner category" unit="dams" horizontal labels categories={owners.map(nidLabel)} series={[{ name: "Dams", data: owners.map((r) => r.value) }]} source={nidSrc} />
        </Card>
        <Card>
          <CardTitle sub="Annual average employment, NAICS 221111, by ownership (BLS QCEW). Ownership series are shown side by side and never summed. The 2024 federal drop is in the published BLS data (fewer establishments coded to this industry); the source does not explain it, so treat it as a series break, not a measured change in jobs." action={<Link className="link text-sm" href="/economy">Economy</Link>}>Hydroelectric generation employment</CardTitle>
          <LineChart title="Hydroelectric power generation employment by ownership" unit="employees" zeroBased series={qcewSeries} source={sourceLine(qcew.provenance["bls-qcew-hydro"])} />
        </Card>
      </div>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Not available</h2>
        <p className="mb-3 text-sm text-muted">These indicators are part of the dashboard design but have no verified data loaded, or are deliberately excluded. They are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{o.not_available.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>

      <Card>
        <CardTitle sub="Which datasets feed this dashboard" action={<Link className="link text-sm" href="/data">Data and methodology</Link>}>Data coverage</CardTitle>
        <ul className="grid grid-cols-1 gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
          {o.datasets.map((d) => (
            <li key={d.slug} className="flex min-w-0 flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-line/60 py-1">
              <span className="min-w-0 truncate">{d.name}</span>
              {d.loaded ? <Badge tone="positive">{formatValue(d.row_count, undefined, { compact: false })} rows · {d.retrieved_at}</Badge> : <Badge tone={d.update_frequency === "planned" ? "neutral" : "caution"}>{d.update_frequency === "planned" ? "Planned" : "Not loaded"}</Badge>}
            </li>
          ))}
        </ul>
        <div className="mt-4"><SourceList sources={o.sector.sources} title="Sector definition sources" /></div>
      </Card>
    </div>
  );
}
