import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/learning"

registerPageAudit({
  routeName: "learning",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
