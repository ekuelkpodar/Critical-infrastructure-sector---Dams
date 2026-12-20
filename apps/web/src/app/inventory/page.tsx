import Link from "next/link";
import type { Metadata } from "next";
import type { Observation } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, StatCard, formatValue } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api, apiOrNull } from "@/lib/api";
import { NID_GROUPS, nidAxisLabel, nidGroup, nidLabel } from "@/lib/nid";
import { getObs, sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Dam Inventory", description: "National and state summaries of the National Inventory of Dams: purpose, ownership, type, height and age. Counts only; no individual dams, locations, hazard classes or condition ratings." };

type AtlasRow = { code: string; abbrev: string; name: string; value: number | null };

export default async function Inventory({ searchParams }: { searchParams: Promise<{ region?: string }> }) {
  const { region: raw } = await searchParams;
  const opts = await api<{ layers: { metric: string; periods: string[] }[] }>("/atlas/options");
  const period = opts.layers.find((l) => l.metric === "dam-count")?.periods.at(-1);
  const states = period ? await apiOrNull<{ rows: AtlasRow[]; national: AtlasRow | null; provenance: any }>(`/atlas/data?metric=dam-count&entity=nid:total&period=${period}`) : null;
  const stateRows = (states?.rows ?? []).slice().sort((a, b) => a.name.localeCompare(b.name));
  const region = raw && stateRows.some((r) => r.code === raw) ? raw : "US";
  const regionName = region === "US" ? "United States" : stateRows.find((r) => r.code === region)!.name;
  const [nid, head] = await Promise.all([
    getObs(`dataset=usace-nid-summaries&region=${region}&metric=dam-count&limit=500`),
    apiOrNull<{ headline: Observation[] }>(`/atlas/region/${region}`),
  ]);
  const src = sourceLine(nid.provenance["usace-nid-summaries"]);
  const total = nid.rows.find((r) => r.entity_key === "nid:total");
  const top = (states?.rows ?? []).filter((r) => r.value != null).sort((a, b) => (b.value as number) - (a.value as number)).slice(0, 15);

  if (!total) {
    return (
      <div className="space-y-6">
        <PageHeader title="Dam Inventory" crumbs={crumbsFor("/inventory")} description="Summaries of the National Inventory of Dams." />
        <Callout tone="caution" title="No inventory data loaded">The National Inventory of Dams snapshot is not loaded in this database{region !== "US" ? ` for ${regionName}` : ""}. Run <code>uv run atlas seed</code> to load the published snapshot. Nothing is shown in its place.</Callout>
      </div>
    );
  }

  const KPI: [string, string, string, string | null][] = [
    ["dam-count", "nid:total", `Dams in the inventory, ${regionName}`, "A listing count. It says nothing about the safety or condition of any dam."],
    ["dam-average-age", "nid:total", "Average age of inventoried dams", "Dams without a completion year are excluded by the source."],
    ["dam-count", "nid:owned/federal", "Federally owned dams", null],
    ["dam-count", "nid:height/gt100ft", "Dams taller than 100 feet", null],
  ];
  const cards = KPI.map(([mt, key, label, note]) => {
    const o = (head?.headline ?? []).find((h: Observation) => h.metric.slug === mt && h.entity.key === key);
    return o ? <StatCard key={`${mt}-${key}`} kpi={{ id: `${mt}-${key}`, label, group: "", note, observation: o }} /> : null;
  });

  return (
    <div className="space-y-6">
      <PageHeader title="Dam Inventory" crumbs={crumbsFor("/inventory")}
        description={<>Aggregate counts from the U.S. Army Corps of Engineers National Inventory of Dams (NID), for the nation and each state. The Atlas reads only the inventory&apos;s published summary counts: it never requests, stores or shows individual dams, their names, locations, hazard potential or condition.</>}
        badges={<><Badge tone="accent">Public statistics</Badge><Badge>As of {total.period}</Badge><Badge>{regionName}</Badge></>} />

      <form method="get" className="flex flex-wrap items-end gap-2" aria-label="Choose a geography">
        <label className="text-sm font-medium">Geography
          <select name="region" defaultValue={region} className="ml-2 rounded-md border border-line bg-surface px-2.5 py-1.5 text-sm font-normal">
            <option value="US">United States</option>
            {stateRows.map((r) => <option key={r.code} value={r.code}>{r.name}</option>)}
          </select>
        </label>
        <button type="submit" className="rounded-md border border-line bg-surface-2 px-3 py-1.5 text-sm font-medium hover:bg-surface">Show</button>
        {region !== "US" && <Link className="link text-sm" href="/inventory">Back to national</Link>}
      </form>

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{cards}
      </div>

      <Callout tone="caution" title="What these counts do not show">
        The NID lists dams that meet federal criteria for height, storage or potential consequences; it is not every barrier in every stream. Owners and states update records on their own schedules. The Atlas does not publish counts by hazard potential or condition: a hazard class describes what could happen downstream if a dam failed, not how likely that is, and the policy here is to leave such classifications out entirely.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2">
        {NID_GROUPS.map((g) => {
          const rows = nidGroup(nid.rows, g.id, region);
          if (!rows.length) return null;
          const chrono = g.id === "year" || g.id === "height";
          return (
            <Card key={g.id}>
              <CardTitle sub={g.sub}>{g.title}, {regionName}</CardTitle>
              <BarChart title={`Dams by ${g.title.toLowerCase()}, ${regionName}`} unit="dams" horizontal={!chrono} labels={!chrono} height={chrono ? 300 : Math.max(220, rows.length * 26)}
                categories={rows.map(chrono ? nidAxisLabel : nidLabel)} series={[{ name: "Dams", data: rows.map((r) => r.value) }]} source={src} />
            </Card>
          );
        })}
        {region === "US" && top.length > 0 && (
          <Card>
            <CardTitle sub="States with the most inventoried dams. Size of the inventory reflects geography and history, not risk." action={<Link className="link text-sm" href={`/atlas?metric=dam-count&entity=nid:total`}>Open on the map</Link>}>Dams by state</CardTitle>
            <BarChart title="Inventoried dams, top 15 states" unit="dams" horizontal labels height={420} categories={top.map((r) => r.name)} series={[{ name: "Dams", data: top.map((r) => r.value) }]} links={top.map((r) => `/inventory?region=${r.code}`)} source={sourceLine(states?.provenance)} />
          </Card>
        )}
      </div>

      <Card>
        <CardTitle sub="Every count on this page, as published">Summary table, {regionName}</CardTitle>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="border-b border-line text-left text-muted"><th className="py-1.5 pr-4 font-medium">Category</th><th className="py-1.5 pr-4 font-medium">Group</th><th className="py-1.5 text-right font-medium">Dams</th></tr></thead>
            <tbody>
              {NID_GROUPS.flatMap((g) => nidGroup(nid.rows, g.id, region).map((r) => (
                <tr key={r.entity_key} className="border-b border-line/60"><td className="py-1 pr-4">{nidLabel(r)}</td><td className="py-1 pr-4 text-muted">{g.title}</td><td className="num py-1 text-right">{formatValue(r.value, undefined, { compact: false })}</td></tr>
              )))}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-xs text-muted">Source: {src}. Categories within a group sum to the inventory total only where the source assigns every dam a value; undetermined records are shown, not hidden.</p>
      </Card>
    </div>
  );
}
