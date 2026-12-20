import Link from "next/link";
import { Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("encyclopedia_entries", (await params).slug); }

export default async function Concept({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="encyclopedia_entries" slug={slug} moduleHref="/encyclopedia"
    order={["definition", "how_it_works", "why_it_matters", "where_you_see_it", "safety_and_performance", "common_misconceptions"]}
    aside={(d) => (
      <Card>
        <h2 className="mb-2 text-base font-semibold">At a glance</h2>
        <DefinitionList items={[["Also called", (d.synonyms ?? []).length ? d.synonyms.join(", ") : null], ["Category", d.category]]} />
        {(d.topic_names ?? []).length > 0 && (
          <>
            <h3 className="mb-1.5 mt-3 text-sm font-semibold">Topics</h3>
            <ul className="flex flex-wrap gap-1.5">
              {d.topic_names.map((t: any) => <li key={t.slug}><Link href={`/encyclopedia?topic=${t.slug}`} className="rounded-full border border-line px-2.5 py-0.5 text-sm hover:border-accent">{t.name}</Link></li>)}
            </ul>
          </>
        )}
      </Card>
    )} />;
}
