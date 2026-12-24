import { test, expect } from '@playwright/test'

const hasAuthState = Boolean(process.env.PLAYWRIGHT_STORAGE_STATE)

function safeUrl(url) {
  try {
    const parsed = new URL(url)
    return `${parsed.origin}${parsed.pathname}`
  } catch {
    return String(url).split('?')[0].split('#')[0]
  }
}

export function registerPageAudit({ routeName, routePath, requiresAuth, requiresGuest = false }) {
  test.describe(`SO_IAM_OS page: ${routeName}`, () => {
    test(`route access policy is enforced for ${routeName}`, async ({ page }) => {
      if (requiresAuth && !hasAuthState) {
        await page.goto(routePath || '/')
        await expect(page).toHaveURL(/\/login(?:\?|$)/)
        return
      }

      if (requiresGuest && hasAuthState) {
        await page.goto(routePath || '/login')
        await expect(page).not.toHaveURL(/\/login(?:\?|$)/)
        return
      }

      test.skip(
        !routePath,
        'Dynamic route requires its corresponding PLAYWRIGHT_*_ID environment variable.',
      )

      await page.goto(routePath)

      if (requiresAuth) {
        await expect(page).not.toHaveURL(/\/login(?:\?|$)/)
      } else {
        await expect(page.locator('body')).toBeVisible()
      }
    })

    test(`page renders and produces an interactive-element inventory: ${routeName}`, async ({
      page,
    }, testInfo) => {
      test.skip(
        requiresAuth && !hasAuthState,
        'Set PLAYWRIGHT_STORAGE_STATE to a valid authenticated browser state to inspect protected pages.',
      )

      test.skip(
        !routePath,
        'Dynamic route requires its corresponding PLAYWRIGHT_*_ID environment variable.',
      )

      const pageErrors = []
      const failedRequests = []
      const badApiResponses = []
      const apiTraffic = []

      page.on('pageerror', (error) => {
        pageErrors.push(error.message)
      })

      page.on('requestfailed', (request) => {
        failedRequests.push({
          method: request.method(),
          url: safeUrl(request.url()),
          failure: request.failure()?.errorText || 'unknown',
        })
      })

      page.on('response', (response) => {
        const request = response.request()

        if (/\/api\//i.test(response.url())) {
          const item = {
            method: request.method(),
            url: safeUrl(response.url()),
            status: response.status(),
          }

          apiTraffic.push(item)

          if (response.status() >= 400) {
            badApiResponses.push(item)
          }
        }
      })

      await page.goto(routePath, { waitUntil: 'domcontentloaded' })
      await expect(page.locator('body')).toBeVisible()

      // Allow Vue lazy components and initial API requests to settle.
      await page.waitForTimeout(1200)

      const inventory = await page.locator('body').evaluate((root) => {
        const selectors = [
          'button',
          'a[href]',
          'input',
          'select',
          'textarea',
          '[role="button"]',
          '[role="link"]',
          '[role="checkbox"]',
          '[role="switch"]',
          '[role="tab"]',
          '[role="menuitem"]',
          '[contenteditable="true"]',
          '[data-testid]',
        ].join(',')

        return [...root.querySelectorAll(selectors)].map((el, index) => {
          const text = (
            el.innerText ||
            el.value ||
            el.getAttribute('aria-label') ||
            el.getAttribute('title') ||
            ''
          )
            .trim()
            .replace(/\s+/g, ' ')
            .slice(0, 180)

          const tag = el.tagName.toLowerCase()

          const role =
            el.getAttribute('role') || (tag === 'button' ? 'button' : tag === 'a' ? 'link' : tag)

          const label =
            el.getAttribute('aria-label') ||
            el.getAttribute('title') ||
            (el.labels &&
              [...el.labels]
                .map((label) => label.innerText)
                .join(' ')
                .trim()) ||
            el.getAttribute('placeholder') ||
            text

          return {
            index,
            tag,
            role,
            type: el.getAttribute('type') || '',
            label: (label || '').trim().replace(/\s+/g, ' ').slice(0, 180),
            text,
            href: el.getAttribute('href') || '',
            testId: el.getAttribute('data-testid') || '',
            disabled: Boolean(el.disabled || el.getAttribute('aria-disabled') === 'true'),
            visible: Boolean(el.getClientRects().length),
          }
        })
      })

      const unnamedActions = inventory.filter(
        (item) =>
          ['button', 'link'].includes(item.role) &&
          item.visible &&
          !item.label &&
          !item.text &&
          !item.testId,
      )

      const audit = {
        routeName,
        routePath,
        finalUrl: safeUrl(page.url()),
        capturedAt: new Date().toISOString(),
        pageTitle: await page.title(),
        interactiveElementCount: inventory.length,
        inventory,
        unnamedActions,
        apiTraffic,
        badApiResponses,
        failedRequests,
        pageErrors,
      }

      await testInfo.attach(`${routeName}-interactive-inventory.json`, {
        body: Buffer.from(JSON.stringify(audit, null, 2)),
        contentType: 'application/json',
      })

      await testInfo.attach(`${routeName}-page.png`, {
        body: await page.screenshot({ fullPage: true }),
        contentType: 'image/png',
      })

      expect(pageErrors, `Uncaught browser errors on ${routeName}`).toEqual([])

      expect(unnamedActions, `Visible actions must have accessible names on ${routeName}`).toEqual(
        [],
      )

      const serverErrors = badApiResponses.filter((item) => item.status >= 500)

      expect(serverErrors, `Backend 5xx responses on ${routeName}`).toEqual([])
    })
  })
}
