import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Dam and Project Types", description: "Educational profiles of the kinds of dams and water-control projects in the dams sector: what each type is for, how it works and how safety, security and environmental stewardship apply." };

export default async function Page() {
  const list = await getList("facility_types");
  return (
    <div>
      <PageHeader title="Dam and Project Types" crumbs={crumbsFor("/facilities")} badges={<Badge>{list.count} types</Badge>} description="Educational profiles of the kinds of dams and water-control projects in the dams sector: what each type is for, how it works and how safety, security and environmental stewardship apply." />
      <div className="mb-4"><Callout title="Generic types, not real sites">Every profile describes a category of dam or project. The Atlas does not map, list or describe individual dams, their locations, condition, hazard classification, layouts or security.</Callout></div>
      <ContentBrowser items={list.items} noun="types" />
    </div>
  );
}
