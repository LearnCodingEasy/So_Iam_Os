import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/jobs"

registerPageAudit({
  routeName: "jobs",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
