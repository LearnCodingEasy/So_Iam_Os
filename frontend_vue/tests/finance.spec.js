import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/finance"

registerPageAudit({
  routeName: "finance",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
