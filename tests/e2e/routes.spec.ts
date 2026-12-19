import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

// Every navigation entry plus representative detail pages: each must render a heading and no error state.
const ROUTES = ["/", "/overview", "/ecosystem", "/atlas", "/graph", "/cross-sector", "/industries", "/inventory", "/inventory?region=41", "/encyclopedia", "/hydropower",
  "/segments/pumped-storage", "/segments/flood-risk-reduction", "/segments/navigation", "/segments/water-supply-and-irrigation", "/segments/levees-and-coastal-barriers",
  "/segments/mine-tailings-and-industrial-impoundments", "/facilities", "/organizations", "/supply-chain", "/materials", "/statistics", "/economy",
  "/environment", "/technology", "/cyber", "/cyber-defense", "/physical-security", "/dam-safety", "/incidents", "/regulations", "/emergency", "/resilience", "/simulation", "/research",
  "/emerging-tech", "/academy", "/reports", "/data", "/assistant", "/assessment", "/account", "/admin", "/search?q=spillway", "/browse/security",
  "/industries/221111", "/encyclopedia/spillway", "/regulations/national-dam-safety-program-act", "/cyber-defense/network-segmentation", "/incidents/teton-dam-1976",
  "/dam-safety/hazard-potential-classification", "/academy/dams-101"];

for (const route of ROUTES) {
  test(`renders ${route}`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    const res = await page.goto(route);
    expect(res?.status()).toBe(200);
    await expect(page.locator("h1").first()).toBeVisible();
    await expect(page.getByText("Something went wrong")).toHaveCount(0);
    await expect(page.getByText("data service is not reachable")).toHaveCount(0);
    expect(errors, errors.join("\n")).toEqual([]);
  });
}

test("unknown records show a not-found page, not an error", async ({ page }) => {
  await page.goto("/encyclopedia/not-a-real-concept");
  await expect(page.getByText(/not found|could not be found|doesn’t exist|does not exist/i).first()).toBeVisible();
});

for (const route of ["/overview", "/inventory", "/hydropower", "/encyclopedia/spillway", "/cyber-defense", "/regulations/national-dam-safety-program-act", "/assessment", "/academy/dams-101", "/data", "/atlas"]) {
  for (const theme of ["light", "dark"] as const) {
    test(`no serious accessibility violations on ${route} (${theme})`, async ({ page }) => {
      await page.addInitScript((t) => localStorage.setItem("atlas.theme", t), theme);
      await page.goto(route);
      await expect(page.locator("h1").first()).toBeVisible();
      await page.waitForTimeout(1200);                       // let charts and the map finish their first paint
      const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).exclude(".maplibregl-map").exclude("[data-nextjs-dev-overlay]").exclude("nextjs-portal").analyze();
      const serious = results.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      expect(serious.map((v) => `${v.id}: ${v.nodes.length} × ${v.nodes[0]?.html.slice(0, 160)}`)).toEqual([]);
    });
  }
}
