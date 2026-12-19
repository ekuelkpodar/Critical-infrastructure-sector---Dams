// The 36 modules of the Dams Intelligence Atlas (Sector 05), organised into seven navigation groups. `n` is the module number in the specification.
export type Module = { n: number; href: string; title: string; purpose: string; icon: string };
export type NavGroup = { key: string; title: string; blurb: string; modules: Module[] };

export const NAV: NavGroup[] = [
  { key: "explore", title: "Explore", blurb: "Start here: the Dams Sector at a glance, on the map and as a network of ideas.", modules: [
    { n: 1, href: "/overview", title: "National Overview", purpose: "Executive Dams Sector dashboard", icon: "LayoutDashboard" },
    { n: 2, href: "/ecosystem", title: "Industry Ecosystem", purpose: "Owners, regulators, engineers and suppliers", icon: "Network" },
    { n: 12, href: "/atlas", title: "Geographic Atlas", purpose: "State-level dam and hydropower statistics", icon: "Map" },
    { n: 20, href: "/graph", title: "Knowledge Graph", purpose: "Interactive semantic relationships", icon: "Share2" },
    { n: 19, href: "/cross-sector", title: "Cross-Sector Dependencies", purpose: "Connections to the other 15 sectors", icon: "Waypoints" },
  ]},
  { key: "industry", title: "Sector", blurb: "What dams do, how they are built and who takes part.", modules: [
    { n: 3, href: "/inventory", title: "National Inventory of Dams", purpose: "Dams by purpose, owner, type, height and age", icon: "Database" },
    { n: 4, href: "/encyclopedia", title: "Engineering Encyclopedia", purpose: "Dam engineering concepts explained", icon: "BookMarked" },
    { n: 5, href: "/hydropower", title: "Hydropower Intelligence", purpose: "Generation, capacity and grid services", icon: "Zap" },
    { n: 6, href: "/segments/pumped-storage", title: "Pumped Storage", purpose: "Water batteries for the grid", icon: "BatteryCharging" },
    { n: 7, href: "/segments/flood-risk-reduction", title: "Flood Risk Reduction", purpose: "Flood control dams and reservoirs", icon: "Waves" },
    { n: 8, href: "/segments/navigation", title: "Navigation and Locks", purpose: "Inland waterways and lock and dam systems", icon: "Ship" },
    { n: 9, href: "/segments/water-supply-and-irrigation", title: "Water Supply and Irrigation", purpose: "Reservoirs for cities and farms", icon: "Droplets" },
    { n: 10, href: "/segments/levees-and-coastal-barriers", title: "Levees and Barriers", purpose: "Levees, floodwalls and surge barriers", icon: "Layers" },
    { n: 11, href: "/facilities", title: "Dam and Project Types", purpose: "Educational profiles of dam types", icon: "Building2" },
    { n: 13, href: "/organizations", title: "Organizations", purpose: "Agencies, operators and professional bodies", icon: "Landmark" },
  ]},
  { key: "intelligence", title: "Intelligence", blurb: "Statistics, lifecycle, economy and environment - each number with its source.", modules: [
    { n: 14, href: "/supply-chain", title: "Lifecycle and Value Chain", purpose: "From planning to removal, and downstream services", icon: "GitBranch" },
    { n: 15, href: "/materials", title: "Materials and Resources", purpose: "Concrete, earthfill, steel, water and sediment", icon: "Mountain" },
    { n: 16, href: "/statistics", title: "Statistics Explorer", purpose: "Every observation, filterable and exportable", icon: "BarChart3" },
    { n: 17, href: "/segments/mine-tailings-and-industrial-impoundments", title: "Tailings and Impoundments", purpose: "Mining and industrial retention dams", icon: "Pickaxe" },
    { n: 18, href: "/economy", title: "Economic Intelligence", purpose: "Employment, wages and establishments", icon: "TrendingUp" },
    { n: 26, href: "/environment", title: "Environmental Stewardship", purpose: "Rivers, fish passage, sediment and dam removal", icon: "Leaf" },
  ]},
  { key: "security", title: "Safety and Security", blurb: "How owners keep dams safe, protect operations and prepare downstream communities.", modules: [
    { n: 21, href: "/technology", title: "Dam Technology and OT", purpose: "SCADA, gate control, monitoring and warning", icon: "Cpu" },
    { n: 22, href: "/cyber", title: "Cybersecurity Intelligence", purpose: "Defensive threat education for dam OT", icon: "ShieldAlert" },
    { n: 23, href: "/cyber-defense", title: "Cyber Defense Center", purpose: "Defensive controls and implementation guidance", icon: "ShieldCheck" },
    { n: 24, href: "/physical-security", title: "Physical Security", purpose: "Protective security principles", icon: "Lock" },
    { n: 25, href: "/dam-safety", title: "Dam Safety", purpose: "Inspections, hazard classification and risk", icon: "HardHat" },
    { n: 27, href: "/incidents", title: "Incident Intelligence", purpose: "Historic failures and the lessons they taught", icon: "History" },
    { n: 28, href: "/regulations", title: "Regulatory Intelligence", purpose: "Laws, regulations, guidelines and standards", icon: "Scale" },
    { n: 29, href: "/emergency", title: "Emergency Preparedness", purpose: "EAPs, warning and evacuation", icon: "Siren" },
    { n: 30, href: "/resilience", title: "Resilience Intelligence", purpose: "Aging infrastructure, climate and continuity", icon: "LifeBuoy" },
  ]},
  { key: "research", title: "Research and Simulation", blurb: "Experiment with fictional river basins and follow the research.", modules: [
    { n: 31, href: "/simulation", title: "Simulation Laboratory", purpose: "Synthetic reservoir and resilience simulations", icon: "Activity" },
    { n: 32, href: "/research", title: "Research Intelligence", purpose: "Papers on dam safety, hydropower and rivers", icon: "BookOpen" },
    { n: 33, href: "/emerging-tech", title: "Emerging Technologies", purpose: "AI, digital twins, drones and new hydropower", icon: "Rocket" },
  ]},
  { key: "learn", title: "Learn", blurb: "Courses, quizzes and things to share.", modules: [
    { n: 34, href: "/academy", title: "Learning Academy", purpose: "Interactive dam and hydropower courses", icon: "GraduationCap" },
    { n: 35, href: "/reports", title: "Reports and Sharing", purpose: "Publish and export educational insights", icon: "FileText" },
  ]},
  { key: "data", title: "Data and Administration", blurb: "Where every number comes from, and how it is reviewed.", modules: [
    { n: 36, href: "/data", title: "Data and Methodology", purpose: "Dataset sources, definitions and limitations", icon: "Database" },
  ]},
];

export const EXTRA_LINKS = [
  { href: "/assistant", title: "Dams Intelligence Assistant", purpose: "Ask questions answered from Atlas content", icon: "MessagesSquare" },
  { href: "/assessment", title: "Security Maturity Self-Assessment", purpose: "Private, voluntary organisational self-assessment", icon: "ClipboardCheck" },
];

export const ALL_MODULES: Module[] = NAV.flatMap((g) => g.modules);

export function findModule(pathname: string): { group: NavGroup; module: Module } | null {
  let best: { group: NavGroup; module: Module } | null = null;
  for (const group of NAV) for (const module of group.modules) {
    if (pathname === module.href || pathname.startsWith(module.href + "/")) {
      if (!best || module.href.length > best.module.href.length) best = { group, module };
    }
  }
  return best;
}
