# Slug catalogue - Dams Intelligence Atlas content

Every content file uses exactly these slugs for its own items, and cross-references (`related:`, `regulations:`,
`threats_addressed:`, `topics:`, `parent:` …) may only point at slugs listed here. A file may add a few extra
items of its own table when needed, but must then not be referenced from other files. Run
`uv run python scripts/check_content.py` to verify (it reports unknown sources and dangling keys).

Sector keys (`sector:<slug>`): chemical, commercial-facilities, communications, critical-manufacturing, dams,
defense-industrial-base, emergency-services, energy, financial-services, food-and-agriculture,
government-services-and-facilities, healthcare-and-public-health, information-technology, nuclear,
transportation-systems, water-and-wastewater.

Industry keys (`industry:<code>`, defined in ../taxonomy.yaml): 22, 221, 2211, 22111, 221111, 2213, 22131, 221310, 237, 2379, 23799,
237990, 541330, 333611, 335312, 334513, 924110.

## technologies.yaml (`technology:`)
scada-systems, plc-controllers, rtu-telemetry, hmi-operator-stations, data-historians, engineering-workstations,
gate-control-systems, turbine-governor-control, generator-excitation-protection, automated-dam-monitoring,
geotechnical-instrumentation, structural-health-monitoring, hydrologic-forecasting, flood-early-warning-systems,
emergency-notification-systems, remote-access-gateways, industrial-network-infrastructure, corporate-it-systems,
cloud-and-iiot-platforms, physical-security-systems.
Emerging technologies (category "Emerging technologies"): ai-for-dam-safety, digital-twins,
drones-and-robotic-inspection, satellite-insar-monitoring, fish-friendly-turbines, low-head-and-conduit-hydropower,
closed-loop-pumped-storage, hybrid-hydro-storage.

## threats.yaml (`threat:`)
ransomware, phishing-and-credential-theft, remote-access-compromise, internet-exposed-ot, legacy-ot-vulnerabilities,
supply-chain-compromise, insider-threat, nation-state-ot-targeting, denial-of-service, sensor-data-integrity,
physical-cyber-convergence, misconfiguration-and-weak-defaults.

## controls.yaml (`control:`)
asset-inventory, network-segmentation, secure-remote-access, multi-factor-authentication, privileged-access-management,
vulnerability-and-patch-management, ot-monitoring-and-anomaly-detection, logging-and-log-review, backup-and-recovery,
incident-response-planning, manual-operation-fallback, security-awareness-training, vendor-and-supply-chain-risk,
configuration-and-change-management, removable-media-control, default-credential-elimination, threat-information-sharing,
tabletop-and-joint-exercises, secure-procurement, physical-protection-of-control-systems.

## safety.yaml (`safety:`) - dam safety programme topics (route /dam-safety)
dam-safety-programs, hazard-potential-classification, emergency-action-plans, routine-and-periodic-inspections,
potential-failure-mode-analysis, risk-informed-decision-making, performance-monitoring, hydrologic-adequacy,
internal-erosion-and-seepage, overtopping-protection, seismic-safety, operations-and-maintenance,
independent-safety-reviews, rehabilitation-and-removal, downstream-consequence-awareness, owner-responsibilities.

## guidance.yaml (`guidance:`) - field `module` is physical-security / emergency-preparedness / resilience
physical-security: security-risk-management, access-control-and-perimeter, surveillance-and-detection,
insider-risk-programs, drone-awareness, law-enforcement-coordination, security-training-and-drills.
emergency-preparedness: eap-exercises, warning-and-notification, evacuation-coordination, flood-response-operations,
post-event-inspection, public-communication, mutual-aid-and-resources.
resilience: business-continuity, climate-adaptation, aging-infrastructure, asset-management, spare-parts-and-supply-chain,
workforce-development, cross-sector-coordination, recovery-planning.

## facility_types.yaml (`facility:`) - dam and project types
earthfill-embankment-dam, rockfill-dam, concrete-gravity-dam, arch-dam, buttress-dam, roller-compacted-concrete-dam,
masonry-and-stone-dam, timber-crib-dam, run-of-river-hydropower, storage-hydropower, pumped-storage-project,
navigation-lock-and-dam, levee-system, hurricane-and-storm-surge-barrier, mine-tailings-dam,
coal-combustion-residual-impoundment, flood-detention-dam, diversion-dam, water-supply-reservoir, farm-pond-dam.

## regulations.yaml (`regulation:`)
federal-power-act, ferc-part-12, ferc-engineering-guidelines, national-dam-safety-program-act,
federal-guidelines-for-dam-safety, fema-p64-emergency-action-planning, fema-p94-inflow-design-floods,
hhpd-grant-program, wiin-act-2016, reclamation-safety-of-dams-act, usace-er-1110-2-1156,
state-dam-safety-laws, clean-water-act-section-401, endangered-species-act, national-environmental-policy-act,
hydropower-regulatory-efficiency-act-2013, americas-water-infrastructure-act-2018, epa-ccr-rule,
msha-impoundment-standards, nerc-cip, nist-csf-2, nist-sp-800-82r3, isa-iec-62443, cisa-cpg, iso-22301,
best-practices-risk-analysis.

## incidents.yaml (`incident:`)
south-fork-dam-1889, st-francis-dam-1928, baldwin-hills-1963, buffalo-creek-1972, teton-dam-1976,
kelly-barnes-dam-1977, lawn-lake-dam-1982, hurricane-katrina-levees-2005, taum-sauk-2005, ka-loko-2006,
kingston-coal-ash-2008, oroville-spillway-2017, edenville-sanford-2020, bowman-avenue-dam-intrusion-2013,
brumadinho-tailings-2019, mount-polley-tailings-2014.

## encyclopedia_topics.yaml (`topic:`)
dam-fundamentals, embankment-engineering, concrete-dam-engineering, hydraulics-and-spillways,
geotechnics-and-foundations, hydrology-and-floods, instrumentation-and-monitoring, hydropower-equipment,
reservoir-operations, environmental-engineering.

## encyclopedia.yaml (`concept:`)
abutment, crest, freeboard, spillway, auxiliary-spillway, outlet-works, intake-structure, penstock, tailrace,
cofferdam, impervious-core, filters-and-drains, riprap, toe-drain, relief-wells, piezometer, inclinometer,
settlement-monument, weir, stilling-basin, hydraulic-jump, cavitation, uplift-pressure, internal-erosion,
overtopping, probable-maximum-flood, inflow-design-flood, hydrograph, reservoir-routing, dam-breach-analysis,
seepage, phreatic-surface, liquefaction, alkali-aggregate-reaction, grout-curtain, gallery, radial-gate,
crest-gate, labyrinth-weir, fuse-plug, francis-turbine, kaplan-turbine, pelton-wheel, draft-tube, surge-tank,
hydraulic-head, capacity-factor, minimum-flow, reservoir-sedimentation, fish-ladder, rule-curve,
flood-control-pool, dead-storage, tailwater, inundation-map, hazard-potential, emergency-action-plan,
potential-failure-mode, risk-informed-decision.

## materials.yaml (`material:`)
conventional-concrete, roller-compacted-concrete-material, earthfill, rockfill-material, filter-sand-and-gravel,
clay-core-material, riprap-stone, reinforcing-steel, structural-steel, geosynthetics, grout-material, water-resource,
sediment, electrical-steel-and-copper, lubricants-and-hydraulic-fluids.

## segments.yaml (`segment:`)
hydropower, pumped-storage, flood-risk-reduction, navigation, water-supply-and-irrigation, levees-and-coastal-barriers,
mine-tailings-and-industrial-impoundments, recreation, environmental-stewardship.
(`hydropower` renders at /hydropower and `environmental-stewardship` at /environment.)

## organizations.yaml (`org:`)
usace, usbr, tva, ferc, fema, cisa, doe, doe-wpto, ornl, pnnl, usgs, noaa, bpa, wapa, swpa, sepa, epa, usfws,
noaa-fisheries, usda-nrcs, msha, nerc, asdso, ussd, icold, nha, iha, npdp-stanford, epri, asce,
hydro-research-foundation, state-dam-safety-programs.

## ecosystem.yaml (`category:`)
federal-owners-operators, state-and-local-owners, private-owners, hydropower-producers, regulators-and-safety-agencies,
engineering-and-design, heavy-civil-construction, turbine-and-generator-manufacturing, gates-and-hydromechanical-equipment,
instrumentation-and-monitoring, automation-and-ot-vendors, power-marketing-and-grid, emergency-management,
research-and-academia, professional-associations, insurance-and-finance, environmental-and-river-organizations.

## courses.yaml (`course:`)
dams-101, how-dams-work-and-fail, dam-safety-programs-explained, hydropower-fundamentals, emergency-action-planning,
ot-cybersecurity-for-dams, rivers-reservoirs-and-the-environment, reading-dam-statistics.
