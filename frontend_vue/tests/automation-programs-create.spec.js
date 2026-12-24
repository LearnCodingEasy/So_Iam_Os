import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/automation_programs_create"

registerPageAudit({
  routeName: "automation_programs_create",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
