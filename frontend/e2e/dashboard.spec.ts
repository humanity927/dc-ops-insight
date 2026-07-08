import { expect, test } from '@playwright/test'

test('renders the data center dashboard', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('DC OpsInsight')).toBeVisible()
  await expect(page.getByText('核心指标 7 日趋势')).toBeVisible()
  await expect(page.locator('[data-testid="chart-box"]').first()).toBeVisible()
})
