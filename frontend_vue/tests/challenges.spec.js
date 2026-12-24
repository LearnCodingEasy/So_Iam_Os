import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/challenges"

registerPageAudit({
  routeName: "challenges",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
