import { registerPageAudit } from '../support/page-audit.js'

const routePath = process.env.PLAYWRIGHT_PROFILE_ID ? `/profile/${encodeURIComponent(process.env.PLAYWRIGHT_PROFILE_ID)}` : null

registerPageAudit({
  routeName: "profile",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
