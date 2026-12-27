import { test, expect } from "@playwright/test";

const URL = "/index.html#/rates";

test("eight lines are visible on the first screen", async ({ page }) => {
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(URL);
  await page.locator(".object-page").waitFor();
  expect(errors).toEqual([]);
  expect(await page.locator(".eight-row").count()).toBe(8);
  expect(await page.locator(".eight-row h2").count()).toBe(8);
  const bottoms = await page.locator(".eight-row").evaluateAll(
    (els) => els.map((e) => e.getBoundingClientRect().bottom));
  expect(Math.max(...bottoms)).toBeLessThanOrEqual(800);
});

test("word budget holds on the rate page", async ({ page }) => {
  await page.goto(URL);
  await page.locator(".object-page").waitFor();
  const text = await page.locator(".object-page").innerText();
  const words = text.split(/\s+/).filter(Boolean).length;
  expect(words).toBeLessThanOrEqual(700);
});

test("table view and keyboard readout", async ({ page }) => {
  await page.goto(URL);
  await page.locator(".object-page").waitFor();
  const focus = page.locator(".chart-focus");
  await focus.focus();
  const before = await page.locator(".readout").innerText();
  await page.keyboard.press("ArrowLeft");
  const after = await page.locator(".readout").innerText();
  expect(after).not.toBe(before);
  await page.getByRole("button", { name: "Show as table" }).click();
  await expect(page.locator("#main-chart table")).toHaveCount(1);
  await page.getByRole("button", { name: "Hide table" }).click();
  await expect(page.locator("#main-chart table")).toHaveCount(0);
});

test("auction groups and closed drawers", async ({ page }) => {
  await page.goto(URL);
  await page.locator(".object-page").waitFor();
  const toggle = page.locator("#leg-table .block-toggle");
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await toggle.click();
  await expect(page.locator("#leg-table table.data.legs tbody tr").first()).toBeVisible();
  await expect(page.getByRole("button", { name: /Nominal \(/ })).toHaveCount(1);
  await expect(page.getByRole("button", { name: /Inflation-protected \(/ })).toHaveCount(1);
  await expect(page.getByRole("button", { name: /Floating \(/ })).toHaveCount(1);
});
