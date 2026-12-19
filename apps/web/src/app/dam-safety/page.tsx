import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";
import { BowTie, HierarchyOfControls, ProtectionLayers, SwissCheese } from "@/components/SafetyDiagrams";

export const metadata: Metadata = { title: "Dam Safety", description: "How dam owners, regulators and engineers keep dams performing safely: programmes, inspections, failure-mode analysis, monitoring, emergency action plans and learning from failures." };
export default function Page() {
  return <Library href="/dam-safety" table="safety_controls" title="Dam Safety" noun="topics"
    description="Dam safety is the discipline of keeping a dam performing as designed for its whole life, through engineering, inspection, monitoring, operations, emergency planning and regulation. Start with four ideas, then explore each topic."
    notice={<Callout title="Prevention-focused">This module explains how dam failures are prevented and consequences reduced. It contains no information about any real dam's condition or vulnerabilities, and nothing on how to cause a failure.</Callout>}
    before={() => <section aria-label="Core concepts" className="grid gap-5 lg:grid-cols-2"><SwissCheese /><BowTie /><ProtectionLayers /><HierarchyOfControls /></section>} />;
}
