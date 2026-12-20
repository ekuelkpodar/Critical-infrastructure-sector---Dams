"use client";
import { useMemo } from "react";
import Link from "next/link";
import type { AtlasRow, Observation } from "@atlas/types";
import { Badge, Button, Callout, Card, CardTitle, DataTable, EmptyState, ErrorState, Loading, ProvenanceDetails, Select, formatValue, suppressionLabel } from "@atlas/ui";
import { ChoroplethMap, downloadBlob, toCsv } from "@atlas/visualizations";
import { LineChart } from "@/components/charts";
import { useApi } from "@/lib/client";
import { useUrlState } from "@/lib/urlstate";

type Layer = { metric: string; name: string; unit: string; domain: string; definition: string; limitations: string | null; periods: string[]; entities: { key: string; label: string }[]; derived?: boolean };
type Options = { layers: Layer[]; derived: Layer[]; geography: string; planned_layers: string[] };
type Data = { metric: any; period: string; entity: { key: string; label: string }; rows: AtlasRow[]; national: AtlasRow | null; coverage: string | null; provenance: any; derived: boolean; diverging: boolean };

export function AtlasExplorer() {
  const [s, set] = useUrlState({ metric: "dam-count", entity: "nid:total", period: "", base: "", state: "" });
  const opts = useApi<Options>("/atlas/options");
  const isDerived = !!opts.data?.derived.some((l) => l.metric === s.metric);
  const layer = isDerived ? opts.data?.derived.find((l) => l.metric === s.metric) : opts.data?.layers.find((l) => l.metric === s.metric);
  const period = layer ? (layer.periods.includes(s.period) ? s.period : layer.periods[layer.periods.length - 1]) : "";
  const entity = layer ? (layer.entities.some((e) => e.key === s.entity) ? s.entity : layer.entities.find((e) => e.key === "nid:total" || e.key === "eia:hydro-conventional")?.key ?? layer.entities[0]?.key ?? "") : s.entity;
  const ready = !!layer && !!period && !!entity;
  const data = useApi<Data>(ready ? `/atlas/data?metric=${s.metric}&entity=${encodeURIComponent(entity)}&period=${period}` : null);
  const region = useApi<any>(s.state ? `/atlas/region/${s.state}` : null);

  const ranked = useMemo(() => (data.data ? [...data.data.rows].filter((r) => r.value !== null).sort((a, b) => (b.value as number) - (a.value as number)) : []), [data.data]);
  const missing = data.data ? data.data.rows.filter((r) => r.value === null).length : 0;
  const unit = data.data?.metric.unit ?? layer?.unit ?? "";

  if (opts.loading) return <Loading label="Loading map layers" />;
  if (opts.error || !opts.data) return <ErrorState message={opts.error ?? "No layers available"} onRetry={opts.reload} />;
  const allLayers = [...opts.data.layers, ...opts.data.derived];
  if (!allLayers.length) return <EmptyState title="No geographic data is loaded">Run the ingestion commands in the README to load state-level statistics.</EmptyState>;
  const groups = [["infrastructure", "Dam inventory (NID)"], ["production", "Hydropower (EIA)"], ["economic", "Economy"]] as const;

  function exportCsv() {
    if (!data.data) return;
    const d = data.data;
    downloadBlob(`atlas-${s.metric}-${d.period.replace("/", "-")}.csv`, new Blob([toCsv(["state_fips", "state", "value", "unit", "suppression_status", "source_flag", "period", "category", "source"],
      d.rows.map((r) => [r.code, r.name, r.value, unit, r.suppression_status, r.quality_flag, d.period, d.entity.label, d.provenance?.source?.name]))], { type: "text/csv" }));
  }

  return (
    <div className="space-y-5">
      <Card className="no-print">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <label className="flex flex-col gap-1 text-xs font-medium text-muted">Layer
            <select className="w-full rounded-md border border-line bg-surface px-2.5 py-1.5 text-sm font-normal text-fg" value={s.metric} onChange={(e) => set({ metric: e.target.value, period: "", entity: "" })}>
              {groups.map(([dom, label]) => <optgroup key={dom} label={label}>{allLayers.filter((l) => l.domain === dom).map((l) => <option key={l.metric} value={l.metric}>{l.name}</option>)}</optgroup>)}
            </select>
          </label>
          <Select label="Category" value={entity} onChange={(v) => set({ entity: v })} options={(layer?.entities ?? []).map((e) => ({ value: e.key, label: entityLabel(e) }))} />
          <Select label="Period" value={period} onChange={(v) => set({ period: v })} options={(layer?.periods ?? []).map((p) => ({ value: p, label: p }))} />
        </div>
        {layer && <p className="mt-3 text-sm text-muted"><span className="font-medium text-fg">{layer.name}.</span> {layer.definition} {layer.limitations}</p>}
      </Card>

      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_360px]">
        <Card>
          <CardTitle sub={data.data ? `${data.data.entity.label} · ${data.data.period.replace("/", " to ")} · select a state for detail` : undefined}
            action={<Button size="sm" onClick={exportCsv} disabled={!data.data}>Download CSV</Button>}>{data.data?.metric.name ?? layer?.name ?? "Map"}</CardTitle>
          {data.loading && !data.data ? <Loading label="Loading map data" rows={2} /> : data.error ? <ErrorState message={data.error} onRetry={data.reload} />
            : data.data && <ChoroplethMap rows={data.data.rows} unit={unit} diverging={data.data.diverging} title={`${data.data.metric.name}, ${data.data.entity.label}, ${data.data.period}`} selected={s.state || null} onSelect={(code) => set({ state: code === s.state ? "" : code })} />}
          {data.data && (
            <p className="mt-2 text-xs text-muted">
              {data.data.national?.value != null && <>United States: <span className="num font-medium text-fg">{formatValue(data.data.national.value, unit)} {unit !== "USD" && unit !== "percent" ? unit : ""}</span>. </>}
              {missing > 0 && <>{missing} of {data.data.rows.length} states have no published value (withheld by the source, suppressed for small cells, or not reported) and are drawn in grey — not as zero. </>}
              Source: {data.data.provenance?.source?.publisher}, {data.data.provenance?.dataset?.name}.
            </p>
          )}
        </Card>

        <Card aria-live="polite">
          {!s.state ? (
            <>
              <CardTitle sub="Top ten states with a published value">Ranking</CardTitle>
              {ranked.length ? <ol className="space-y-1 text-sm">{ranked.slice(0, 10).map((r, i) => (
                <li key={r.code}><button type="button" className="flex w-full items-baseline gap-2 rounded px-1 py-0.5 text-left hover:bg-surface-2" onClick={() => set({ state: r.code })}>
                  <span className="num w-5 text-xs text-muted">{i + 1}</span><span className="flex-1">{r.name}</span><span className="num font-medium">{formatValue(r.value, unit)}</span>
                </button></li>))}</ol> : <p className="text-sm text-muted">No published values for this selection.</p>}
              <p className="mt-3 text-xs text-muted">Rankings describe where dams, generation or jobs are recorded. They say nothing about the risk, condition, safety or security of any dam.</p>
            </>
          ) : region.loading ? <Loading label="Loading state" rows={2} /> : region.error || !region.data ? <ErrorState message={region.error ?? "Not found"} onRetry={region.reload} /> : (
            <RegionPanel data={region.data} onClose={() => set({ state: "" })} />
          )}
        </Card>
      </div>

      {data.data && (
        <Card>
          <CardTitle sub="The same data as the map, for screen readers, sorting and checking. Empty cells are missing values.">Data table</CardTitle>
          <DataTable caption={`${data.data.metric.name} by state`} rows={data.data.rows} pageSize={51} dense initialSort={{ key: "value", dir: "desc" }} columns={[
            { key: "name", header: "State", cell: (r) => <button type="button" className="link" onClick={() => set({ state: r.code })}>{r.name}</button>, value: (r) => r.name },
            { key: "value", header: `${data.data.metric.name} (${unit})`, align: "right", cell: (r) => r.value === null ? <span className="text-muted">{suppressionLabel(r.suppression_status) || "Not available"}</span> : formatValue(r.value, unit, { compact: false }), value: (r) => r.value },
            ...(data.data.derived ? [{ key: "detail", header: "Detail" }] : []),
            { key: "quality_flag", header: "Source flag" },
          ]} />
        </Card>
      )}

      {data.data?.provenance?.source && (
        <Card>
          <CardTitle>About this layer</CardTitle>
          <div className="grid gap-4 text-sm md:grid-cols-2">
            <div className="space-y-2">
              <p><span className="font-medium">Definition. </span>{data.data.metric.definition}</p>
              {data.data.coverage && <p><span className="font-medium">Coverage. </span>{data.data.coverage}</p>}
              <p><span className="font-medium">Source. </span><a className="link" href={data.data.provenance.source.url} target="_blank" rel="noreferrer noopener">{data.data.provenance.source.name}</a>, {data.data.provenance.source.publisher}. Retrieved {data.data.provenance.version.retrieved_at}; last verified {data.data.provenance.version.last_verified ?? "not yet"}.</p>
            </div>
            <div className="space-y-2">
              {data.data.provenance.dataset.methodology && <p><span className="font-medium">Methodology. </span>{data.data.provenance.dataset.methodology}</p>}
              <p><span className="font-medium">Limitations. </span>{[data.data.metric.limitations, data.data.provenance.dataset.limitations].filter(Boolean).join(" ")}</p>
            </div>
          </div>
        </Card>
      )}

      <Callout title="Disclosure controls on this map">
        {opts.data.geography} Values the source withholds stay withheld. Inventory layers are counts only: the Atlas never maps individual dams, hazard classes or condition ratings. Layers planned but not yet available: {opts.data.planned_layers.join("; ")}.
      </Callout>
    </div>
  );
}

/** "Owner category: Private" reads better in a select than the raw key; NAICS keys keep their code. */
function entityLabel(e: { key: string; label: string }) {
  if (e.key.startsWith("naics:")) return `${e.key.replace("naics:", "").replace("/own:", " · own ")} ${e.label}`;
  return e.label;
}

function RegionPanel({ data, onClose }: { data: any; onClose: () => void }) {
  const head: Observation[] = data.headline;
  const hist = data.history.filter((h: any) => ["net-generation", "nameplate-capacity"].includes(h.metric) && !h.name.includes("pumped"));
  return (
    <div>
      <div className="mb-2 flex items-start justify-between gap-2">
        <div><h2 className="text-base font-semibold">{data.region.name}</h2><p className="text-xs text-muted">{data.region.census_region} census region · dams and hydropower</p></div>
        <Button size="sm" variant="ghost" onClick={onClose}>Back to ranking</Button>
      </div>
      <dl className="divide-y divide-line text-sm">
        {head.map((o) => (
          <div key={o.id} className="flex items-baseline justify-between gap-3 py-1.5">
            <dt className="text-muted">{o.metric.name} <span className="text-xs">({o.period})</span></dt>
            <dd className="num text-right font-medium">{o.value === null ? <span className="font-normal text-muted">{suppressionLabel(o.suppression_status) || "Not available"}</span> : <>{formatValue(o.value, o.unit)} {o.unit !== "USD" ? <span className="text-xs font-normal text-muted">{o.unit}</span> : null}</>}</dd>
          </div>
        ))}
      </dl>
      {data.composition.length > 0 && (
        <div className="mt-4">
          <h3 className="text-sm font-semibold">{data.composition_label} ({data.composition[0].period})</h3>
          <ul className="mt-1 space-y-0.5 text-sm">
            {data.composition.map((c: any) => (
              <li key={c.entity_key} className="flex items-baseline justify-between gap-3"><span className="min-w-0 truncate">{c.label.replace(/^[^:]+:\s*/, "")}</span>
                <span className="num">{c.value === null ? <span className="text-muted">withheld</span> : c.value.toLocaleString()}</span></li>
            ))}
          </ul>
          <Link className="link mt-1 inline-block text-sm" href={`/inventory?region=${data.region.code}`}>Full inventory breakdown for {data.region.name}</Link>
        </div>
      )}
      {hist.map((h: any) => h.series.filter((p: any) => p.value !== null).length > 1 && (
        <div key={h.metric} className="mt-4"><LineChart title={`${h.name}, ${data.region.name}`} unit={h.unit} height={150} series={[{ name: h.name, data: h.series.map((p: any) => [p.period, p.value]) }]} /></div>
      ))}
      {head[0] && <details className="mt-3 text-sm"><summary className="cursor-pointer font-medium text-accent">Definition and source</summary><div className="mt-2"><ProvenanceDetails o={head.find((o) => o.metric.slug === "dam-count") ?? head[0]} /></div></details>}
      <p className="mt-3 text-xs text-muted">{data.note}</p>
    </div>
  );
}
