import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("local assets, real connection and accessible overview", async ({
  page,
}) => {
  const external: string[] = [];
  page.on("request", (request) => {
    if (!request.url().startsWith("http://127.0.0.1:8877"))
      external.push(request.url());
  });
  await page.goto("/");
  await expect(
    page.getByText("Local host connected", { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "A place for your business." }),
  ).toBeVisible();
  expect(external).toEqual([]);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});

test("keyboard entry, validation, announcements and modal focus", async ({
  page,
}) => {
  await page.goto("/ui/");
  await page
    .getByRole("button", { name: "Design system", exact: true })
    .click();
  await page.getByRole("button", { name: "Add to preview" }).click();
  await expect(page.getByRole("alert")).toContainText("Enter an item");
  const field = page.getByLabel("Item name or barcode");
  await expect(field).toBeFocused();
  await field.fill("Practice rice");
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Quantity", { exact: true })).toBeFocused();
  await page.getByLabel("Quantity", { exact: true }).fill("2");
  await page.keyboard.press("Enter");
  await expect(field).toBeFocused();
  await expect(page.getByText("Quantity 2", { exact: true })).toBeVisible();
  await expect(page.locator(".sr-only[role=status]")).toContainText(
    "Practice rice added",
  );
  await page.getByRole("button", { name: "Clear preview" }).click();
  await expect(page.getByRole("button", { name: "Keep items" })).toBeFocused();
  await page.keyboard.press("Shift+Tab");
  await expect(
    page.getByRole("button", { name: "Clear items", exact: true }),
  ).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(
    page.getByRole("button", { name: "Clear preview" }),
  ).toBeFocused();
  await page.getByRole("button", { name: "Clear preview" }).click();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.getByRole("button", { name: "Clear items", exact: true }).click();
  await expect(page.getByText("Your basket is empty")).toBeVisible();
});

test("host outage preserves input and recovers without reload", async ({
  page,
}) => {
  await page.goto("/ui/");
  await expect(
    page.getByText("Local host connected", { exact: true }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Design system", exact: true })
    .click();
  await page.getByLabel("Item name or barcode").fill("Retain this draft");
  await page.route("**/health", (route) => route.abort());
  await page.getByRole("button", { name: "Check connection" }).click();
  await expect(
    page.getByText("Local host unavailable", { exact: true }),
  ).toBeVisible();
  await expect(page.getByLabel("Item name or barcode")).toHaveValue(
    "Retain this draft",
  );
  await page.unroute("**/health");
  await page.getByRole("button", { name: "Check connection" }).click();
  await expect(
    page.getByText("Local host connected", { exact: true }),
  ).toBeVisible();
});

for (const width of [320, 768, 1024, 1440]) {
  test("responsive states at " + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/ui/");
    await page
      .getByRole("button", { name: "Design system", exact: true })
      .click();
    for (const state of [
      "Loading",
      "Success",
      "Error",
      "Offline",
      "Permission denied",
      "Empty",
    ]) {
      await page.getByLabel("Preview state").selectOption(state);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= window.innerWidth,
        ),
      ).toBe(true);
      expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
    }
    await page.screenshot({
      path: "test-results/design-" + width + ".png",
      fullPage: true,
    });
  });
}
