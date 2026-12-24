import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/architecture"

registerPageAudit({
  routeName: "architecture",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
