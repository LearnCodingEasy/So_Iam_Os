import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/auth-callback"

registerPageAudit({
  routeName: "AuthCallback",
  routePath,
  requiresAuth: false,
  requiresGuest: false,
})
