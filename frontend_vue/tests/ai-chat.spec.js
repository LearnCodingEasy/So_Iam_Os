import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/ai"

registerPageAudit({
  routeName: "ai-chat",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
