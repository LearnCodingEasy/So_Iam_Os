import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/analytics"

registerPageAudit({
  routeName: "analytics",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
