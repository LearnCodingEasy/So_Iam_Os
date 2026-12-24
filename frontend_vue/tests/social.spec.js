import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/social"

registerPageAudit({
  routeName: "social",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
