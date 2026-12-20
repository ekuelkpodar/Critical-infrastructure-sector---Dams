import Link from "next/link";
import { notFound } from "next/navigation";
import type { Metadata } from "next";
import type { Observation } from "@atlas/types";
import { Badge, Card, CardTitle, SourceList, StatCard } from "@atlas/ui";
import { LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { apiOrNull } from "@/lib/api";
import { sourceLine } from "@/lib/series";

type P = { params: Promise<{ code: string }> };
type Stat = { metric: string; dataset: string; entity_label: string | null; latest: Observation; series: { period: string; value: number | null }[] };
const OWN: [string, string, number][] = [["/own:1", "Federal government", 0], ["/own:5", "Private", 1], ["/own:3", "Local government", 2], ["/own:2", "State government", 3]];
const get = (code: string) => apiOrNull<any>(`/industries/${encodeURIComponent(code)}`);
export async function generateMetadata({ params }: P): Promise<Metadata> {
  const d = await get((await params).code).catch(() => null);
  return d ? { title: `NAICS ${d.code} ${d.title}`, description: d.description } : { title: "Not found" };
}

export default async function Industry({ params }: P) {
  const d = await get((await params).code);
  if (!d) notFound();
  const stats: Stat[] = d.statistics;
  const head = stats.filter((s) => s.dataset === "census-cbp-dams" && ["establishments", "employment", "annual-payroll"].includes(s.metric));
  const qcew = stats.filter((s) => s.dataset === "bls-qcew-hydro");
  const qcewSeries = (metric: string) => OWN.map(([suffix, name, slot]) => {
    const st = qcew.find((s) => s.metric === metric && s.latest.entity.key.endsWith(suffix));
    return st ? { name, slot, data: st.series.map((p) => [p.period, p.value] as [string, number | null]) } : null;
  }).filter(Boolean) as { name: string; slot: number; data: [string, number | null][] }[];
  const qcewEmp = qcewSeries("employment"), qcewPay = qcewSeries("average-annual-pay");
  const qcewSrc = qcew[0] ? sourceLine(qcew[0].latest) : undefined;
  return (
    <div className="space-y-6">
      <PageHeader title={`${d.code} ${d.title}`} description={d.description} crumbs={[...crumbsFor("/ecosystem", "x").slice(0, 3), { href: "/industries", label: "Industry Classification" }, ...d.ancestors.slice(1).map((a: any) => ({ href: `/industries/${a.code}`, label: a.code })), { label: d.code }]}
        badges={<><Badge tone="accent">{d.classification_system.replace("NAICS", "NAICS ")}</Badge><Badge>{d.level}-digit {d.level === 3 ? "subsector" : d.level === 4 ? "industry group" : "industry"}</Badge></>} />
      {head.length > 0 ? (
        <section aria-label="Key statistics" className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {head.map((s) => <StatCard key={`${s.metric}-${s.dataset}`} kpi={{ id: s.metric, label: `${s.latest.metric.name} (private, CBP)`, group: "", note: "County Business Patterns covers private establishments only.", observation: s.latest }} />)}
        </section>
      ) : <Card><p className="text-sm text-muted">No statistics are loaded for this category. Detailed six-digit industries are often outside the loaded extracts; this is missing data, not zero.</p></Card>}
      <div className="grid gap-5 xl:grid-cols-2">
        {qcewEmp.length > 0 && <Card><CardTitle sub="Annual average employment by ownership (QCEW). Each ownership is its own series; they are not summed.">Employment by ownership</CardTitle><LineChart title={`Employment by ownership, NAICS ${d.code}`} unit="employees" zeroBased series={qcewEmp} source={qcewSrc} /></Card>}
        {qcewPay.length > 0 && <Card><CardTitle sub="Average annual pay by ownership, current dollars (QCEW). Values withheld by BLS appear as gaps.">Average annual pay</CardTitle><LineChart title={`Average annual pay by ownership, NAICS ${d.code}`} unit="USD" series={qcewPay} source={qcewSrc} /></Card>}
      </div>
      <div className="grid gap-5 lg:grid-cols-3">
        <Card>
          <h2 className="mb-2 text-base font-semibold">Example activities</h2>
          {d.examples?.length ? <ul className="list-disc space-y-1 pl-5 text-sm">{d.examples.map((e: string) => <li key={e}>{e}</li>)}</ul> : <p className="text-sm text-muted">No examples recorded.</p>}
          {d.segments.length > 0 && <p className="mt-3 text-sm">Deep dive: {d.segments.map((s: any) => <Link key={s.slug} className="link" href={s.route}>{s.name}</Link>)}</p>}
          {d.has_state_data && <p className="mt-2 text-sm"><Link className="link" href={`/atlas?entity=naics:${d.code}`}>See this industry on the map</Link></p>}
        </Card>
        <Card>
          <h2 className="mb-2 text-base font-semibold">{d.children.length ? "Categories within" : "Position in the taxonomy"}</h2>
          {d.children.length ? <ul className="space-y-1.5 text-sm">{d.children.map((c: any) => <li key={c.code}><Link className="link" href={`/industries/${c.code}`}><span className="font-mono">{c.code}</span> {c.title}</Link></li>)}</ul>
            : <p className="text-sm text-muted">This is the most detailed level. Parent: {d.ancestors.length ? <Link className="link" href={`/industries/${d.ancestors.at(-1).code}`}>{d.ancestors.at(-1).code} {d.ancestors.at(-1).title}</Link> : "none"}.</p>}
        </Card>
        <Card>
          <h2 className="mb-2 text-base font-semibold">What these statistics cover</h2>
          <ul className="list-disc space-y-1 pl-5 text-sm">
            <li>County Business Patterns counts private establishments with paid employees, as of mid-March.</li>
            <li>The Quarterly Census of Employment and Wages counts jobs covered by unemployment insurance, including federal, state and local government, as annual averages.</li>
            <li>An industry code describes an establishment&apos;s main activity. It is not a count of dams, plants or projects.</li>
          </ul>
        </Card>
      </div>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
