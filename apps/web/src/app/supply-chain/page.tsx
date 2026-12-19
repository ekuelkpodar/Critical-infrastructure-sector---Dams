import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { SupplyChainExplorer } from "./SupplyChainExplorer";

export const metadata: Metadata = { title: "Supply Chain Intelligence", description: "How engineering, construction and equipment supply support dam owners, and how the water, power and flood protection they provide reach other industries, shown as industry-level value chains with evidence status." };

export default async function Page() {
  const d = await api<any>("/supply-chain");
  return (
    <div>
      <PageHeader title="Supply Chain Intelligence" crumbs={crumbsFor("/supply-chain")} badges={<><Badge>{d.nodes.length} industry categories</Badge><Badge>{d.links.length} relationships</Badge><Badge tone="accent">No company-to-company links</Badge></>}
        description="How engineering firms, contractors and equipment makers support the owners and operators of dams, and how the services dams provide reach the industries that depend on them. Relationships are between industry categories, each labelled with its confidence and evidence status." />
      <Suspense fallback={<Loading />}><SupplyChainExplorer data={d} /></Suspense>
    </div>
  );
}
