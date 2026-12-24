import { registerPageAudit } from '../support/page-audit.js'

const routePath = "/scraper"

registerPageAudit({
  routeName: "scraper",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
