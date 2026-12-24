import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/"

registerPageAudit({
  routeName: "home",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
