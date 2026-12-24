import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/ai-tools"

registerPageAudit({
  routeName: "ai-tools-laboratory",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
