import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/tasks"

registerPageAudit({
  routeName: "tasks",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
