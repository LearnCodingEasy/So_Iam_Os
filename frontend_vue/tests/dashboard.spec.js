import { test, expect } from '@playwright/test'
import { registerPageAudit } from '../support/page-audit.js'

const routePath = '/dashboard'

test.describe('dashboard page audit', () => {
  test('loads /dashboard without page errors', async ({ page }) => {
    const errors = []
    page.on('pageerror', (error) => errors.push(error.message))

    const response = await page.goto(routePath)
    expect(response?.status() ?? 200).toBeLessThan(400)
    await expect(page.locator('body')).toBeVisible()
    expect(errors).toEqual([])
  })
})

registerPageAudit({
  routeName: 'dashboard',
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
