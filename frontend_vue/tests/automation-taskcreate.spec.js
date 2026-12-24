import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/automation_TaskCreate"

registerPageAudit({
  routeName: "automation_TaskCreate",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
