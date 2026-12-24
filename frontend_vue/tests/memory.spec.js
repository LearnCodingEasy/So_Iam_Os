import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/memory"

registerPageAudit({
  routeName: "memory",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
