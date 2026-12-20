import type { Metadata } from "next";
import Link from "next/link";
import { Badge, Callout, Card } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Engineering Encyclopedia", description: "Plain-language explanations of dam and hydropower engineering: dam types, spillways, seepage and internal erosion, turbines, sediment, hydrology and dam safety concepts." };

export default async function Encyclopedia({ searchParams }: { searchParams: Promise<{ topic?: string }> }) {
  const [{ topic }, list, topics] = await Promise.all([searchParams, getList("encyclopedia_entries"), getList("encyclopedia_topics")]);
  return (
    <div className="space-y-5">
      <PageHeader title="Engineering Encyclopedia" crumbs={crumbsFor("/encyclopedia")} badges={<><Badge>{list.count} concepts</Badge><Badge>{topics.count} topics</Badge></>}
        description="How dams and hydropower work, in plain language: what each concept is, how it works, why it matters for safety and performance, and common misconceptions. Search by name or synonym, or browse by topic." />
      <Callout title="Educational scope">Entries explain general engineering principles. They describe no specific dam, its condition or its vulnerabilities, and they are not design guidance: engineering decisions rely on qualified engineers and the governing federal and state criteria.</Callout>
      {topics.items.length > 0 && (
        <section aria-label="Topics" className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
          {topics.items.map((t) => (
            <Link key={t.slug} href={`/encyclopedia?topic=${t.slug}`} className={`block rounded-lg border p-3 text-sm hover:border-accent ${topic === t.slug ? "border-accent bg-accent-soft" : "border-line bg-surface"}`}>
              <span className="font-medium">{t.name}</span>
              <span className="mt-1 line-clamp-2 block text-xs text-muted">{t.summary}</span>
            </Link>
          ))}
        </section>
      )}
      <ContentBrowser key={topic ?? "all"} items={list.items} noun="concepts" initial={topic ? { topics: topic } : {}}
        facets={[{ key: "topics", label: "Topic", values: topics.items.map((t) => ({ value: t.slug, label: t.name })) }]} />
      {list.count === 0 && <Card><p className="text-sm text-muted">No encyclopedia entries are published in this database.</p></Card>}
    </div>
  );
}
