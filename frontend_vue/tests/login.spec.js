import { test, expect } from '@playwright/test'
import { registerPageAudit } from '../support/page-audit.js'

const routePath = '/login'

registerPageAudit({
  routeName: 'login',
  routePath,
  requiresAuth: false,
  requiresGuest: true,
})

test.describe('LoginForm (PrimeVue)', () => {
  test('renders email, password, login button, and OAuth buttons', async ({ page }) => {
    await page.goto(routePath)

    const loginCard = page.locator('.auth-card')
    await expect(loginCard).toBeVisible()

    const emailInput = loginCard.locator('input[type="email"]')
    const passwordInput = loginCard.locator('input[type="password"]')
    const loginButton = loginCard.getByRole('button', { name: /^login$/i })

    await expect(emailInput).toBeVisible()
    await expect(passwordInput).toBeVisible()
    await expect(loginButton).toBeVisible()
    await expect(loginCard.getByRole('button', { name: /continue with google/i })).toBeVisible()
    await expect(loginCard.getByRole('button', { name: /continue with facebook/i })).toBeVisible()
  })

  test('shows error message on failed login', async ({ page }) => {
    await page.goto(routePath)

    const loginCard = page.locator('.auth-card')
    await loginCard.locator('input[type="email"]').fill('wrong@example.com')
    await loginCard.locator('input[type="password"]').fill('WrongPass123!')
    await loginCard.getByRole('button', { name: /^login$/i }).click()

    const errorMessage = loginCard.locator('.p-message-error, [data-pc-name="message"]')
    await expect(errorMessage).toBeVisible()
  })

  test('opens Google OAuth popup window', async ({ page }) => {
    await page.goto(routePath)

    const loginCard = page.locator('.auth-card')
    const [popup] = await Promise.all([
      page.waitForEvent('popup'),
      loginCard.getByRole('button', { name: /continue with google/i }).click(),
    ])

    await expect(popup).toBeTruthy()
    await popup.close()
  })

  test('logs in with mocked API and redirects to /', async ({ page }) => {
    await page.route('**/accounts/login/**', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ access: 'mock-access', refresh: 'mock-refresh' }),
      })
    })

    await page.route('**/accounts/me/**', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ id: 1, email: 'user@example.com', name: 'Test' }),
      })
    })

    await page.goto(routePath)

    const loginCard = page.locator('.auth-card')
    await loginCard.locator('input[type="email"]').fill('user@example.com')
    await loginCard.locator('input[type="password"]').fill('ValidPass123!')
    await loginCard.getByRole('button', { name: /^login$/i }).click()

    await expect(page).toHaveURL(/\/$/)
  })
})

test.describe('SignupForm (PrimeVue)', () => {
  test('renders signup fields, gender radios, and submit button', async ({ page }) => {
    await page.goto(routePath)

    const signupCard = page.locator('.prime_card_form_signup')
    await expect(signupCard).toBeVisible()

    await expect(signupCard.getByPlaceholder('First name')).toBeVisible()
    await expect(signupCard.getByPlaceholder('Surname')).toBeVisible()
    await expect(signupCard.getByPlaceholder('Email')).toBeVisible()

    const passwordInputs = signupCard.locator('input[type="password"]')
    await expect(passwordInputs).toHaveCount(2)

    await expect(signupCard.locator('#female')).toBeVisible()
    await expect(signupCard.locator('#male')).toBeVisible()
    await expect(signupCard.locator('#custom')).toBeVisible()
    await expect(signupCard.getByRole('button', { name: /^signup$/i })).toBeVisible()
  })

  test('shows validation errors on empty submit', async ({ page }) => {
    await page.goto(routePath)

    const signupCard = page.locator('.prime_card_form_signup')
    await signupCard.getByRole('button', { name: /^signup$/i }).click()

    const errorBox = signupCard.locator('.p-message-error, [data-pc-name="message"]')
    await expect(errorBox).toBeVisible()
    await expect(errorBox).toContainText(/date of birth is missing/i)
    await expect(errorBox).toContainText(/please fill all required fields/i)
  })

  test('shows password mismatch validation error', async ({ page }) => {
    await page.goto(routePath)

    const signupCard = page.locator('.prime_card_form_signup')
    await signupCard.getByPlaceholder('First name').fill('Ahmed')
    await signupCard.getByPlaceholder('Email').fill('ahmed@example.com')

    const passwordInputs = signupCard.locator('input[type="password"]')
    await passwordInputs.nth(0).fill('StrongPass123!')
    await passwordInputs.nth(1).fill('DifferentPass123!')

    await signupCard.getByRole('button', { name: /^signup$/i }).click()

    const errorBox = signupCard.locator('.p-message-error, [data-pc-name="message"]')
    await expect(errorBox).toBeVisible()
    await expect(errorBox).toContainText(/passwords do not match/i)
  })

  test('submits signup with mocked API, accepts alert, and resets form', async ({ page }) => {
    await page.route('**/signup/**', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ message: 'success' }),
      })
    })

    page.once('dialog', async (dialog) => {
      expect(dialog.message()).toMatch(/registered successfully/i)
      await dialog.accept()
    })

    await page.goto(routePath)

    const signupCard = page.locator('.prime_card_form_signup')
    await signupCard.getByPlaceholder('First name').fill('Ahmed')
    await signupCard.getByPlaceholder('Surname').fill('Ali')
    await signupCard.getByPlaceholder('Email').fill('ahmed@example.com')

    const passwordInputs = signupCard.locator('input[type="password"]')
    await passwordInputs.nth(0).fill('StrongPass123!')
    await passwordInputs.nth(1).fill('StrongPass123!')

    // اختيار اليوم والشهر والسنة من حقول prime_date_picker الثلاثة
    const datePickers = signupCard.locator('[data-pc-name="datepicker"]')
    for (let i = 0; i < 3; i += 1) {
      const pickerInput = datePickers.nth(i).locator('input').first()
      await pickerInput.click()
      const firstEnabledDay = page
        .locator('.p-datepicker-day:not([data-p-disabled="true"])')
        .first()
      await firstEnabledDay.click()
    }

    await signupCard.locator('#male').click()
    await signupCard.getByRole('button', { name: /^signup$/i }).click()

    await expect(signupCard.getByPlaceholder('Email')).toHaveValue('')
  })
})
