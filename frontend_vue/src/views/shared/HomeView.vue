<template>
  <div class="dashboard" :class="{ 'sidebar-collapsed': !sidebarOpen }">
    <header class="topbar">
      <div class="greeting">
        <button
          class="menu-toggle"
          type="button"
          @click="toggleSidebar"
          :aria-label="sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'"
        >
          ☰
        </button>
        <div>
          <h1>
            {{ greeting }}, <span>{{ userName }}</span>
          </h1>
          <p>{{ formattedDate }} • {{ formattedTime }}</p>
        </div>
      </div>

      <div class="search">
        <input
          v-model="query"
          type="text"
          placeholder="Search or press Enter for Google..."
          @keyup.enter="handleSearch"
        />
      </div>

      <RouterLink to="/ai" class="ai-pill">✦ AI Assistant</RouterLink>

      <div class="avatar" :title="userEmail">{{ userInitials }}</div>
    </header>

    <div v-if="error" class="dashboard-error">
      <div>
        <strong>Dashboard API Error:</strong>
        <span>{{ error }}</span>
      </div>
      <button type="button" @click="loadDashboard">Try again</button>
    </div>

    <div v-if="loading" class="loading-banner">Loading dashboard data...</div>

    <main class="grid">
      <!-- Monthly Grid -->
      <section class="card">
        <div class="card-head">
          <h3>Monthly Grid</h3>
          <small>{{ monthName }} {{ year }}</small>
        </div>
        <div class="calendar">
          <span v-for="(d, idx) in weekDays" :key="idx" class="wd">{{ d }}</span>
          <span
            v-for="(day, i) in calendarDays"
            :key="i"
            :class="['day', { muted: !day.current, today: day.isToday }]"
          >
            {{ day.num }}
          </span>
        </div>
      </section>

      <!-- Daily Inspiration -->
      <section class="card">
        <div class="card-head">
          <h3>Daily Inspiration</h3>
          <small>So_Iam_OS</small>
        </div>
        <div class="quote-wrap">
          <div class="orb"></div>
          <p class="quote">"{{ quote }}"</p>
        </div>
      </section>

      <!-- Vision Board -->
      <section class="card">
        <div class="card-head">
          <h3>Vision Board</h3>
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

      <!-- Favorite & System Links -->
      <section class="card">
        <div class="card-head">
          <h3>Quick & Favorite Links</h3>
          <small>Modules & Tools</small>
        </div>
        <div class="links">
          <RouterLink
            v-for="mod in moduleLinks"
            :key="mod.route"
            :to="mod.route"
            class="module-link"
          >
            <span class="dot" :style="{ background: mod.color }"></span>{{ mod.name }}
          </RouterLink>
          <a v-for="l in links" :key="l.name" :href="l.url" target="_blank" rel="noopener">
            <span class="dot" :style="{ background: l.color }"></span>{{ l.name }}
          </a>
          <button type="button" class="add" @click="addLink">+ Add link</button>
        </div>
      </section>

      <!-- Habit Streaks -->
      <section class="card">
        <div class="card-head">
          <h3>Habit Streaks</h3>
          <small>Daily consistency tracker</small>
        </div>
        <div class="habits">
          <div v-for="h in habits" :key="h.id" class="habit" @click="toggleHabit(h)">
            <div class="ring" :class="{ done: h.doneToday }">{{ h.streak }}</div>
            <span>{{ h.name }}</span>
          </div>
        </div>
      </section>

      <!-- High-Level Focus -->
      <section class="card wide">
        <div class="card-head">
          <h3>High-Level Focus</h3>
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
        <p class="tip">Tip: Keep it short. Focus on what moves the needle this week.</p>
      </section>

      <!-- Focus Mode -->
      <section class="card">
        <div class="card-head">
          <h3>Focus Mode</h3>
          <small>Today's favorites</small>
        </div>
        <div class="dropzone" @dragover.prevent @drop="onDrop">
          <span v-if="!focusTasks.length">Drop tasks or priorities here</span>
          <div v-for="(t, i) in focusTasks" :key="i" class="task">
            {{ t }}
            <button type="button" @click="focusTasks.splice(i, 1)">×</button>
          </div>
        </div>
      </section>

      <!-- Core Values -->
      <section class="card">
        <div class="card-head">
          <h3>Core Values</h3>
          <small>What guides your decisions</small>
        </div>
        <ul class="values">
          <li v-for="v in coreValues" :key="v">{{ v }}</li>
        </ul>
      </section>

      <!-- System Radar (Real API Stats) -->
      <section class="card">
        <div class="card-head">
          <h3>System Radar</h3>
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

      <!-- Daily Briefing (API Tasks & Knowledge) -->
      <section class="card">
        <div class="card-head">
          <h3>Daily Briefing</h3>
          <RouterLink to="/tasks" class="mini-link">Tasks →</RouterLink>
        </div>
        <ul class="briefing">
          <li v-for="(b, idx) in briefing" :key="idx">{{ b }}</li>
        </ul>
      </section>

      <!-- Inbox (Synced with API Tasks) -->
      <section class="card">
        <div class="card-head">
          <h3>Inbox & Tasks</h3>
          <small>{{ apiTasks.length }} synced</small>
        </div>
        <form class="inbox-form" @submit.prevent="addInbox">
          <input v-model="newInbox" placeholder="Add a note or task..." />
          <button type="submit">Add</button>
        </form>
        <ul class="inbox">
          <li
            v-for="(m, i) in inbox"
            :key="i"
            draggable="true"
            @dragstart="onDragStart($event, m)"
            title="Drag to Focus Mode"
          >
            {{ m }}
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
  } catch (err) {
    error.value =
      err?.response?.data?.detail ||
      err?.response?.data?.message ||
      err?.message ||
      'Unable to load dashboard data.'
  } finally {
    loading.value = false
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
let clockTimer = null
const updateClock = () => {
  currentDate.value = new Date()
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

const year = computed(() => currentDate.value.getFullYear())
const monthIndex = computed(() => currentDate.value.getMonth())
const monthName = computed(() => currentDate.value.toLocaleString('en-US', { month: 'long' }))
const weekDays = ['S', 'M', 'T', 'W', 'T', 'F', 'S']

const calendarDays = computed(() => {
  const y = year.value
  const m = monthIndex.value
  const todayNum = currentDate.value.getDate()
  const first = new Date(y, m, 1).getDay()
  const daysInMonth = new Date(y, m + 1, 0).getDate()
  const prevDays = new Date(y, m, 0).getDate()
  const cells = []

  for (let i = first - 1; i >= 0; i--) {
    cells.push({ num: prevDays - i, current: false })
  }
  for (let d = 1; d <= daysInMonth; d++) {
    cells.push({ num: d, current: true, isToday: d === todayNum })
  }
  while (cells.length % 7 !== 0) {
    cells.push({ num: cells.length - (first + daysInMonth) + 1, current: false })
  }
  return cells
})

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

// Module & Favorite Links
const moduleLinks = [
  { name: 'Projects', route: '/projects', color: '#8b5cf6' },
  { name: 'Tasks', route: '/tasks', color: '#10b981' },
  { name: 'Goals', route: '/goals', color: '#f59e0b' },
  { name: 'Knowledge', route: '/knowledge', color: '#3b82f6' },
]

const links = reactive([
  { name: 'ChatGPT', url: 'https://chat.openai.com', color: '#10a37f' },
  { name: 'Google Agenda', url: 'https://calendar.google.com', color: '#4285f4' },
  { name: 'Google Gemini', url: 'https://gemini.google.com', color: '#6366f1' },
  { name: 'Youtube', url: 'https://youtube.com', color: '#ef4444' },
])

const addLink = () => {
  const name = window.prompt('Link name?')
  const url = window.prompt('URL (https://...)?')
  if (name && url) {
    links.push({ name, url, color: '#64748b' })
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
  }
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
    {
      label: 'Projects',
      value: calcRatio(s.projects?.completed, s.projects?.total, 72),
    },
    {
      label: 'Tasks',
      value: calcRatio(s.tasks?.completed, s.tasks?.total, 58),
    },
    {
      label: 'Goals',
      value: calcRatio(s.goals?.completed, s.goals?.total, 81),
    },
    {
      label: 'Knowledge',
      value: Math.min(100, (s.knowledge?.total ?? 0) * 10 || 64),
    },
  ]
})

// API Tasks & Daily Briefing
const apiTasks = computed(() => dashboard.value?.tasks || [])
const recentKnowledge = computed(() => dashboard.value?.recent?.knowledge || [])

const briefing = computed(() => {
  const items = []
  apiTasks.value.slice(0, 3).forEach((t) => {
    items.push(`Task: ${typeof t === 'string' ? t : t.title}`)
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
}

onMounted(() => {
  loadDashboard()
  clockTimer = window.setInterval(updateClock, 1000)
})

onBeforeUnmount(() => {
  if (clockTimer) {
    window.clearInterval(clockTimer)
    clockTimer = null
  }
})
</script>
