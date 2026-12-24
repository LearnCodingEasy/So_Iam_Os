import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/About"

registerPageAudit({
  routeName: "About",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
