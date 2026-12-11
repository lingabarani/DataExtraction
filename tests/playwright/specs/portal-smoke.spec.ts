import { expect, test } from '@playwright/test';

test('portal routes stay within their application', async ({ page }, testInfo) => {
  const admin = testInfo.project.name === 'admin-portal';
  await page.goto(admin ? '/orchestration' : '/dashboard');
  await expect(page.locator('main')).toBeVisible();
  if (admin) {
    await expect(page.locator('a[href="/orchestration"]').first()).toBeVisible();
    await expect(page.locator('a[href="/dashboard"]')).toHaveCount(0);
  } else {
    await expect(page.locator('a[href="/dashboard"]').first()).toBeVisible();
    await expect(page.locator('a[href="/orchestration"]')).toHaveCount(0);
  }
});

test('admin analysis failure never displays invented counts', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== 'admin-portal');
  await page.route('**/api/duplicates/analyse', route => route.fulfill({ status: 503, body: '{}' }));
  await page.goto('/duplicates');
  await expect(page.getByRole('alert')).toContainText('Duplicate analysis is unavailable');
  await expect(page.getByText('906,579')).toHaveCount(0);
});

test('admin telemetry outage remains visibly unavailable', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== 'admin-portal');
  await page.route('**/api/orchestration/**/status', route => route.fulfill({ status: 503, body: '{}' }));
  await page.goto('/orchestration');
  await expect(page.getByText('TELEMETRY UNAVAILABLE')).toBeVisible();
  await expect(page.getByText('Engine Online')).toHaveCount(0);
  await page.getByRole('tab', { name: /Queues & Freshness SLA/ }).click();
  await expect(page.getByText('Queue telemetry is unavailable.')).toBeVisible();
});
