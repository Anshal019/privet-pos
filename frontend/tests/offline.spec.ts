import { test, expect } from '@playwright/test';

test('loaded interface retains input during browser offline state', async ({page, context}) => {
  await page.goto('/ui/');
  await expect(page.getByText('Local host connected', {exact:true})).toBeVisible();
  await page.getByRole('button', {name:'Design system', exact:true}).click();
  await page.getByLabel('Item name or barcode').fill('Offline practice');
  await context.setOffline(true);
  await expect(page.getByText('Local host unavailable', {exact:true})).toBeVisible();
  await expect(page.getByText(/Browser reports no network connection/)).toBeVisible();
  await expect(page.getByLabel('Item name or barcode')).toHaveValue('Offline practice');
  await context.setOffline(false);
  await expect(page.getByText('Local host connected', {exact:true})).toBeVisible();
  const tree = await page.locator('main').ariaSnapshot();
  expect(tree).toContain('textbox "Item name or barcode"');
  expect(tree).toContain('button "Add to preview"');
});
