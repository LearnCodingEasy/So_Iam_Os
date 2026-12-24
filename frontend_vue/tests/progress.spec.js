import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/progress"

registerPageAudit({
  routeName: "progress",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
