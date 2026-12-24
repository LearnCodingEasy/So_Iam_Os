import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/revenue"

registerPageAudit({
  routeName: "revenue",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
