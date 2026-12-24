import { registerPageAudit } from '../support/page-audit.js'

const routePath = process.env.PLAYWRIGHT_AUTOMATION_ID ? `/automation/${encodeURIComponent(process.env.PLAYWRIGHT_AUTOMATION_ID)}` : null

registerPageAudit({
  routeName: "automation_programs_edit",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
