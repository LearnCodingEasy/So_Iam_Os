import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/social/messages"

registerPageAudit({
  routeName: "social-messages",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
