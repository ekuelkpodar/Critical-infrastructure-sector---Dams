import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Materials", description: "The materials dams are built from and work with - water, concrete, earth and rock fill, steel, geosynthetics, sediment - and why each matters for performance and durability." };

export default async function Page() {
  const list = await getList("materials");
  return (
    <div>
      <PageHeader title="Materials" crumbs={crumbsFor("/materials")} badges={<Badge>{list.count} materials</Badge>} description="The materials dams are built from and work with - water, concrete, earth and rock fill, steel, geosynthetics, sediment - and why each matters for performance and durability." />
      
      <ContentBrowser items={list.items} noun="materials" />
    </div>
  );
}
