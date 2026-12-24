import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/tasks/today"

registerPageAudit({
  routeName: "today-tasks",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
