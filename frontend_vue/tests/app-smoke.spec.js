import { test, expect } from '@playwright/test'

test('SO_IAM_OS application should load successfully', async ({ page }) => {
  const errors = []

  page.on('pageerror', (error) => {
    errors.push(error.message)
  })

  const response = await page.goto('/')

  // The application should return a successful response.
  expect(response.status()).toBeLessThan(400)

  // The page should have a body.
  await expect(page.locator('body')).toBeVisible()

  // The application should not produce uncaught JS errors.
  expect(errors).toEqual([])
})
