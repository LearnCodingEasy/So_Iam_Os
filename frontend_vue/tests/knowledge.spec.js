import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/knowledge"

registerPageAudit({
  routeName: "knowledge",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
