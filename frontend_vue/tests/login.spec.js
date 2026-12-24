import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/login"

registerPageAudit({
  routeName: "login",
  routePath,
  requiresAuth: false,
  requiresGuest: true,
})
