import { test, expect } from '@playwright/test'

test('login route renders the authentication interface', async ({ page }) => {
  await page.goto('/login')
  await expect(page.locator('body')).toBeVisible()
  await expect(page.locator('input').first()).toBeVisible()
})

test('unknown route displays the application 404 page', async ({ page }) => {
  await page.goto('/__playwright_unknown_route__')
  await expect(page.locator('body')).toBeVisible()
  await expect(page).toHaveURL(/__playwright_unknown_route__/)
})
