<template>
  <div
    class="min-h-screen flex flex-col bg-surface-50 dark:bg-surface-900 text-surface-900 dark:text-surface-0"
    :class="{ 'sidebar-collapsed': !sidebarOpen }"
  >
    <DashboardTopbar
      v-model:query="query"
      :sidebar-open="sidebarOpen"
      :greeting="greeting"
      :user-name="userName"
      :user-email="userEmail"
      :user-initials="userInitials"
      :formatted-date="formattedDate"
      :formatted-time="formattedTime"
      :loading="loading"
      @toggle-sidebar="sidebarOpen = !sidebarOpen"
      @search="handleSearch"
      @refresh="refreshAll"
    />

    <main
      class="flex-1 w-full max-w-[1440px] mx-auto p-4 md:p-6 grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5"
    >
      <DashboardCalendarCard
        :month-name="monthName"
        :year="year"
        :week-days="weekDays"
        :calendar-days="calendarDays"
        :selected-date-key="selectedDateKey"
        :selected-day-tasks="selectedDayTasks"
        :day-tooltip="dayTooltip"
        :task-title="taskTitle"
        :is-task-completed="isTaskCompleted"
        @prev-month="prevMonth"
        @go-today="goToToday"
        @next-month="nextMonth"
        @select-day="selectDay"
      />

      <DashboardInspirationCard :quote="quote" />

      <DashboardVisionCard
        :visions="visions"
        :index="visionIndex"
        @prev="prevVision"
        @next="nextVision"
      />

      <DashboardLinksCard
        :module-links="moduleLinks"
        :bookmarks="favoriteBookmarks"
        @add-link="addLink"
      />

      <DashboardHabitsCard :habits="habits" @toggle="toggleHabit" />

      <div class="xl:col-span-2">
        <DashboardFocusCard :columns="focusCols" @save="saveFocus" />
      </div>

      <DashboardFocusModeCard :tasks="focusTasks" @drop="onDrop" @remove="removeFocusTask" />

      <DashboardValuesCard :values="coreValues" />

      <DashboardRadarCard :items="radar" />

      <DashboardBriefingCard :items="briefing" />

      <DashboardInboxCard
        v-model:new-item="newInbox"
        :items="inbox"
        :synced-count="apiTasks.length"
        @add="addInbox"
        @drag-start="onDragStart"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import DashboardTopbar from '@/components/dashboard/DashboardTopbar.vue'
import DashboardCalendarCard from '@/components/dashboard/DashboardCalendarCard.vue'
import DashboardInspirationCard from '@/components/dashboard/DashboardInspirationCard.vue'
import DashboardVisionCard from '@/components/dashboard/DashboardVisionCard.vue'
import DashboardLinksCard from '@/components/dashboard/DashboardLinksCard.vue'
import DashboardHabitsCard from '@/components/dashboard/DashboardHabitsCard.vue'
import DashboardFocusCard from '@/components/dashboard/DashboardFocusCard.vue'
import DashboardFocusModeCard from '@/components/dashboard/DashboardFocusModeCard.vue'
import DashboardValuesCard from '@/components/dashboard/DashboardValuesCard.vue'
import DashboardRadarCard from '@/components/dashboard/DashboardRadarCard.vue'
import DashboardBriefingCard from '@/components/dashboard/DashboardBriefingCard.vue'
import DashboardInboxCard from '@/components/dashboard/DashboardInboxCard.vue'
import { dashboardService } from '@/services/Core/dashboard'
import { toastNotify } from '@/services/Shared/toastService'

const FOCUS_STORAGE_KEY = 'so_iam_os_home_focus_v1'
const router = useRouter()

const sidebarOpen = ref(true)
const dashboard = ref(null)
const loading = ref(true)

const formatDateKey = (dateObj) => {
  const y = dateObj.getFullYear()
  const m = String(dateObj.getMonth() + 1).padStart(2, '0')
  const d = String(dateObj.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}

const currentDate = ref(new Date())
const viewDate = ref(new Date())
const selectedDateKey = ref(formatDateKey(new Date()))
let clockTimer = null

const inbox = ref(['Reply to partner email', 'Approve Q4 budget'])
const newInbox = ref('')

const defaultBookmarks = [
  { id: 'def-1', name: 'ChatGPT', url: 'https://chat.openai.com', color: '#10a37f' },
  { id: 'def-2', name: 'Google Agenda', url: 'https://calendar.google.com', color: '#4285f4' },
  { id: 'def-3', name: 'Google Gemini', url: 'https://gemini.google.com', color: '#6366f1' },
  { id: 'def-4', name: 'YouTube', url: 'https://youtube.com', color: '#ef4444' },
]
const favoriteBookmarks = ref([...defaultBookmarks])

const normalizeBookmarks = (list) =>
  list
    .filter((item) => item && (item.url || item.link))
    .map((item, idx) => ({
      id: item.id ?? `bm-${idx}`,
      name: item.name || item.title || item.label || 'Bookmark',
      url: item.url || item.link,
      color: item.color || '#6366f1',
    }))

const loadDashboard = async () => {
  loading.value = true
  try {
    const data = await dashboardService.get()
    dashboard.value = data
    if (Array.isArray(data?.tasks) && data.tasks.length) {
      inbox.value = data.tasks.map((t) => (typeof t === 'string' ? t : t.title)).filter(Boolean)
    }
    if (Array.isArray(data?.bookmarks) && data.bookmarks.length) {
      favoriteBookmarks.value = normalizeBookmarks(data.bookmarks)
    }
  } catch (err) {
    const msg =
      err?.response?.data?.detail ||
      err?.response?.data?.message ||
      err?.message ||
      'Unable to load dashboard data.'
    toastNotify.error('Dashboard Error', msg)
  } finally {
    loading.value = false
  }
}

const loadWebsitesBookmarks = async () => {
  try {
    const token = localStorage.getItem('access_token') || localStorage.getItem('token')
    const headers = token ? { Authorization: `Bearer ${token}` } : {}
    const res = await fetch('/api/websites-bookmark/', { headers })
    if (!res.ok) return
    const data = await res.json()
    const items = Array.isArray(data) ? data : data?.results || data?.bookmarks || []
    if (items.length) favoriteBookmarks.value = normalizeBookmarks(items)
  } catch {
    // الإبقاء على الروابط الافتراضية دون تعطيل الصفحة
  }
}

const refreshAll = () => Promise.allSettled([loadDashboard(), loadWebsitesBookmarks()])

const userName = computed(() => dashboard.value?.user?.name || 'CEO')
const userEmail = computed(() => dashboard.value?.user?.email || 'Personal Account')
const userInitials = computed(() => {
  const parts = userName.value.trim().split(/\s+/)
  return parts.length === 1
    ? (parts[0] || 'U').slice(0, 2).toUpperCase()
    : (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
})

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour >= 5 && hour < 12) return 'Good Morning'
  if (hour >= 12 && hour < 17) return 'Good Afternoon'
  if (hour >= 17 && hour < 22) return 'Good Evening'
  return 'Good Night'
})

const formattedDate = computed(() =>
  currentDate.value.toLocaleDateString('en-US', {
    weekday: 'long',
    month: 'short',
    day: 'numeric',
  }),
)
const formattedTime = computed(() =>
  currentDate.value.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
)

const extractTaskDateKey = (task) => {
  if (!task || typeof task === 'string') return null
  const raw = task.due_date || task.deadline || task.scheduled_date || task.date || task.created_at
  if (!raw) return null
  const parsed = new Date(raw)
  if (Number.isNaN(parsed.getTime())) {
    const match = String(raw).match(/^(\d{4}-\d{2}-\d{2})/)
    return match ? match[1] : null
  }
  return formatDateKey(parsed)
}

const taskTitle = (task) =>
  typeof task === 'string' ? task : task?.title || task?.name || 'Untitled Task'
const isTaskCompleted = (task) =>
  typeof task === 'object' &&
  Boolean(
    task?.completed ||
    task?.is_completed ||
    task?.status === 'completed' ||
    task?.status === 'done',
  )

const year = computed(() => viewDate.value.getFullYear())
const monthIndex = computed(() => viewDate.value.getMonth())
const monthName = computed(() => viewDate.value.toLocaleString('en-US', { month: 'long' }))
const weekDays = ['S', 'M', 'T', 'W', 'T', 'F', 'S']
const apiTasks = computed(() => dashboard.value?.tasks || [])

const tasksByDate = computed(() => {
  const map = new Map()
  apiTasks.value.forEach((t) => {
    const key = extractTaskDateKey(t)
    if (!key) return
    if (!map.has(key)) map.set(key, [])
    map.get(key).push(t)
  })
  return map
})

const calendarDays = computed(() => {
  const y = year.value
  const m = monthIndex.value
  const todayKey = formatDateKey(currentDate.value)
  const first = new Date(y, m, 1).getDay()
  const daysInMonth = new Date(y, m + 1, 0).getDate()
  const prevDays = new Date(y, m, 0).getDate()
  const cells = []
  for (let i = first - 1; i >= 0; i--) {
    const dObj = new Date(y, m - 1, prevDays - i)
    const key = formatDateKey(dObj)
    cells.push({
      num: prevDays - i,
      current: false,
      isToday: key === todayKey,
      dateKey: key,
      tasks: tasksByDate.value.get(key) || [],
    })
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const dObj = new Date(y, m, d)
    const key = formatDateKey(dObj)
    cells.push({
      num: d,
      current: true,
      isToday: key === todayKey,
      dateKey: key,
      tasks: tasksByDate.value.get(key) || [],
    })
  }
  while (cells.length % 7 !== 0) {
    const nextDay = cells.length - (first + daysInMonth) + 1
    const dObj = new Date(y, m + 1, nextDay)
    const key = formatDateKey(dObj)
    cells.push({
      num: nextDay,
      current: false,
      isToday: key === todayKey,
      dateKey: key,
      tasks: tasksByDate.value.get(key) || [],
    })
  }
  return cells
})

const selectedDayTasks = computed(() => tasksByDate.value.get(selectedDateKey.value) || [])
const dayTooltip = (day) =>
  day.tasks.length
    ? `${day.dateKey}: ${day.tasks.length} task(s) — ${day.tasks.slice(0, 3).map(taskTitle).join(', ')}`
    : day.dateKey

const selectDay = (day) => {
  selectedDateKey.value = day.dateKey
  if (day.tasks.length) {
    toastNotify.info(`Tasks on ${day.dateKey}`, `You have ${day.tasks.length} task(s) scheduled.`)
  }
}

const prevMonth = () => {
  viewDate.value = new Date(year.value, monthIndex.value - 1, 1)
}
const nextMonth = () => {
  viewDate.value = new Date(year.value, monthIndex.value + 1, 1)
}
const goToToday = () => {
  viewDate.value = new Date()
  selectedDateKey.value = formatDateKey(new Date())
}

const query = ref('')
const handleSearch = () => {
  const trimmed = query.value.trim()
  if (!trimmed) return
  if (trimmed.startsWith('/')) {
    router.push(trimmed)
    return
  }
  window.open(
    `https://www.google.com/search?q=${encodeURIComponent(trimmed)}`,
    '_blank',
    'noopener,noreferrer',
  )
}

const quotes = [
  "You don't have to be great to start, but you have to start to be great.",
  'Focus on being productive instead of busy.',
  'Big results come from small, consistent actions.',
  'Decide what matters most, then protect your time for it.',
]
const quote = computed(() => quotes[currentDate.value.getDate() % quotes.length])

const visions = [
  { title: 'Dream car', img: 'https://images.unsplash.com/photo-1494976388531-d1058494cdd8?w=600' },
  {
    title: 'Growth goals',
    img: 'https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=600',
  },
  {
    title: 'Team success',
    img: 'https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=600',
  },
]
const visionIndex = ref(0)
const nextVision = () => {
  visionIndex.value = (visionIndex.value + 1) % visions.length
}
const prevVision = () => {
  visionIndex.value = (visionIndex.value - 1 + visions.length) % visions.length
}

const moduleLinks = [
  { name: 'Projects', route: '/projects', color: '#8b5cf6', icon: 'pi-briefcase' },
  { name: 'Tasks', route: '/tasks', color: '#10b981', icon: 'pi-check-square' },
  { name: 'Goals', route: '/goals', color: '#f59e0b', icon: 'pi-flag' },
  { name: 'Knowledge', route: '/knowledge', color: '#3b82f6', icon: 'pi-book' },
]

const addLink = () => {
  const name = window.prompt('Link name?')
  const url = window.prompt('URL (https://...)?')
  if (name && url) {
    favoriteBookmarks.value.push({
      id: `local-${Date.now()}`,
      name,
      url: url.startsWith('http') ? url : `https://${url}`,
      color: '#64748b',
    })
    toastNotify.success('Link Added', `Added "${name}" to Quick Links.`)
  }
}

const habits = reactive([
  { id: 1, name: 'Exercise', streak: 0, doneToday: false },
  { id: 2, name: 'Reading', streak: 0, doneToday: false },
  { id: 3, name: 'Meditation', streak: 0, doneToday: false },
  { id: 4, name: 'Deep Work', streak: 0, doneToday: false },
])

const toggleHabit = (h) => {
  h.doneToday = !h.doneToday
  h.streak = Math.max(0, h.streak + (h.doneToday ? 1 : -1))
  if (h.doneToday) toastNotify.success('Habit Completed', `${h.name} streak is now ${h.streak}!`)
}

const focusCols = reactive([
  {
    key: 'daily',
    title: 'Top 3 Today',
    sub: 'Daily',
    items: [{ text: '' }, { text: '' }, { text: '' }],
  },
  {
    key: 'weekly',
    title: 'Top 3 This Week',
    sub: 'Weekly',
    items: [{ text: '' }, { text: '' }, { text: '' }],
  },
])
const focusTasks = ref([])

const saveFocus = () => {
  try {
    localStorage.setItem(
      FOCUS_STORAGE_KEY,
      JSON.stringify({ cols: focusCols, pinned: focusTasks.value }),
    )
    toastNotify.success('Focus Saved', 'Saved your priorities and pinned tasks.')
  } catch {
    toastNotify.error('Save Failed', 'Unable to save focus state locally.')
  }
}

const onDragStart = (event, text) => event.dataTransfer?.setData('text/plain', text)
const onDrop = (e) => {
  const text = e.dataTransfer?.getData('text/plain') || e.dataTransfer?.getData('text')
  if (text && !focusTasks.value.includes(text)) {
    focusTasks.value.push(text)
    toastNotify.info('Focus Mode', `Pinned "${text}" to Focus Mode.`)
  }
}
const removeFocusTask = (idx) => focusTasks.value.splice(idx, 1)

const coreValues = ['Integrity', 'Ownership', 'Customer obsession', 'Long-term thinking']
const calcRatio = (done, total, fallback) =>
  !total || total <= 0 ? fallback : Math.min(100, Math.round((done / total) * 100))

const radar = computed(() => {
  const s = dashboard.value?.stats || {}
  return [
    { label: 'Projects', value: calcRatio(s.projects?.completed, s.projects?.total, 72) },
    { label: 'Tasks', value: calcRatio(s.tasks?.completed, s.tasks?.total, 58) },
    { label: 'Goals', value: calcRatio(s.goals?.completed, s.goals?.total, 81) },
    { label: 'Knowledge', value: Math.min(100, (s.knowledge?.total ?? 0) * 10 || 64) },
  ]
})

const recentKnowledge = computed(() => dashboard.value?.recent?.knowledge || [])
const briefing = computed(() => {
  const items = [
    ...apiTasks.value.slice(0, 3).map((t) => `Task: ${taskTitle(t)}`),
    ...recentKnowledge.value.slice(0, 2).map((k) => `Knowledge: ${k.title}`),
  ]
  return items.length
    ? items
    : [
        'Review active projects & priorities',
        'Check pending tasks for today',
        'Update goals & knowledge notes',
      ]
})

const addInbox = () => {
  const val = newInbox.value.trim()
  if (!val) return
  inbox.value.unshift(val)
  newInbox.value = ''
  toastNotify.success('Task Added', `Added "${val}" to Inbox.`)
}

watch(
  focusTasks,
  () => {
    try {
      const saved = JSON.parse(localStorage.getItem(FOCUS_STORAGE_KEY) || '{}')
      localStorage.setItem(
        FOCUS_STORAGE_KEY,
        JSON.stringify({ ...saved, pinned: focusTasks.value }),
      )
    } catch {}
  },
  { deep: true },
)

onMounted(() => {
  try {
    const saved = JSON.parse(localStorage.getItem(FOCUS_STORAGE_KEY) || 'null')
    if (Array.isArray(saved?.pinned)) focusTasks.value = saved.pinned
    if (Array.isArray(saved?.cols)) {
      saved.cols.forEach((col, i) => {
        if (focusCols[i] && Array.isArray(col?.items)) {
          col.items.forEach((it, j) => {
            if (focusCols[i].items[j]) focusCols[i].items[j].text = it?.text || ''
          })
        }
      })
    }
  } catch {}
  refreshAll()
  clockTimer = window.setInterval(() => {
    currentDate.value = new Date()
  }, 1000)
})

onBeforeUnmount(() => {
  if (clockTimer) window.clearInterval(clockTimer)
})
</script>
