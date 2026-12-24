<template>
  <div class="dashboard" :class="{ 'sidebar-collapsed': !sidebarOpen }">
    <!-- Topbar -->
    <header class="topbar">
      <div class="greeting">
        <button
          class="menu-toggle"
          type="button"
          @click="toggleSidebar"
          :aria-label="sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'"
        >
          <i class="pi pi-bars" />
        </button>
        <div>
          <h1>
            {{ greeting }}, <span>{{ userName }}</span>
          </h1>
          <p class="datetime">
            <i class="pi pi-calendar" /> {{ formattedDate }}
            <span class="sep">•</span>
            <i class="pi pi-clock" /> {{ formattedTime }}
          </p>
        </div>
      </div>

      <div class="search">
        <i class="pi pi-search search-icon" />
        <input
          v-model="query"
          type="text"
          placeholder="Search or press Enter for Google..."
          @keyup.enter="handleSearch"
        />
      </div>

      <RouterLink to="/ai" class="ai-pill">
        <i class="pi pi-sparkles" />
        <span>AI Assistant</span>
      </RouterLink>

      <div class="avatar" :title="userEmail">{{ userInitials }}</div>
    </header>

    <!-- Error Banner -->
    <div v-if="error" class="dashboard-error">
      <div class="error-info">
        <i class="pi pi-exclamation-triangle" />
        <strong>Dashboard API Error:</strong>
        <span>{{ error }}</span>
      </div>
      <button type="button" @click="loadDashboard"><i class="pi pi-refresh" /> Try again</button>
    </div>

    <!-- Loading Banner -->
    <div v-if="loading" class="loading-banner">
      <i class="pi pi-spin pi-spinner" />
      <span>Loading dashboard data...</span>
    </div>

    <main class="grid">
      <!-- Monthly Grid (Synced with Project Tasks) -->
      <section class="card calendar-card">
        <div class="card-head">
          <div>
            <h3><i class="pi pi-calendar" /> Monthly Grid</h3>
            <small>{{ monthName }} {{ year }}</small>
          </div>
          <div class="calendar-nav">
            <button
              type="button"
              @click="prevMonth"
              aria-label="Previous month"
              title="Previous month"
            >
              <i class="pi pi-chevron-left" />
            </button>
            <button type="button" class="today-btn" @click="goToToday" title="Go to today">
              Today
            </button>
            <button type="button" @click="nextMonth" aria-label="Next month" title="Next month">
              <i class="pi pi-chevron-right" />
            </button>
          </div>
        </div>

        <div class="calendar">
          <span v-for="(d, idx) in weekDays" :key="idx" class="wd">{{ d }}</span>
          <button
            v-for="(day, i) in calendarDays"
            :key="i"
            type="button"
            :class="[
              'day',
              {
                muted: !day.current,
                today: day.isToday,
                selected: day.dateKey === selectedDateKey,
                'has-tasks': day.tasks.length > 0,
              },
            ]"
            :title="dayTooltip(day)"
            @click="selectDay(day)"
          >
            <span class="day-num">{{ day.num }}</span>
            <span v-if="day.tasks.length > 0" class="task-indicators">
              <i class="pi pi-check-square task-icon" />
              <span v-if="day.tasks.length > 1" class="task-count">{{ day.tasks.length }}</span>
            </span>
          </button>
        </div>

        <!-- Selected Day Tasks Preview -->
        <div v-if="selectedDayTasks.length" class="selected-day-tasks">
          <div class="selected-day-head">
            <small>
              <i class="pi pi-list-check" />
              Tasks for {{ selectedDateKey }} ({{ selectedDayTasks.length }})
            </small>
            <RouterLink to="/tasks" class="mini-link">View all →</RouterLink>
          </div>
          <ul>
            <li v-for="(t, idx) in selectedDayTasks.slice(0, 3)" :key="t.id || idx">
              <i
                :class="[
                  'pi',
                  isTaskCompleted(t) ? 'pi-check-circle text-green' : 'pi-circle text-primary',
                ]"
              />
              <span :class="{ completed: isTaskCompleted(t) }">{{ taskTitle(t) }}</span>
            </li>
          </ul>
        </div>
      </section>

      <!-- Daily Inspiration -->
      <section class="card inspiration-card">
        <div class="card-head">
          <h3><i class="pi pi-sun" /> Daily Inspiration</h3>
          <small>So_Iam_OS</small>
        </div>
        <div class="quote-wrap">
          <div class="orb"></div>
          <p class="quote">"{{ quote }}"</p>
        </div>
      </section>

      <!-- Vision Board -->
      <section class="card vision-card">
        <div class="card-head">
          <h3><i class="pi pi-images" /> Vision Board</h3>
          <small>{{ visionIndex + 1 }} / {{ visions.length }}</small>
        </div>
        <div class="vision">
          <img :src="visions[visionIndex].img" :alt="visions[visionIndex].title" />
          <div class="vision-caption">{{ visions[visionIndex].title }}</div>
          <div class="vision-nav">
            <button type="button" @click="prevVision" aria-label="Previous vision">‹</button>
            <button type="button" @click="nextVision" aria-label="Next vision">›</button>
          </div>
        </div>
      </section>

      <!-- Quick & Favorite Links (Synced with /websites-bookmark) -->
      <section class="card links-card">
        <div class="card-head">
          <div>
            <h3><i class="pi pi-bookmark" /> Quick & Favorite Links</h3>
            <small>Synced with Websites Bookmark</small>
          </div>
          <RouterLink to="/websites-bookmark" class="mini-link"> Manage → </RouterLink>
        </div>

        <div class="links">
          <!-- Internal System Modules -->
          <RouterLink
            v-for="mod in moduleLinks"
            :key="mod.route"
            :to="mod.route"
            class="link-chip module-link"
          >
            <span class="dot" :style="{ background: mod.color }"></span>
            <i :class="['pi', mod.icon, 'chip-icon']" />
            <span>{{ mod.name }}</span>
          </RouterLink>

          <!-- External Bookmarks from /websites-bookmark -->
          <a
            v-for="l in favoriteBookmarks"
            :key="l.id || l.url"
            :href="l.url"
            target="_blank"
            rel="noopener noreferrer"
            class="link-chip bookmark-link"
            :title="l.url"
          >
            <span class="dot" :style="{ background: l.color || '#6366f1' }"></span>
            <i class="pi pi-external-link chip-icon-sm" />
            <span>{{ l.name || l.title }}</span>
          </a>

          <div v-if="loadingBookmarks" class="link-chip loading-chip">
            <i class="pi pi-spin pi-spinner" /> Loading bookmarks...
          </div>

          <button type="button" class="link-chip add" @click="addLink">
            <i class="pi pi-plus" /> Add link
          </button>
        </div>
      </section>

      <!-- Habit Streaks -->
      <section class="card">
        <div class="card-head">
          <h3><i class="pi pi-bolt" /> Habit Streaks</h3>
          <small>Daily consistency tracker</small>
        </div>
        <div class="habits">
          <div
            v-for="h in habits"
            :key="h.id"
            class="habit"
            :class="{ 'is-done': h.doneToday }"
            @click="toggleHabit(h)"
          >
            <div class="ring" :class="{ done: h.doneToday }">{{ h.streak }}</div>
            <span>{{ h.name }}</span>
          </div>
        </div>
      </section>

      <!-- High-Level Focus -->
      <section class="card wide">
        <div class="card-head">
          <h3><i class="pi pi-bullseye" /> High-Level Focus</h3>
          <small>Daily / Weekly priorities</small>
        </div>
        <div class="focus-cols">
          <div v-for="col in focusCols" :key="col.key" class="focus-col">
            <div class="col-title">
              {{ col.title }} <small>{{ col.sub }}</small>
            </div>
            <div v-for="(item, i) in col.items" :key="i" class="focus-item">
              <span class="num">{{ i + 1 }}</span>
              <input v-model="item.text" :placeholder="'Priority ' + (i + 1)" />
            </div>
          </div>
        </div>
        <p class="tip">
          <i class="pi pi-info-circle" /> Tip: Keep it short. Focus on what moves the needle this
          week.
        </p>
      </section>

      <!-- Focus Mode -->
      <section class="card">
        <div class="card-head">
          <h3><i class="pi pi-thumbtack" /> Focus Mode</h3>
          <small>Today's favorites</small>
        </div>
        <div class="dropzone" @dragover.prevent @drop="onDrop">
          <span v-if="!focusTasks.length" class="drop-hint">
            <i class="pi pi-arrow-down" /> Drop tasks or priorities here
          </span>
          <div v-for="(t, i) in focusTasks" :key="i" class="task">
            <span>{{ t }}</span>
            <button type="button" @click="removeFocusTask(i)" aria-label="Remove">×</button>
          </div>
        </div>
      </section>

      <!-- Core Values -->
      <section class="card">
        <div class="card-head">
          <h3><i class="pi pi-compass" /> Core Values</h3>
          <small>What guides your decisions</small>
        </div>
        <ul class="values">
          <li v-for="v in coreValues" :key="v"><i class="pi pi-star-fill" /> {{ v }}</li>
        </ul>
      </section>

      <!-- System Radar -->
      <section class="card">
        <div class="card-head">
          <h3><i class="pi pi-chart-bar" /> System Radar</h3>
          <small>Live API metrics</small>
        </div>
        <div class="radar">
          <div v-for="r in radar" :key="r.label" class="bar-row">
            <span>{{ r.label }}</span>
            <div class="bar"><div :style="{ width: r.value + '%' }"></div></div>
            <b>{{ r.value }}%</b>
          </div>
        </div>
      </section>

      <!-- Daily Briefing -->
      <section class="card">
        <div class="card-head">
          <h3><i class="pi pi-file-edit" /> Daily Briefing</h3>
          <RouterLink to="/tasks" class="mini-link">Tasks →</RouterLink>
        </div>
        <ul class="briefing">
          <li v-for="(b, idx) in briefing" :key="idx"><i class="pi pi-angle-right" /> {{ b }}</li>
        </ul>
      </section>

      <!-- Inbox & Tasks -->
      <section class="card">
        <div class="card-head">
          <h3><i class="pi pi-inbox" /> Inbox & Tasks</h3>
          <small>{{ apiTasks.length }} synced</small>
        </div>
        <form class="inbox-form" @submit.prevent="addInbox">
          <input v-model="newInbox" placeholder="Add a note or task..." />
          <button type="submit"><i class="pi pi-plus" /> Add</button>
        </form>
        <ul class="inbox">
          <li
            v-for="(m, i) in inbox"
            :key="i"
            draggable="true"
            @dragstart="onDragStart($event, m)"
            title="Drag to Focus Mode"
          >
            <i class="pi pi-bars drag-handle" />
            <span>{{ m }}</span>
          </li>
        </ul>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted, onBeforeUnmount } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { dashboardService } from '@/services/Core/dashboard'
import { toastNotify } from '@/services/Shared/toastService'

const router = useRouter()

// Sidebar & Layout State
const sidebarOpen = ref(true)
const toggleSidebar = () => {
  sidebarOpen.value = !sidebarOpen.value
}

// API State
const dashboard = ref(null)
const loading = ref(true)
const error = ref(null)

const loadDashboard = async () => {
  loading.value = true
  error.value = null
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
    error.value = msg
    toastNotify.error('Dashboard Error', msg)
  } finally {
    loading.value = false
  }
}

// Bookmarks Sync from /websites-bookmark
const loadingBookmarks = ref(false)
const defaultBookmarks = [
  { id: 'def-1', name: 'ChatGPT', url: 'https://chat.openai.com', color: '#10a37f' },
  { id: 'def-2', name: 'Google Agenda', url: 'https://calendar.google.com', color: '#4285f4' },
  { id: 'def-3', name: 'Google Gemini', url: 'https://gemini.google.com', color: '#6366f1' },
  { id: 'def-4', name: 'YouTube', url: 'https://youtube.com', color: '#ef4444' },
]
const favoriteBookmarks = ref([...defaultBookmarks])

function normalizeBookmarks(list) {
  return list
    .filter((item) => item && (item.url || item.link))
    .map((item, idx) => ({
      id: item.id ?? `bm-${idx}`,
      name: item.name || item.title || item.label || 'Bookmark',
      url: item.url || item.link,
      color: item.color || '#6366f1',
    }))
}

async function loadWebsitesBookmarks() {
  loadingBookmarks.value = true
  try {
    const token = localStorage.getItem('access_token') || localStorage.getItem('token')
    const headers = token ? { Authorization: `Bearer ${token}` } : {}
    const res = await fetch('/api/websites-bookmark/', { headers })
    if (!res.ok) return
    const data = await res.json()
    const items = Array.isArray(data) ? data : data?.results || data?.bookmarks || []
    if (items.length) {
      favoriteBookmarks.value = normalizeBookmarks(items)
    }
  } catch {
    // Fallback to existing bookmarks silently without blocking dashboard
  } finally {
    loadingBookmarks.value = false
  }
}

// User & Greeting
const userName = computed(() => dashboard.value?.user?.name || 'CEO')
const userEmail = computed(() => dashboard.value?.user?.email || 'Personal Account')
const userInitials = computed(() => {
  const name = userName.value.trim()
  if (!name) return 'U'
  const parts = name.split(/\s+/)
  return parts.length === 1
    ? parts[0].slice(0, 2).toUpperCase()
    : (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
})

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour >= 5 && hour < 12) return 'Good Morning'
  if (hour >= 12 && hour < 17) return 'Good Afternoon'
  if (hour >= 17 && hour < 22) return 'Good Evening'
  return 'Good Night'
})

// Clock & Calendar
const currentDate = ref(new Date())
const viewDate = ref(new Date())
const selectedDateKey = ref(formatDateKey(new Date()))
let clockTimer = null

const updateClock = () => {
  currentDate.value = new Date()
}

function formatDateKey(dateObj) {
  const y = dateObj.getFullYear()
  const m = String(dateObj.getMonth() + 1).padStart(2, '0')
  const d = String(dateObj.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}

function extractTaskDateKey(task) {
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

function taskTitle(task) {
  return typeof task === 'string' ? task : task?.title || task?.name || 'Untitled Task'
}

function isTaskCompleted(task) {
  if (!task || typeof task === 'string') return false
  return Boolean(
    task.completed || task.is_completed || task.status === 'completed' || task.status === 'done',
  )
}

const formattedDate = computed(() =>
  currentDate.value.toLocaleDateString('en-US', {
    weekday: 'long',
    month: 'short',
    day: 'numeric',
  }),
)

const formattedTime = computed(() =>
  currentDate.value.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
  }),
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

function dayTooltip(day) {
  if (!day.tasks.length) return day.dateKey
  const titles = day.tasks.slice(0, 3).map(taskTitle).join(', ')
  return `${day.dateKey}: ${day.tasks.length} task(s) — ${titles}`
}

function selectDay(day) {
  selectedDateKey.value = day.dateKey
  if (day.tasks.length) {
    toastNotify.info(`Tasks on ${day.dateKey}`, `You have ${day.tasks.length} task(s) scheduled.`)
  }
}

function prevMonth() {
  viewDate.value = new Date(year.value, monthIndex.value - 1, 1)
}
function nextMonth() {
  viewDate.value = new Date(year.value, monthIndex.value + 1, 1)
}
function goToToday() {
  viewDate.value = new Date()
  selectedDateKey.value = formatDateKey(new Date())
}

// Search
const query = ref('')
const handleSearch = () => {
  const trimmed = query.value.trim()
  if (!trimmed) return
  if (trimmed.startsWith('/')) {
    router.push(trimmed)
    return
  }
  window.open('https://www.google.com/search?q=' + encodeURIComponent(trimmed), '_blank')
}

// Inspiration
const quotes = [
  "You don't have to be great to start, but you have to start to be great.",
  'Focus on being productive instead of busy.',
  'Big results come from small, consistent actions.',
  'Decide what matters most, then protect your time for it.',
]
const quote = computed(() => quotes[currentDate.value.getDate() % quotes.length])

// Vision Board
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

// Module Links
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

// Habits
const habits = reactive([
  { id: 1, name: 'Exercise', streak: 0, doneToday: false },
  { id: 2, name: 'Reading', streak: 0, doneToday: false },
  { id: 3, name: 'Meditation', streak: 0, doneToday: false },
  { id: 4, name: 'Deep Work', streak: 0, doneToday: false },
])

const toggleHabit = (h) => {
  h.doneToday = !h.doneToday
  h.streak += h.doneToday ? 1 : -1
  if (h.streak < 0) h.streak = 0
  if (h.doneToday) {
    toastNotify.success('Habit Completed', `${h.name} streak is now ${h.streak}!`)
  }
}

// High-Level Focus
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

// Focus Mode Drag & Drop
const focusTasks = ref([])
const onDragStart = (event, text) => {
  event.dataTransfer?.setData('text/plain', text)
}
const onDrop = (e) => {
  const text = e.dataTransfer?.getData('text/plain') || e.dataTransfer?.getData('text')
  if (text && !focusTasks.value.includes(text)) {
    focusTasks.value.push(text)
    toastNotify.info('Focus Mode', `Pinned "${text}" to Focus Mode.`)
  }
}
const removeFocusTask = (idx) => {
  focusTasks.value.splice(idx, 1)
}

// Core Values & API Radar
const coreValues = ['Integrity', 'Ownership', 'Customer obsession', 'Long-term thinking']

const calcRatio = (done, total, fallback) => {
  if (!total || total <= 0) return fallback
  return Math.min(100, Math.round((done / total) * 100))
}

const radar = computed(() => {
  const s = dashboard.value?.stats || {}
  return [
    { label: 'Projects', value: calcRatio(s.projects?.completed, s.projects?.total, 72) },
    { label: 'Tasks', value: calcRatio(s.tasks?.completed, s.tasks?.total, 58) },
    { label: 'Goals', value: calcRatio(s.goals?.completed, s.goals?.total, 81) },
    { label: 'Knowledge', value: Math.min(100, (s.knowledge?.total ?? 0) * 10 || 64) },
  ]
})

// Daily Briefing
const recentKnowledge = computed(() => dashboard.value?.recent?.knowledge || [])

const briefing = computed(() => {
  const items = []
  apiTasks.value.slice(0, 3).forEach((t) => {
    items.push(`Task: ${taskTitle(t)}`)
  })
  recentKnowledge.value.slice(0, 2).forEach((k) => {
    items.push(`Knowledge: ${k.title}`)
  })
  if (!items.length) {
    return [
      'Review active projects & priorities',
      'Check pending tasks for today',
      'Update goals & knowledge notes',
    ]
  }
  return items
})

// Inbox
const inbox = ref(['Reply to partner email', 'Approve Q4 budget'])
const newInbox = ref('')
const addInbox = () => {
  const val = newInbox.value.trim()
  if (!val) return
  inbox.value.unshift(val)
  newInbox.value = ''
  toastNotify.success('Task Added', `Added "${val}" to Inbox.`)
}

onMounted(() => {
  loadDashboard()
  loadWebsitesBookmarks()
  clockTimer = window.setInterval(updateClock, 1000)
})

onBeforeUnmount(() => {
  if (clockTimer) {
    window.clearInterval(clockTimer)
    clockTimer = null
  }
})
</script>
