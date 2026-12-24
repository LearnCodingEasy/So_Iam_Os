import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/ai/agents"

registerPageAudit({
  routeName: "ai-agents",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
