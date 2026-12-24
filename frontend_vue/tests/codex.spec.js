import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/codex"

registerPageAudit({
  routeName: "codex",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
