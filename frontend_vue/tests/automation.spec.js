import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/automation"

registerPageAudit({
  routeName: "automation",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
