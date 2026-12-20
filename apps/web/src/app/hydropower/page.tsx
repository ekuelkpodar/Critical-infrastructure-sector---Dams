import Link from "next/link";
import { notFound } from "next/navigation";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart, LineChart } from "@/components/charts";
import { DetailSections, RecordMeta, RelatedPanel, getDetail } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { SegmentStats } from "@/components/SegmentStats";
import { api, apiOrNull } from "@/lib/api";
import { getObs, sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Hydropower", description: "How dams generate electricity and store energy: conventional hydroelectric and pumped-storage generation and capacity since 1990, the leading states, and how hydropower supports the grid." };

const SRC = { hydro: "eia:hydro-conventional", ps: "eia:pumped-storage", all: "eia:all-sources" };
type AtlasRow = { code: string; name: string; value: number | null };

export default async function Hydropower() {
  const [d, eia, opts] = await Promise.all([
    getDetail("segments", "hydropower"),
    getObs("dataset=eia-hydro-generation&region=US&limit=2000"),
    api<{ layers: { metric: string; periods: string[] }[] }>("/atlas/options"),
  ]);
  if (!d) notFound();
  const src = sourceLine(eia.provenance["eia-hydro-generation"]);
  const pick = (metric: string, key: string) => eia.rows.filter((r) => r.metric === metric && r.entity_key === key).map((r) => [r.period, r.value] as [string, number | null]);
  const years = Array.from(new Set(eia.rows.filter((r) => r.metric === "net-generation").map((r) => r.period))).sort();
  const last = years.at(-1);
  const genPeriod = opts.layers.find((l) => l.metric === "net-generation")?.periods.at(-1);
  const [states, share] = genPeriod ? await Promise.all([
    apiOrNull<{ rows: AtlasRow[]; provenance: any }>(`/atlas/data?metric=net-generation&entity=${SRC.hydro}&period=${genPeriod}`),
    apiOrNull<{ rows: AtlasRow[]; provenance: any }>(`/atlas/data?metric=hydro-share&entity=${SRC.hydro}&period=${genPeriod}`),
  ]) : [null, null];
  const topGen = (states?.rows ?? []).filter((r) => r.value != null).sort((a, b) => (b.value as number) - (a.value as number)).slice(0, 12);
  const topShare = (share?.rows ?? []).filter((r) => r.value != null).sort((a, b) => (b.value as number) - (a.value as number)).slice(0, 12);
  // Share of national generation: a ratio of two published EIA values for the same year, computed here and labelled as such.
  const hydroGen = new Map(pick("net-generation", SRC.hydro)), allGen = new Map(pick("net-generation", SRC.all));
  const shareSeries = years.map((y) => { const h = hydroGen.get(y), a = allGen.get(y); return [y, h != null && a ? Math.round((h / a) * 1000) / 10 : null] as [string, number | null]; });

  return (
    <article className="space-y-6">
      <PageHeader title="Hydropower" description={d.summary} crumbs={crumbsFor("/hydropower")} badges={<><RecordMeta d={d} />{last && <Badge tone="accent">EIA data to {last}</Badge>}</>} />
      <SegmentStats codes={d.naics ?? []} />

      <Callout tone="caution" title="Plants, generators and dams are different things">
        EIA counts plants that have hydroelectric generators; the National Inventory of Dams counts dams. Most dams have no power plant, and one plant can draw on several dams or none (run-of-river and conduit projects). The Atlas never joins the two at the level of individual sites.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2">
        <Card>
          <CardTitle sub="Annual net generation, all U.S. electric power industry. Swings track precipitation and snowpack, not capacity.">Conventional hydroelectric generation</CardTitle>
          <LineChart title="U.S. conventional hydroelectric net generation" unit="MWh" area zeroBased series={[{ slot: 0, name: "Conventional hydroelectric", data: pick("net-generation", SRC.hydro) }]} source={src} />
        </Card>
        <Card>
          <CardTitle sub="Percent of U.S. net generation from all sources, computed by the Atlas from the two EIA figures for the same year.">Hydro&apos;s share of U.S. electricity</CardTitle>
          <LineChart title="Conventional hydroelectric share of U.S. net generation" unit="percent" zeroBased series={[{ slot: 1, name: "Share of net generation", data: shareSeries }]} source={src} />
        </Card>
        <Card>
          <CardTitle sub="Nameplate capacity of generators in service, MW">Installed capacity</CardTitle>
          <LineChart title="U.S. hydroelectric and pumped-storage nameplate capacity" unit="MW" zeroBased
            series={[{ slot: 0, name: "Conventional hydroelectric", data: pick("nameplate-capacity", SRC.hydro) }, { slot: 2, name: "Pumped storage", data: pick("nameplate-capacity", SRC.ps) }]} source={src} />
        </Card>
        <Card>
          <CardTitle sub="Net generation is negative because pumping water uphill uses more electricity than releasing it returns. Pumped storage is valued for flexibility and reliability, not net energy.">Pumped storage is a net consumer, by design</CardTitle>
          <LineChart title="U.S. pumped-storage net generation" unit="MWh" area series={[{ slot: 2, name: "Pumped storage", data: pick("net-generation", SRC.ps) }]} source={src} />
        </Card>
        {topGen.length > 0 && (
          <Card>
            <CardTitle sub={`Conventional hydroelectric net generation by state, ${genPeriod}. Select a bar to open the state on the map.`} action={<Link className="link text-sm" href={`/atlas?metric=net-generation&entity=${SRC.hydro}`}>Open on the map</Link>}>Where hydropower is generated</CardTitle>
            <BarChart title={`Conventional hydroelectric net generation, top 12 states, ${genPeriod}`} unit="MWh" horizontal labels categories={topGen.map((r) => r.name)} series={[{ name: "Net generation", data: topGen.map((r) => r.value) }]}
              links={topGen.map((r) => `/atlas?metric=net-generation&entity=${SRC.hydro}&state=${r.code}`)} source={sourceLine(states?.provenance)} />
          </Card>
        )}
        {topShare.length > 0 && (
          <Card>
            <CardTitle sub={`Conventional hydro as a percent of each state's net generation, ${genPeriod}, computed by the Atlas from EIA figures.`}>Where hydropower matters most</CardTitle>
            <BarChart title={`Conventional hydro share of state net generation, top 12 states, ${genPeriod}`} unit="percent" horizontal labels categories={topShare.map((r) => r.name)} series={[{ name: "Hydro share", data: topShare.map((r) => r.value) }]} source={sourceLine(share?.provenance)} />
          </Card>
        )}
      </div>

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div className="space-y-5">
          <Card><DetailSections details={d.details} order={["what_it_is", "why_it_matters", "major_product_families", "value_chain", "key_uses", "trends", "sustainability"]} /></Card>
          <RelatedPanel related={d.related} graphKey={d.key} />
        </div>
        <aside className="space-y-4">
          <Card>
            <h2 className="mb-2 text-base font-semibold">Keep exploring</h2>
            <ul className="space-y-1.5 text-sm">
              <li><Link className="link" href="/graph?path=from-rain-to-grid">Guided path: from rain to the grid</Link></li>
              <li><Link className="link" href="/segments/pumped-storage">Pumped storage</Link></li>
              <li><Link className="link" href="/encyclopedia?topic=hydropower-equipment">Turbines and hydropower in the encyclopedia</Link></li>
              <li><Link className="link" href="/environment">Environmental stewardship: flows and fish passage</Link></li>
              <li><Link className="link" href="/simulation?model=basin-service-network">Simulate service redundancy in a fictional basin</Link></li>
            </ul>
          </Card>
          <Card><SourceList sources={d.sources} /></Card>
        </aside>
      </div>
    </article>
  );
}
