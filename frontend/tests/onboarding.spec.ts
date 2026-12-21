import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test('onboarding reviews, saves locally and survives reload', async ({page}) => {
  await page.setViewportSize({width:390,height:844});
  await page.goto('/ui/');
  await page.getByLabel('Business name', {exact:true}).fill('Local Test Shop');
  await page.getByLabel('Business address').fill('Test address');
  await page.getByLabel('Fiscal year start').fill('2026-04-01');
  await page.getByRole('button', {name:'Review setup',exact:true}).click();
  await expect(page.getByRole('heading', {name:'Review business details'})).toBeVisible();
  await expect(page.getByText('Local Test Shop', {exact:true})).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  expect((await new AxeBuilder({page}).analyze()).violations).toEqual([]);
  await page.getByRole('button', {name:'Confirm business setup'}).click();
  await expect(page.getByRole('heading', {name:'Business configured'})).toBeFocused();
  await page.reload();
  await expect(page.getByRole('heading', {name:'Business configured'})).toBeVisible();
  await expect(page.getByText('2027-03-31', {exact:true})).toBeVisible();
  await expect(page.getByRole('button', {name:'Confirm business setup'})).toHaveCount(0);
  expect((await new AxeBuilder({page}).analyze()).violations).toEqual([]);
  await page.screenshot({path:'test-results/onboarding-saved.png',fullPage:true});
});
