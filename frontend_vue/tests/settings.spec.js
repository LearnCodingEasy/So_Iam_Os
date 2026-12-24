import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/settings"

registerPageAudit({
  routeName: "settings",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
