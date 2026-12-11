import { createRouter, createWebHistory } from 'vue-router'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'

const HomeView = () => import('../views/shared/HomeView.vue')
const AboutView = () => import('../views/shared/AboutView.vue')

const LoginView = () => import('../views/accounts/LoginView.vue')
const ProfileView = () => import('../views/accounts/ProfileView.vue')
const AuthCallback = () => import('../views/accounts/AuthCallback.vue')

const LearningView = () => import('../views/learning/LearningView.vue')

const Dashboard = () => import('../views/core/DashboardView.vue')

const ScraperView = () => import('@/views/scraper/ScraperView.vue')

const AIChat = () => import('@/views/ai/AIChat.vue')
const AIControl = () => import('@/views/ai/AIControl.vue')
const SettingsView = () => import('@/views/core/Settings.vue')
const GoalsView = () => import('@/views/goals/Goals.vue')
const TodayTasksView = () => import('@/views/tasks/TodayTasks.vue')
const TasksCalendar = () => import('@/views/tasks/TasksCalendar.vue')
const SocialView = () => import('@/views/social/SocialView.vue')
const SocialPeopleView = () => import('@/views/social/SocialPeopleView.vue')
const SocialMessagesView = () => import('@/views/social/SocialMessagesView.vue')
const NotificationsView = () => import('@/views/notifications/NotificationsView.vue')
const MyProgressView = () => import('@/views/core/MyProgress.vue')
const JobsView = () => import('@/views/jobs/JobsView.vue')
const CodexView = () => import('@/views/codex/CodexView.vue')
const ProjectsView = () => import('@/views/projects/ProjectsView.vue')
const ChallengesView = () => import('@/views/challenges/ChallengesView.vue')
const FinanceView = () => import('@/views/finance/FinanceView.vue')

// Business & platform applications
const AgentsView = () => import('@/views/agents/agentsView.vue')
const AiToolsLaboratoryView = () => import('@/views/ai_tools_laboratory/aiToolsLaboratoryView.vue')
const AnalyticsView = () => import('@/views/analytics/analyticsView.vue')
const ArchitectureView = () => import('@/views/architecture/architectureView.vue')
const CrmView = () => import('@/views/crm/crmView.vue')
const MarketingView = () => import('@/views/marketing/marketingView.vue')
const RevenueView = () => import('@/views/revenue/revenueView.vue')
const SalesView = () => import('@/views/sales/salesView.vue')
const MemoryView = () => import('@/views/memory/MemoryView.vue')
const AgentPlanner = () => import('@/views/ai/AgentPlanner.vue')
const FrontendEnhancementCenter = () => import('@/components/core/FrontendEnhancementCenter.vue')

// Automation
const Automation = () => import('../views/automation/AutomationView.vue')
const ProgramList = () => import('../views/automation/ProgramList.vue')
const ProgramCreate = () => import('../views/automation/ProgramCreate.vue')
const ProgramEdit = () => import('../views/automation/ProgramEdit.vue')
const TaskCreate = () => import('../views/automation/TaskCreate.vue')
const TaskEditor = () => import('../views/automation/TaskEditor.vue')

// 404 catchall Page Not Found
const NotFound = () => import('../views/shared/Page_Not_Found.vue')

import { useUserStore } from '@/stores/accounts/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    // ==============================
    // Public
    // ==============================

    {
      path: '/',
      name: 'home',
      component: HomeView,
      meta: {
        requiresAuth: true,
      },
    },

    {
      path: '/About',
      name: 'About',
      component: AboutView,
      meta: {
        requiresAuth: true,
      },
    },

    // ==============================
    // Authentication
    // ==============================

    {
      path: '/login',
      name: 'login',
      component: LoginView,

      meta: {
        requiresGuest: true,
      },
    },

    {
      path: '/auth-callback',
      name: 'AuthCallback',
      component: AuthCallback,
    },

    // ==============================
    // Account
    // ==============================

    {
      path: '/profile/:id',
      name: 'profile',
      component: ProfileView,

      meta: {
        requiresAuth: true,
      },
    },

    // ==============================
    // Knowledge
    // ==============================
    {
      path: '/knowledge',
      name: 'knowledge',
      component: () => import('../views/knowledge/knowledgeView.vue'),
      meta: {
        requiresAuth: true,
      },
    },

    // ==============================
    // Learning
    // ==============================
    {
      path: '/learning',
      name: 'learning',
      component: LearningView,
      meta: {
        requiresAuth: true,
      },
    },
    {
      path: '/learning/topics/:topicId',
      name: 'learning-topic',
      component: () => import('@/views/learning/LearningTopic.vue'),
      meta: {
        requiresAuth: true,
      },
    },
    // ==============================
    // Planning / Execution
    // ==============================
    {
      path: '/goals',
      name: 'goals',
      component: GoalsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/ideas',
      name: 'ideas',
      component: () => import('@/views/ideas/IdeasView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/tasks/today',
      name: 'today-tasks',
      component: TodayTasksView,
      meta: { requiresAuth: true },
    },
    {
      path: '/progress',
      name: 'progress',
      component: MyProgressView,
      meta: { requiresAuth: true },
    },
    {
      path: '/jobs',
      name: 'jobs',
      component: JobsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/scraper',
      name: 'scraper',
      component: ScraperView,
      meta: { requiresAuth: true },
    },
    {
      path: '/tasks',
      name: 'tasks',
      component: TasksCalendar,
      meta: { requiresAuth: true },
    },

    { path: '/codex', name: 'codex', component: CodexView, meta: { requiresAuth: true } },
    { path: '/projects', name: 'projects', component: ProjectsView, meta: { requiresAuth: true } },
    {
      path: '/challenges',
      name: 'challenges',
      component: ChallengesView,
      meta: { requiresAuth: true },
    },
    { path: '/finance', name: 'finance', component: FinanceView, meta: { requiresAuth: true } },
    { path: '/agents', name: 'agents', component: AgentsView, meta: { requiresAuth: true } },
    {
      path: '/ai-tools',
      name: 'ai-tools-laboratory',
      component: AiToolsLaboratoryView,
      meta: { requiresAuth: true },
    },
    {
      path: '/analytics',
      name: 'analytics',
      component: AnalyticsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/architecture',
      name: 'architecture',
      component: ArchitectureView,
      meta: { requiresAuth: true },
    },
    { path: '/crm', name: 'crm', component: CrmView, meta: { requiresAuth: true } },
    {
      path: '/marketing',
      name: 'marketing',
      component: MarketingView,
      meta: { requiresAuth: true },
    },
    { path: '/revenue', name: 'revenue', component: RevenueView, meta: { requiresAuth: true } },
    { path: '/sales', name: 'sales', component: SalesView, meta: { requiresAuth: true } },
    { path: '/memory', name: 'memory', component: MemoryView, meta: { requiresAuth: true } },
    {
      path: '/ai/agents',
      name: 'ai-agents',
      component: AgentPlanner,
      meta: { requiresAuth: true },
    },
    { path: '/social', name: 'social', component: SocialPeopleView, meta: { requiresAuth: true } },
    {
      path: '/social/discover',
      name: 'social-discover',
      component: SocialView,
      meta: { requiresAuth: true },
    },
    {
      path: '/social/messages',
      name: 'social-messages',
      component: SocialMessagesView,
      meta: { requiresAuth: true },
    },
    {
      path: '/notifications',
      name: 'notifications',
      component: NotificationsView,
      meta: { requiresAuth: true },
    },

    // ==============================
    // Frontend Engineering Center
    // ==============================
    {
      path: '/system/frontend',
      name: 'frontend-enhancements',
      component: FrontendEnhancementCenter,
      meta: { requiresAuth: true },
    },

    // ==============================
    // Settings
    // ==============================
    {
      path: '/settings',
      name: 'settings',
      component: SettingsView,
      meta: { requiresAuth: true },
    },

    // ==============================
    // AI Chat & Control Center
    // ==============================
    {
      path: '/ai',
      name: 'ai-chat',
      component: AIChat,
      meta: { requiresAuth: true },
    },
    {
      path: '/ai/control',
      name: 'ai-control',
      component: AIControl,
      meta: { requiresAuth: true },
    },
    {
      path: '/ai/operations',
      name: 'ai-operations',
      component: () => import('@/views/ai/AIOperationsView.vue'),
      meta: { requiresAuth: true },
    },

    // ==============================
    // Dashboard
    // ==============================
    {
      path: '/dashboard',
      name: 'dashboard',
      component: Dashboard,
      meta: {
        requiresAuth: true,
      },
    },
    // Automation
    {
      path: '/automation',
      name: 'automation',
      component: Automation,
      meta: { requiresAuth: true },
    },

    {
      path: '/automation_ProgramList',
      name: 'automation_ProgramList',
      component: ProgramList,
      meta: { requiresAuth: true },
    },
    {
      path: '/automation_programs_create',
      name: 'automation_programs_create',
      component: ProgramCreate,
      meta: { requiresAuth: true },
    },
    {
      path: '/automation/:id',
      name: 'automation_programs_edit',
      component: ProgramEdit,
      meta: { requiresAuth: true },
    },
    {
      path: '/automation_TaskCreate',
      name: 'automation_TaskCreate',
      component: TaskCreate,
      meta: { requiresAuth: true },
    },
    {
      path: '/automation_TaskEditor',
      name: 'automation_TaskEditor',
      component: TaskEditor,
      meta: { requiresAuth: true },
    },
    {
      path: '/websites-bookmark',
      name: 'websites-bookmark',
      component: () => import('@/views/websites_bookmark/websites_bookmark.vue'),
      meta: { requiresAuth: true },
    },
    //////////////////////////////////////////////////
    ////////////////////// 404 ///////////////////////
    //////////////////////////////////////////////////
    // 404 catchall Page Not Found
    {
      path: '/:catchAll(.*)',
      name: 'NotFound',
      component: NotFound,
    },
  ],
})

// Keep route access synchronized when the central Axios client determines
// that both the access token and refresh token are no longer usable.
if (typeof window !== 'undefined') {
  window.addEventListener('so-iam-auth-expired', () => {
    const current = router.currentRoute.value
    if (current.name !== 'login') {
      router.replace({
        name: 'login',
        query: current.fullPath ? { redirect: current.fullPath } : {},
      })
    }
  })
}

// ==========================================
// Authentication Guard
// ==========================================

router.beforeEach(async (to) => {
  NProgress.start()
  const userStore = useUserStore()

  // Initialize authentication state
  if (!userStore.initialized) {
    await userStore.initStore()
  }

  const isAuthenticated = userStore.isLoggedIn

  // Protected route
  if (to.meta.requiresAuth && !isAuthenticated) {
    return {
      name: 'login',
      query: {
        redirect: to.fullPath,
      },
    }
  }

  // Guest-only route
  if (to.meta.requiresGuest && isAuthenticated) {
    return {
      name: 'home',
    }
  }

  return true
})

router.afterEach(() => NProgress.done())
router.onError(() => NProgress.done())

export default router
