import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/automation_ProgramList"

registerPageAudit({
  routeName: "automation_ProgramList",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
