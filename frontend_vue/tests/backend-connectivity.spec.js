import { test, expect } from '@playwright/test'

const apiBase = (process.env.PLAYWRIGHT_API_BASE_URL || 'http://127.0.0.1:8000/api').replace(/\/+$/, '')

test.describe('SO_IAM_OS Django API connectivity', () => {
  test('public Core health endpoint is reachable and returns the expected service identity', async ({ request }) => {
    const response = await request.get(`${apiBase}/core/health/`, { timeout: 15_000 })
    expect(response.status(), 'Django Core health endpoint must return HTTP 200').toBe(200)
    const body = await response.json()
    expect(body.status).toBeTruthy()
    expect(body.service).toBe('core')
  })

  test('authenticated dashboard endpoint enforces authentication', async ({ request }) => {
    const response = await request.get(`${apiBase}/core/dashboard/`, { timeout: 15_000 })
    // Without a bearer token the protected endpoint should reject access.
    // With storageState, APIRequestContext does not automatically reuse localStorage JWT.
    expect([401, 403]).toContain(response.status())
  })
})
