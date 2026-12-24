import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/ai/control"

registerPageAudit({
  routeName: "ai-control",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
