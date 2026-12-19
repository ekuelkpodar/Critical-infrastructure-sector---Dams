import Link from "next/link";
import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Regulatory Intelligence", description: "Laws, regulations, programs, standards and guidance relevant to the dams sector, each with its current status, issuing authority and official source." };
const TYPES = [["law", "Law"], ["regulation", "Regulation"], ["program", "Program"], ["voluntary_standard", "Voluntary standard"], ["guidance", "Guidance"]];
export default function Page() {
  return <Library href="/regulations" table="regulatory_documents" title="Regulatory Intelligence" noun="documents" metaKeys={[{ key: "issuing_authority", tone: "neutral" }]}
    facets={[{ key: "doc_type", label: "Type", values: TYPES.map(([value, label]) => ({ value, label })) }, { key: "category", label: "Area" }]}
    description="The laws, regulations, programs, voluntary standards and guidance that shape dam safety, hydropower licensing, security and environmental protection. Every entry records its current status and when that status was last verified."
    notice={<>
      <Callout title="Who regulates a dam depends on who owns it">States regulate most dams in the United States under their own laws. FERC regulates the safety of non-federal hydropower projects it licenses, federal agencies such as USACE and Reclamation oversee their own dams, and the National Dam Safety Program coordinates and supports all of them. <Link className="link" href="/regulations/state-dam-safety-laws">State dam safety laws</Link> · <Link className="link" href="/regulations/ferc-part-12">FERC Part 12</Link> · <Link className="link" href="/regulations/national-dam-safety-program-act">National Dam Safety Program Act</Link>.</Callout>
      <Callout tone="caution" title="Not legal advice">Summaries are educational. Standards are described, not reproduced. Nothing in the Atlas determines whether an organisation complies with any requirement.</Callout>
    </>} />;
}
