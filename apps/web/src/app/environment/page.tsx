import Link from "next/link";
import { notFound } from "next/navigation";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList } from "@atlas/ui";
import { DetailSections, LinkCard, RecordMeta, RelatedPanel, getDetail, getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Environmental Stewardship", description: "How dams affect rivers and how owners, regulators and scientists reduce those effects: fish passage, environmental flows, water temperature and quality, sediment, dam removal and licensing conditions." };

const NOT_LOADED = [
  { label: "Dam removals per year", reason: "Not ingested. Removal tallies are compiled by non-governmental organisations; their methods and reuse terms have not been reviewed." },
  { label: "Fish passage facilities", reason: "Not ingested. No national, aggregated public series has been verified, and site-level inventories are outside the Atlas disclosure policy." },
  { label: "Reservoir water-quality indicators", reason: "Not ingested. Water-quality monitoring is site-specific; the Atlas does not publish below state level." },
  { label: "Reservoir greenhouse-gas emissions", reason: "Not shown. Estimates vary widely by method and are an open research area rather than an official statistic." },
];

export default async function Environment() {
  const [d, concepts, regs] = await Promise.all([
    getDetail("segments", "environmental-stewardship"),
    getList("encyclopedia_entries", "?topic=environmental-engineering"),
    getList("regulatory_documents", "?category=Environmental%20law"),
  ]);
  if (!d) notFound();
  return (
    <article className="space-y-6">
      <PageHeader title="Environmental Stewardship" crumbs={crumbsFor("/environment")} description={d.summary}
        badges={<><RecordMeta d={d} /><Badge tone="accent">Educational</Badge></>} />
      <Callout title="Balancing purposes">
        Dams store water, generate electricity, reduce floods and support navigation and recreation, and they also change rivers: flow timing, temperature, sediment and the movement of fish. Stewardship is about understanding those trade-offs and the tools used to manage them. Nothing here rates or ranks the environmental performance of any real dam.
      </Callout>

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div className="space-y-5">
          <Card><DetailSections details={d.details} order={["what_it_is", "why_it_matters", "major_product_families", "value_chain", "key_uses", "trends", "sustainability"]} /></Card>
          {concepts.items.length > 0 && (
            <section aria-labelledby="concepts">
              <h2 id="concepts" className="mb-3 text-lg font-semibold">Key concepts</h2>
              <div className="grid gap-3 sm:grid-cols-2">
                {concepts.items.map((c) => <LinkCard key={c.slug} href={c.route ?? `/encyclopedia/${c.slug}`} title={c.name}>{c.summary}</LinkCard>)}
              </div>
            </section>
          )}
          <RelatedPanel related={d.related} graphKey={d.key} />
        </div>
        <aside className="space-y-4">
          <Card>
            <CardTitle>Keep exploring</CardTitle>
            <ul className="space-y-1.5 text-sm">
              <li><Link className="link" href="/graph?path=rivers-and-fish">Guided path: rivers, fish and stewardship</Link></li>
              <li><Link className="link" href="/dam-safety/rehabilitation-and-removal">Rehabilitation and removal decisions</Link></li>
              <li><Link className="link" href="/simulation?model=sediment-and-maintenance">Simulate sediment and maintenance in a fictional reservoir</Link></li>
              <li><Link className="link" href="/academy/rivers-reservoirs-and-the-environment">Course: rivers, reservoirs and the environment</Link></li>
              <li><Link className="link" href="/research">Research on fish passage, sediment and dam removal</Link></li>
            </ul>
          </Card>
          {regs.items.length > 0 && (
            <Card>
              <CardTitle>Environmental laws and programmes</CardTitle>
              <ul className="space-y-1.5 text-sm">{regs.items.map((r) => <li key={r.slug}><Link className="link" href={r.route ?? `/regulations/${r.slug}`}>{r.name}</Link></li>)}</ul>
            </Card>
          )}
          <Card><SourceList sources={d.sources} /></Card>
        </aside>
      </div>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Environmental statistics not available</h2>
        <p className="mb-3 text-sm text-muted">No verified, state-level environmental series for dams is loaded yet. These indicators are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{NOT_LOADED.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>
    </article>
  );
}
