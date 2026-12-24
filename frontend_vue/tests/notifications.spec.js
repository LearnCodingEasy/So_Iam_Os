import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/notifications"

registerPageAudit({
  routeName: "notifications",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
