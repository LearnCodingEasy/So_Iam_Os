import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/marketing"

registerPageAudit({
  routeName: "marketing",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
