import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "Production Statistics", description: "National and state production indicators for hydropower: net generation, nameplate and summer capacity and generating plants for conventional hydroelectric and pumped storage, each as dated observations." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Production Statistics" crumbs={crumbsFor("/statistics")} badges={<Badge tone="accent">Public statistics</Badge>} description="National and state production indicators for hydropower: net generation, nameplate and summer capacity and generating plants for conventional hydroelectric and pumped storage, each as dated observations." />
      <div className="mb-5"><Callout title="What is and is not here">Loaded: EIA state historical tables for net generation and existing capacity (conventional hydroelectric, pumped storage and all sources, 1990 onward). Not loaded: monthly generation, plant-level data (deliberately), reservoir storage and water-supply deliveries. Inventory counts of dams are on the <Link className="link" href="/inventory">Dam Inventory</Link> page.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["production"]} defaultMetric="net-generation" /></Suspense>
    </div>
  );
}
