import { registerPageAudit } from '../support/page-audit.js'

const routePath = process.env.PLAYWRIGHT_TOPIC_ID ? `/learning/topics/${encodeURIComponent(process.env.PLAYWRIGHT_TOPIC_ID)}` : null

registerPageAudit({
  routeName: "learning-topic",
  routePath,
  requiresAuth: true,
  requiresGuest: false,
})
