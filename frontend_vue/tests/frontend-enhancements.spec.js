import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/system/frontend"

registerPageAudit({
  routeName: "frontend-enhancements",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
