import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "Economic Intelligence", description: "Establishments, employment, wages and payroll for hydroelectric power generation, water supply and irrigation systems, dam construction and engineering services." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Economic Intelligence" crumbs={crumbsFor("/economy")} badges={<Badge tone="accent">Public statistics</Badge>} description="Establishments, employment, wages and payroll for hydroelectric power generation, water supply and irrigation systems, dam construction and engineering services." />
      <div className="mb-5"><Callout title="Choose the right dataset">The same indicator can come from programs that measure differently — for example employment from County Business Patterns (private establishments, mid-March) and from the Quarterly Census of Employment and Wages (annual average, by ownership including federal, state and local government). Federal agencies such as USACE, Reclamation and TVA are large employers that CBP does not count. Pick one dataset at a time; the Atlas does not splice them, and ownership series are never summed.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["economic"]} defaultMetric="employment" /></Suspense>
    </div>
  );
}
