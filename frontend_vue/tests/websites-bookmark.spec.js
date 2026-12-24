import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/websites-bookmark"

registerPageAudit({
  routeName: "websites-bookmark",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
