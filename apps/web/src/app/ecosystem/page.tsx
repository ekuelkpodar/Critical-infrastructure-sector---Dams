import Link from "next/link";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { LinkCard } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Industry Ecosystem", description: "The structure of the dams sector: owners and operators, hydropower generation, water supply and irrigation, dam construction, engineering services, equipment makers, regulators and researchers." };

/** Industries official statistics can measure for this sector; each is shown as its own bar, never summed. */
const CORE = ["221111", "22111", "221310", "237990", "541330"];

export default async function Ecosystem() {
  const d = await api<any>("/industries");
  const core = CORE.map((c) => d.industries.find((i: any) => i.code === c)).filter(Boolean);
  const drawn = core.filter((i: any) => i.establishments != null);
  return (
    <div className="space-y-6">
      <PageHeader title="Industry Ecosystem" crumbs={crumbsFor("/ecosystem")} badges={<><Badge tone="accent">NAICS 2022</Badge><Badge>{d.industries.length} classification codes</Badge><Badge>{d.ecosystem.length} ecosystem categories</Badge></>}
        description="The dams sector is defined by assets, not by an industry code. It brings together federal, state, local, tribal and private dam owners, hydropower generators, water suppliers, engineers, contractors, equipment makers, regulators and researchers." />
      <Callout title="No NAICS code covers the dams sector">{d.note}</Callout>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
        <Card>
          <CardTitle sub={`Private establishments with paid employees, ${d.establishments_period ?? "latest year"} (County Business Patterns). Each industry is a separate count: they overlap in scope and are not added together.`}>Measurable industries in the ecosystem</CardTitle>
          {drawn.length ? <BarChart title={`Establishments in dams-related industries, ${d.establishments_period}`} unit="establishments" horizontal labels categories={drawn.map((i: any) => `${i.code} ${short(i.title)}`)}
            series={[{ name: "Establishments", data: drawn.map((i: any) => i.establishments) }]} links={drawn.map((i: any) => `/industries/${i.code}`)} source={sourceLine(d.establishments_provenance)} />
            : <p className="rounded-md bg-surface-2 p-3 text-sm text-muted">County Business Patterns is not loaded in this database.</p>}
          <p className="mt-2 text-xs text-muted">Federal agencies that own and operate many large dams (USACE, Reclamation, TVA) are government employers and are not counted by County Business Patterns; see the federal series on the <Link className="link" href="/industries/221111">hydroelectric generation</Link> page (QCEW).</p>
        </Card>
        <Card>
          <CardTitle sub="The classification codes the Atlas tracks" action={<Link className="link text-sm" href="/industries">Full taxonomy</Link>}>Industries</CardTitle>
          <ul className="divide-y divide-line">
            {core.map((g: any) => (
              <li key={g.code} className="py-2.5">
                <Link href={`/industries/${g.code}`} className="group flex items-baseline gap-3">
                  <span className="num w-14 shrink-0 font-mono text-sm text-muted">{g.code}</span>
                  <span className="min-w-0 flex-1"><span className="font-medium group-hover:text-accent">{g.title}</span><span className="line-clamp-2 block text-sm text-muted">{g.description}</span></span>
                  <span className="num shrink-0 text-sm text-muted">{g.establishments != null ? g.establishments.toLocaleString() : "—"}</span>
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      </div>
      <section aria-labelledby="wider">
        <h2 id="wider" className="text-lg font-semibold">Who makes up the dams sector</h2>
        <p className="mb-3 mt-1 max-w-[80ch] text-sm text-muted">Owners, operators, suppliers, regulators and supporting organisations. Each profile lists the NAICS codes it is cross-referenced to, where an honest match exists; many categories have none.</p>
        <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {d.ecosystem.map((e: any) => (
            <li key={e.slug}><LinkCard href={e.route} title={e.name} meta={e.crosswalk.slice(0, 4).map((c: any) => <Badge key={c.code} title={c.title}>NAICS {c.code}</Badge>)}>{e.summary}</LinkCard></li>
          ))}
        </ul>
      </section>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
const short = (t: string) => t.replace(/ \(.*\)$/, "").replace(/^(.{40}).+$/, "$1…");
