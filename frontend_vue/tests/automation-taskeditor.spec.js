import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/automation_TaskEditor"

registerPageAudit({
  routeName: "automation_TaskEditor",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
