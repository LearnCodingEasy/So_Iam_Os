import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/ideas"

registerPageAudit({
  routeName: "ideas",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
