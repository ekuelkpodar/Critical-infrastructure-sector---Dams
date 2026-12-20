import type { ObservationRow } from "@atlas/types";

/** National Inventory of Dams summary categories. Keys come from the NID context-summary endpoint; the Atlas never reads hazard or EAP fields. */
export const NID_GROUPS: { id: string; title: string; sub: string }[] = [
  { id: "purpose", title: "Primary purpose", sub: "Each dam is counted once, under the purpose the owner lists first. Most large dams serve several purposes." },
  { id: "owner", title: "Owner category", sub: "Who owns the dam. Ownership and regulation differ: a private dam may be regulated by a state or by FERC." },
  { id: "type", title: "Dam type", sub: "Primary structural type. Earth embankments dominate the inventory by number." },
  { id: "height", title: "Height class", sub: "Structural height, in feet. Most inventoried dams are small." },
  { id: "year", title: "Decade completed", sub: "Year of completion as reported to the inventory. Dams without a year are counted as undetermined." },
];

const YEAR_ORDER = ["lt1900", "rg1900to1909", "rg1910to1919", "rg1920to1929", "rg1930to1939", "rg1940to1949", "rg1950to1959", "rg1960to1969", "rg1970to1979", "rg1980to1989", "rg1990to1999", "gt1999", "undetermined"];
const HEIGHT_ORDER = ["lt25ft", "rg25to50ft", "rg51to100ft", "gt100ft", "undetermined"];

/** Short label: "Dam type: Earth" becomes "Earth". */
export const nidLabel = (r: { entity_label?: string | null; entity_key: string }) => (r.entity_label ?? r.entity_key).replace(/^[^:]+:\s*/, "");

/** Rows of one category group for one region, in a natural order (chronological for decades and heights, largest first otherwise). */
export function nidGroup(rows: ObservationRow[], group: string, region = "US"): ObservationRow[] {
  const pre = `nid:${group}/`;
  const sel = rows.filter((r) => r.metric === "dam-count" && r.region === region && r.entity_key.startsWith(pre));
  const order = group === "year" ? YEAR_ORDER : group === "height" ? HEIGHT_ORDER : null;
  if (order) return sel.sort((a, b) => order.indexOf(a.entity_key.slice(pre.length)) - order.indexOf(b.entity_key.slice(pre.length)));
  return sel.sort((a, b) => (b.value ?? -1) - (a.value ?? -1));
}

/** Compact axis label for decade and height buckets, used on chart axes only; tables keep the source label. */
export const nidAxisLabel = (r: { entity_label?: string | null; entity_key: string }) =>
  nidLabel(r).replace(/^Before 1900$/, "<1900").replace(/^2000 or later$/, "2000+").replace(/^Undetermined$/, "Unknown");
