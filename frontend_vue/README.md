# SO_IAM_OS — Playwright page and integration test pack

This pack was generated after inspecting the uploaded project archive's actual Vue router, package.json, API client and Django URL configuration.

## What is covered

- 45 route-specific spec files, one for every named Vue route except the catch-all 404 route (the 404 behavior has its own test).
- A shared page audit that records visible buttons, links, inputs, selects, textareas, tabs, switches, editable regions and elements marked with `data-testid`.
- Accessible-name checks for visible buttons and links.
- Browser runtime errors, failed network requests, API request/response status codes and HTTP 5xx responses.
- Full-page screenshot and JSON interactive-element inventory attached to each page test.
- Django connectivity check against the real public endpoint discovered in this project: `GET /api/core/health/`.
- HTML Playwright report and machine-readable JSON report, plus a Markdown summary generator.

## Important safety/design rule

The suite **does not blindly click every button**. The application contains actions that may create, update, archive, delete, send, generate, or trigger external AI/provider calls. Clicking every action without understanding its intent could corrupt real user data or spend API credits. Instead, each page test inventories every interactive control and verifies accessible names. Actual action flows should be added as explicit, page-specific scenarios after mapping the control to its real API/service and choosing safe test data.

## Install / copy

Copy the contents of this pack into the existing `frontend_vue/` folder. Do not replace the existing `package.json`, `package-lock.json`, `playwright.config.js`, Vitest config, router, API services, or application code. Merge the `tests/`, `support/`, `playwright/reporters/`, and `scripts/` folders. Replace `playwright.config.js` only after reviewing the merge notes below.

Your uploaded project already includes:
- `@playwright/test` in `devDependencies`
- an existing `playwright.config.js`
- `tests/app-smoke.spec.js` and `tests/example.spec.js`
- Vitest and existing unit tests

So **do not run `npm init playwright` again** and do not install a second test framework.

## Run

From `frontend_vue/`:

```powershell
npx playwright test --project=chromium
npx playwright test tests/backend-connectivity.spec.js --project=chromium
npx playwright test tests/public-entry.spec.js --project=chromium
npx playwright show-report
node scripts/build-test-summary.mjs
```

The existing config already starts Vite on `127.0.0.1:5173`. The Django backend must be running separately on `127.0.0.1:8000`.

## Authenticated route testing

Protected pages are guarded by the router and the user store. The uploaded source confirms the user store requires both `user.access` and `user.refresh`, then validates the session using `GET /api/users/me/`.

For real page rendering, create a Playwright storage state by signing into the app with a dedicated test account, then set:

```powershell
$env:PLAYWRIGHT_STORAGE_STATE = "playwright/.auth/user.json"
```

Never commit the storage-state file. It contains credentials/tokens. Use a dedicated test account and non-production backend.

Without storage state:
- public login and unknown-route tests run;
- protected routes verify that the router redirects guests to `/login`;
- actual protected page audits are skipped, not falsely reported as passed.

Dynamic routes need real record identifiers:
```powershell
$env:PLAYWRIGHT_PROFILE_ID = "YOUR_TEST_PROFILE_ID"
$env:PLAYWRIGHT_TOPIC_ID = "YOUR_TEST_TOPIC_ID"
$env:PLAYWRIGHT_AUTOMATION_ID = "YOUR_TEST_AUTOMATION_ID"
```

## Reports and how to use them

- `playwright-report/`: interactive HTML report with failures, traces, screenshots and test details.
- `test-results/so-iam-report.json`: structured test results.
- `test-results/artifacts/`: traces, screenshots and videos on failure.
- `test-results/SO_IAM_OS_TEST_SUMMARY.md`: compact Markdown summary after running the summary script.
- Each page test attaches `*-interactive-inventory.json`, which lists controls and their accessible names. Use this as the checklist to map and implement behavior tests.

A page can be marked VERIFIED only when it was tested with a valid authenticated test account, its expected API behavior was checked, and all critical actions on that page have explicit scenario tests. A page audit alone is not proof that every business action works.

## Backend connectivity contract discovered

`backend_django/backend_django/urls.py` includes `core.api.urls` at `/api/core/`. `core/api/urls.py` exposes `health/`, and `CoreHealthView` allows anonymous GET and returns service identity. The suite uses that endpoint instead of guessing an API root URL.

The frontend API client resolves its default root to `http://127.0.0.1:8000/api` and adds JWT tokens from localStorage. The tests keep API diagnostics path-only and do not attach query strings, response bodies, tokens or prompt contents to the inventory.

## Merge notes

- Existing Playwright config had Chromium, Firefox and WebKit projects. This pack deliberately starts with Chromium to keep the first verification reproducible. Add other browser projects after Chromium is green and install their browsers.
- Keep existing Vitest tests. Playwright is end-to-end browser coverage, not a replacement for Vitest.
- Do not change production endpoints or application behavior to make tests pass. Fix the real frontend/backend contract or document the expected error.
