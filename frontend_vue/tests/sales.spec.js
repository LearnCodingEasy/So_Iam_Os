import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/sales"

registerPageAudit({
  routeName: "sales",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
