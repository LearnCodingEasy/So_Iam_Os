import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/agents"

registerPageAudit({
  routeName: "agents",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
