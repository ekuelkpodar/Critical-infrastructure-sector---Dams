import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IndustryTable } from "@/components/tables";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Industry Classification", description: "The NAICS industries that official statistics use to measure dams-related activity - hydroelectric generation, water supply and irrigation, dam construction, engineering services and equipment - with establishment counts." };

const CORE = ["221111", "22111", "221310", "237990", "541330"];

export default async function Industries() {
  const d = await api<any>("/industries");
  const groups = CORE.map((c) => d.industries.find((i: any) => i.code === c)).filter((i: any) => i && i.establishments != null);
  return (
    <div className="space-y-6">
      <PageHeader title="Industry Classification" crumbs={crumbsFor("/ecosystem", "Industry Classification")} badges={<><Badge tone="accent">NAICS 2022</Badge><Badge>{d.industries.length} categories</Badge></>}
        description="No single industry code covers dams. These are the NAICS categories official statistics use for the activities around them: generating hydroelectric power, supplying water, building heavy civil works, engineering, and making turbines, generators and instruments." />
      <Callout title="Read the scope of each code">{d.note}</Callout>
      <Card>
        <CardTitle sub={`Private establishments with paid employees, ${d.establishments_period} (County Business Patterns). Each bar is its own count; codes overlap in scope and are never added together. Select a bar to open the industry.`}>Measurable industries compared</CardTitle>
        <BarChart title={`Establishments in dams-related industries, ${d.establishments_period}`} unit="establishments" horizontal labels categories={groups.map((g: any) => `${g.code} ${g.title.replace(/ \(.*\)$/, "")}`)}
          series={[{ name: "Establishments", data: groups.map((g: any) => g.establishments) }]} links={groups.map((g: any) => `/industries/${g.code}`)} source={sourceLine(d.establishments_provenance)} />
      </Card>
      <Card>
        <CardTitle sub="Sortable. A dash means the count is not in the loaded extract — it does not mean zero.">Full taxonomy</CardTitle>
        <IndustryTable rows={d.industries} period={d.establishments_period} />
      </Card>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
