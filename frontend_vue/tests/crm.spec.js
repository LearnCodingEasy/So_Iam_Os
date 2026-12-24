import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/crm"

registerPageAudit({
  routeName: "crm",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
