import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/social/discover"

registerPageAudit({
  routeName: "social-discover",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
