import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/goals"

registerPageAudit({
  routeName: "goals",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
