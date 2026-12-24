import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/projects"

registerPageAudit({
  routeName: "projects",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
