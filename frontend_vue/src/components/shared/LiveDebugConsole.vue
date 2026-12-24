<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useToast } from 'primevue/usetoast'
import { DEBUG_WS_URL } from '@/services/Shared/apiConfig'

// --- Configuration ---
const enabled = import.meta.env.DEV || import.meta.env.VITE_DEBUG_CONSOLE === 'true'
const wsEnabled = import.meta.env.VITE_DEBUG_CONSOLE === 'true'
const WS_URL = DEBUG_WS_URL
const MAX_LOGS = 500

// --- PrimeVue Services ---
const toast = useToast()

// --- UI States ---
const open = ref(false)
const minimized = ref(false)
const paused = ref(false)
const autoScroll = ref(true)
const searchQuery = ref('')
const activeFilter = ref('all') // 'all' | 'error' | 'warn' | 'network' | 'pinia'
const viewMode = ref('split') // 'split' | 'client' | 'backend'
const expandedIds = ref(new Set())

// --- Telemetry & Socket States ---
const logs = ref([])
const status = ref('closed') // 'connecting' | 'connected' | 'closed' | 'error'
let ws = null
let reconnectTimer = null

const frontendConsoleEl = ref(null)
const backendConsoleEl = ref(null)

// --- Filter Tabs Definition (PrimeIcons) ---
const filterTabs = [
  { id: 'all', label: 'All Events', icon: 'pi pi-list', severity: 'secondary' },
  { id: 'error', label: 'Errors', icon: 'pi pi-times-circle', severity: 'danger' },
  { id: 'warn', label: 'Warnings', icon: 'pi pi-exclamation-triangle', severity: 'warn' },
  { id: 'network', label: 'Network & API', icon: 'pi pi-arrow-right-arrow-left', severity: 'info' },
  { id: 'pinia', label: 'Pinia / State', icon: 'pi pi-database', severity: 'help' },
]

// --- View Mode Options ---
const viewModeOptions = [
  { label: 'Split', value: 'split', icon: 'pi pi-th-large' },
  { label: 'Frontend', value: 'client', icon: 'pi pi-desktop' },
  { label: 'Backend', value: 'backend', icon: 'pi pi-server' },
]

// --- PrimeVue Toast Helper ---
function notify(summary, detail, severity = 'success') {
  toast.add({
    severity,
    summary,
    detail,
    life: 2500,
  })
}

// --- Clipboard Copy Helper ---
async function copyToClipboard(text, successMsg = 'تم النسخ إلى الحافظة بنجاح') {
  try {
    await navigator.clipboard.writeText(text)
    notify('نسخ البيانات', successMsg, 'success')
  } catch {
    notify('خطأ في النسخ', 'فشل الوصول إلى الحافظة', 'error')
  }
}

// --- Payload Expand / Collapse Helpers ---
function isExpanded(id) {
  return expandedIds.value.has(id)
}

function togglePayload(id) {
  const next = new Set(expandedIds.value)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  expandedIds.value = next
}

function expandAllPayloads() {
  const next = new Set()
  filteredLogs.value.forEach((l) => {
    if (l.formattedPayload) next.add(l.id)
  })
  expandedIds.value = next
  notify('توسيع البيانات', 'تم عرض جميع تفاصيل الـ JSON', 'info')
}

function collapseAllPayloads() {
  expandedIds.value = new Set()
  notify('طي البيانات', 'تم إخفاء جميع تفاصيل الـ JSON', 'info')
}

// --- Extract Helpful API Meta (Status / Duration) ---
function extractMetaBadge(payload) {
  if (!payload || typeof payload !== 'object') return null
  const statusCode = payload.status ?? payload.statusCode ?? payload.response?.status
  const duration = payload.durationMs ?? payload.duration ?? payload.elapsedMs
  const parts = []
  if (statusCode !== undefined && statusCode !== null) parts.push(`HTTP ${statusCode}`)
  if (duration !== undefined && duration !== null) parts.push(`${duration}ms`)
  return parts.length ? parts.join(' • ') : null
}

// --- Level Visual Config (PrimeVue Severities & PrimeIcons) ---
function getLevelMeta(level) {
  switch (level) {
    case 'error':
      return {
        icon: 'pi pi-times-circle',
        severity: 'danger',
        borderClass: 'border-l-4 border-l-red-500 bg-red-500/5 border-red-500/25',
      }
    case 'warn':
    case 'warning':
      return {
        icon: 'pi pi-exclamation-triangle',
        severity: 'warn',
        borderClass: 'border-l-4 border-l-amber-500 bg-amber-500/5 border-amber-500/25',
      }
    case 'success':
      return {
        icon: 'pi pi-check-circle',
        severity: 'success',
        borderClass: 'border-l-4 border-l-emerald-500 bg-emerald-500/5 border-emerald-500/20',
      }
    case 'debug':
      return {
        icon: 'pi pi-code',
        severity: 'secondary',
        borderClass: 'border-l-4 border-l-slate-400 border-outline-variant/30',
      }
    default:
      return {
        icon: 'pi pi-info-circle',
        severity: 'info',
        borderClass: 'border-l-4 border-l-sky-500 border-outline-variant/25',
      }
  }
}

function getStatusSeverity(socketStatus) {
  if (socketStatus === 'connected') return 'success'
  if (socketStatus === 'connecting') return 'warn'
  return 'danger'
}

function scrollPanelToBottom(panelKey) {
  nextTick(() => {
    const el = panelKey === 'backend' ? backendConsoleEl.value : frontendConsoleEl.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

// --- Add Log Entry ---
const addLog = (entry) => {
  if (paused.value) return

  const normalizedSource = (entry.source || 'APP').toUpperCase()
  const normalizedLevel = (entry.level || 'info').toLowerCase()
  const formattedPayload = entry.payload ? JSON.stringify(entry.payload, null, 2) : null
  const logId = crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`

  const newEntry = {
    id: logId,
    time:
      entry.time ||
      new Date().toLocaleTimeString('en-GB', { hour12: false, fractionalSecondDigits: 3 }),
    level: normalizedLevel,
    source: normalizedSource,
    message: entry.message || '',
    payload: entry.payload || null,
    formattedPayload,
    metaBadge: extractMetaBadge(entry.payload),
    searchableText:
      `${entry.message || ''} ${normalizedSource} ${formattedPayload || ''}`.toLowerCase(),
    isBackend:
      entry.payload?.type === 'log' ||
      [
        'AI',
        'DJANGO',
        'SQL',
        'CELERY',
        'BACKEND',
        'AGENTS',
        'AUTOMATION',
        'CORE',
        'TASKS',
        'PROJECTS',
      ].includes(normalizedSource),
  }

  logs.value.push(newEntry)
  if (logs.value.length > MAX_LOGS) {
    const removed = logs.value.shift()
    if (removed && expandedIds.value.has(removed.id)) {
      const next = new Set(expandedIds.value)
      next.delete(removed.id)
      expandedIds.value = next
    }
  }

  // توسيع الأخطاء تلقائياً لتسهيل رؤيتها
  if (normalizedLevel === 'error' && formattedPayload) {
    const next = new Set(expandedIds.value)
    next.add(logId)
    expandedIds.value = next
  }

  if (autoScroll.value && !minimized.value) {
    scrollPanelToBottom(newEntry.isBackend ? 'backend' : 'client')
  }
}

// --- WebSocket Connection ---
function connect() {
  if (!enabled || !wsEnabled || !open.value || ws) return

  clearTimeout(reconnectTimer)
  status.value = 'connecting'

  try {
    ws = new WebSocket(WS_URL)

    ws.onopen = () => {
      status.value = 'connected'
      addLog({
        level: 'success',
        message: 'Connected to Django Debug Kernel',
        source: 'WEBSOCKET',
      })
    }

    ws.onmessage = (e) => {
      try {
        const d = JSON.parse(e.data)
        addLog({
          level: d.level || 'info',
          message: d.message || '',
          source: d.source || 'DJANGO',
          payload: d,
        })
      } catch {
        addLog({ level: 'info', message: e.data, source: 'DJANGO' })
      }
    }

    ws.onerror = () => {
      status.value = 'error'
    }

    ws.onclose = () => {
      status.value = 'closed'
      ws = null
      if (open.value) {
        reconnectTimer = setTimeout(connect, 3000)
      }
    }
  } catch {
    status.value = 'error'
  }
}

function disconnect() {
  clearTimeout(reconnectTimer)
  if (ws) {
    ws.onclose = null
    ws.close()
    ws = null
  }
  status.value = 'closed'
}

function reconnectNow() {
  disconnect()
  if (open.value) {
    notify('إعادة الاتصال', 'جاري الاتصال بالـ Debug Socket...', 'info')
    connect()
  }
}

function toggle() {
  open.value = !open.value
  localStorage.setItem('debug_console_open', String(open.value))
  if (open.value) connect()
  else disconnect()
}

// --- Event Listeners ---
function onApi(e) {
  const d = e.detail || {}
  addLog({
    level: d.phase === 'error' ? 'error' : d.phase === 'response' ? 'success' : 'info',
    source: 'API',
    message: `${d.method || ''} ${d.url || ''}`.trim(),
    payload: d,
  })
}

function onKeydown(e) {
  if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'd') {
    e.preventDefault()
    toggle()
  }
}

// --- Actions ---
function clearLogs() {
  logs.value = []
  expandedIds.value = new Set()
  notify('تفريغ السجلات', 'تم مسح جميع السجلات بنجاح', 'success')
}

function copyAllConsole() {
  if (!filteredLogs.value.length) {
    return notify('تنبيه', 'لا توجد سجلات مطابقة لنسخها', 'warn')
  }
  const text = filteredLogs.value
    .map(
      (x) =>
        `[${x.time}] [${x.source}] [${x.level.toUpperCase()}]: ${x.message}${
          x.metaBadge ? ` (${x.metaBadge})` : ''
        }${x.formattedPayload ? `\nPayload:\n${x.formattedPayload}` : ''}`,
    )
    .join('\n' + '-'.repeat(40) + '\n')
  copyToClipboard(text, `تم نسخ ${filteredLogs.value.length} سجل إلى الحافظة`)
}

function exportLogsJson() {
  if (!filteredLogs.value.length) {
    return notify('تنبيه', 'لا توجد سجلات لتصديرها', 'warn')
  }
  const dataStr = JSON.stringify(
    {
      exportedAt: new Date().toISOString(),
      socketStatus: status.value,
      filter: activeFilter.value,
      count: filteredLogs.value.length,
      logs: filteredLogs.value.map(({ searchableText, formattedPayload, ...rest }) => rest),
    },
    null,
    2,
  )
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `so-iam-os-debug-${new Date().toISOString().replace(/[:.]/g, '-')}.json`
  a.click()
  URL.revokeObjectURL(url)
  notify('تصدير JSON', 'تم تحميل ملف السجلات بنجاح', 'success')
}

// --- Computed Filtered Logs & Counters ---
const filteredLogs = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()

  return logs.value.filter((log) => {
    if (q && !log.searchableText.includes(q)) return false

    switch (activeFilter.value) {
      case 'error':
        return log.level === 'error'
      case 'warn':
        return log.level === 'warn' || log.level === 'warning'
      case 'network':
        return log.source === 'API' || log.source === 'WEBSOCKET'
      case 'pinia':
        return log.source.includes('PINIA') || log.searchableText.includes('pinia')
      default:
        return true
    }
  })
})

const clientLogs = computed(() => filteredLogs.value.filter((l) => !l.isBackend))
const backendLogs = computed(() => filteredLogs.value.filter((l) => l.isBackend))

const counts = computed(() => ({
  all: logs.value.length,
  error: logs.value.filter((l) => l.level === 'error').length,
  warn: logs.value.filter((l) => l.level === 'warn' || l.level === 'warning').length,
  network: logs.value.filter((l) => l.source === 'API' || l.source === 'WEBSOCKET').length,
  pinia: logs.value.filter((l) => l.source.includes('PINIA') || l.searchableText.includes('pinia'))
    .length,
}))

const visiblePanels = computed(() => {
  const all = [
    {
      key: 'client',
      title: 'CLIENT RUNTIME (Vue / Pinia / API)',
      icon: 'pi pi-desktop',
      accentClass: 'text-emerald-400',
      items: clientLogs.value,
      emptyText: 'Waiting for frontend client events...',
      setRef: (el) => {
        frontendConsoleEl.value = el
      },
    },
    {
      key: 'backend',
      title: 'BACKEND ENGINE (Django / AI / Celery)',
      icon: 'pi pi-server',
      accentClass: 'text-sky-400',
      items: backendLogs.value,
      emptyText: 'Waiting for Django backend & AI kernel logs...',
      setRef: (el) => {
        backendConsoleEl.value = el
      },
    },
  ]

  if (viewMode.value === 'client') return [all[0]]
  if (viewMode.value === 'backend') return [all[1]]
  return all
})

// --- Lifecycle ---
onMounted(() => {
  if (!enabled) return
  open.value = localStorage.getItem('debug_console_open') === 'true'
  window.addEventListener('so-iam-api-log', onApi)
  window.addEventListener('keydown', onKeydown)
  if (open.value) connect()
})

onBeforeUnmount(() => {
  window.removeEventListener('so-iam-api-log', onApi)
  window.removeEventListener('keydown', onKeydown)
  disconnect()
})
</script>

<template>
  <div v-if="enabled" class="fixed left-4 bottom-4 z-[99999] font-body-md" dir="ltr">
    <!-- Launcher Button (Global PrimeVue Component) -->
    <prime_button
      v-tooltip.top="'Toggle Debug Console (Ctrl+Shift+D)'"
      severity="secondary"
      raised
      size="small"
      class="!rounded-2xl !border !border-outline-variant !bg-surface-container-lowest !px-4 !py-2.5 !text-on-surface shadow-2xl transition-all hover:-translate-y-0.5"
      @click="toggle"
    >
      <div class="flex items-center gap-2.5">
        <i class="pi pi-terminal text-primary text-sm" />
        <span class="font-semibold text-xs tracking-wide">Debug Console</span>

        <prime_badge v-if="counts.error > 0" :value="counts.error" severity="danger" size="small" />

        <span
          class="h-2.5 w-2.5 rounded-full transition-all"
          :class="{
            'bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.9)] animate-pulse':
              status === 'connected',
            'bg-amber-400 animate-bounce': status === 'connecting',
            'bg-red-500': status === 'closed' || status === 'error',
          }"
        />
      </div>
    </prime_button>

    <!-- Main Console Window -->
    <div
      v-if="open"
      class="fixed inset-x-3 bottom-16 mx-auto flex max-h-[84vh] w-[min(96vw,1600px)] flex-col overflow-hidden rounded-3xl border border-outline-variant bg-surface-container-lowest shadow-[0_30px_80px_rgba(0,0,0,0.75)] backdrop-blur-2xl transition-all duration-200 md:inset-x-6 md:bottom-20"
      :class="minimized ? 'h-16' : 'h-[84vh]'"
    >
      <!-- Top Command Header -->
      <div
        class="flex flex-col gap-3 border-b border-outline-variant bg-surface-container-low px-4 py-3 md:flex-row md:items-center md:justify-between"
      >
        <!-- Brand & Connection Info -->
        <div class="flex items-center gap-3 min-w-0">
          <div
            class="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-primary/30 bg-primary/10 text-primary shadow-sm"
          >
            <i class="pi pi-code text-lg" />
          </div>

          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-2">
              <span class="truncate font-bold text-sm text-on-surface"> Live Debug Console </span>

              <prime_tag
                value="Ctrl+Shift+D"
                icon="pi pi-bolt"
                severity="secondary"
                class="!text-[10px] !py-0.5"
              />

              <prime_tag
                :value="status.toUpperCase()"
                :severity="getStatusSeverity(status)"
                icon="pi pi-wifi"
                class="!text-[10px] !py-0.5"
              />

              <prime_tag
                v-if="paused"
                value="STREAM PAUSED"
                severity="warn"
                icon="pi pi-pause-circle"
                class="!text-[10px] !py-0.5"
              />
            </div>

            <p class="mt-0.5 truncate text-[11px] text-outline">
              So_Iam_OS Real-Time Bidirectional Telemetry &amp; Kernel Inspector
            </p>
          </div>
        </div>

        <!-- Global Toolbar Actions -->
        <div class="flex flex-wrap items-center gap-1.5">
          <prime_button
            v-if="wsEnabled"
            v-tooltip.bottom="'Reconnect WebSocket'"
            icon="pi pi-refresh"
            label="Reconnect"
            text
            size="small"
            severity="info"
            :loading="status === 'connecting'"
            @click="reconnectNow"
          />

          <prime_button
            v-tooltip.bottom="autoScroll ? 'Disable Auto-Scroll' : 'Enable Auto-Scroll'"
            :icon="autoScroll ? 'pi pi-arrow-circle-down' : 'pi pi-lock'"
            label="Auto-Scroll"
            :text="!autoScroll"
            :outlined="autoScroll"
            size="small"
            :severity="autoScroll ? 'success' : 'secondary'"
            @click="autoScroll = !autoScroll"
          />

          <prime_button
            v-tooltip.bottom="paused ? 'Resume Stream' : 'Pause Stream'"
            :icon="paused ? 'pi pi-play' : 'pi pi-pause'"
            :label="paused ? 'Resume' : 'Pause'"
            :text="!paused"
            size="small"
            :severity="paused ? 'warn' : 'secondary'"
            @click="paused = !paused"
          />

          <prime_button
            v-tooltip.bottom="'Clear All Logs'"
            icon="pi pi-trash"
            label="Clear"
            text
            size="small"
            severity="danger"
            @click="clearLogs"
          />

          <prime_button
            v-tooltip.bottom="'Export Filtered Logs as JSON'"
            icon="pi pi-download"
            label="Export"
            text
            size="small"
            severity="secondary"
            @click="exportLogsJson"
          />

          <prime_button
            v-tooltip.bottom="'Copy All Filtered Logs'"
            icon="pi pi-copy"
            label="Copy All"
            size="small"
            severity="primary"
            @click="copyAllConsole"
          />

          <prime_divider layout="vertical" class="!mx-1 !h-6" />

          <prime_button
            v-tooltip.bottom="minimized ? 'Expand Console' : 'Minimize Console'"
            :icon="minimized ? 'pi pi-window-maximize' : 'pi pi-window-minimize'"
            text
            rounded
            size="small"
            severity="secondary"
            @click="minimized = !minimized"
          />

          <prime_button
            v-tooltip.bottom="'Close Console'"
            icon="pi pi-times"
            text
            rounded
            size="small"
            severity="danger"
            @click="toggle"
          />
        </div>
      </div>

      <!-- Filter, View Switcher & Search Bar -->
      <div
        v-if="!minimized"
        class="flex flex-col gap-3 border-b border-outline-variant/60 bg-surface-container px-4 py-2.5 xl:flex-row xl:items-center xl:justify-between"
      >
        <!-- Category Filters -->
        <div class="flex items-center gap-1.5 overflow-x-auto pb-1 xl:pb-0">
          <prime_button
            v-for="tab in filterTabs"
            :key="tab.id"
            size="small"
            :outlined="activeFilter !== tab.id"
            :severity="activeFilter === tab.id ? tab.severity : 'secondary'"
            class="!rounded-full !px-3 !py-1.5 whitespace-nowrap"
            @click="activeFilter = tab.id"
          >
            <div class="flex items-center gap-1.5">
              <i :class="tab.icon" class="text-xs" />
              <span class="text-xs font-medium">{{ tab.label }}</span>
              <prime_badge
                :value="counts[tab.id] ?? 0"
                :severity="activeFilter === tab.id ? 'contrast' : 'secondary'"
                size="small"
              />
            </div>
          </prime_button>
        </div>

        <!-- Right Controls: View Switcher + Payload Controls + Search -->
        <div class="flex flex-wrap items-center gap-2">
          <!-- Panel Layout Switcher -->
          <prime_select_button
            v-model="viewMode"
            :options="viewModeOptions"
            optionLabel="label"
            optionValue="value"
            size="small"
            aria-label="Panel View Mode"
          >
            <template #option="slotProps">
              <div class="flex items-center gap-1.5 text-xs">
                <i :class="slotProps.option.icon" />
                <span>{{ slotProps.option.label }}</span>
              </div>
            </template>
          </prime_select_button>

          <!-- Expand / Collapse All JSON -->
          <div class="flex items-center gap-1 border-x border-outline-variant/40 px-2">
            <prime_button
              v-tooltip.top="'Expand All JSON Payloads'"
              icon="pi pi-angle-double-down"
              text
              rounded
              size="small"
              severity="secondary"
              @click="expandAllPayloads"
            />
            <prime_button
              v-tooltip.top="'Collapse All JSON Payloads'"
              icon="pi pi-angle-double-up"
              text
              rounded
              size="small"
              severity="secondary"
              @click="collapseAllPayloads"
            />
          </div>

          <!-- Search Input -->
          <prime_icon_field class="w-full sm:w-64">
            <prime_input_icon class="pi pi-search" />
            <prime_input_text
              v-model="searchQuery"
              size="small"
              class="w-full !rounded-xl !text-xs"
              placeholder="Search logs, URLs, JSON..."
            />
            <prime_input_icon
              v-if="searchQuery"
              class="pi pi-times cursor-pointer hover:text-red-400"
              @click="searchQuery = ''"
            />
          </prime_icon_field>
        </div>
      </div>

      <!-- Dual / Single Console Body -->
      <div
        v-if="!minimized"
        class="grid flex-1 divide-y divide-outline-variant/50 overflow-hidden bg-surface lg:divide-x lg:divide-y-0"
        :class="visiblePanels.length === 2 ? 'grid-cols-1 lg:grid-cols-2' : 'grid-cols-1'"
      >
        <section
          v-for="panel in visiblePanels"
          :key="panel.key"
          class="flex h-full flex-col overflow-hidden bg-surface-container-lowest/50"
        >
          <!-- Panel Header -->
          <div
            class="flex items-center justify-between border-b border-outline-variant/40 bg-surface-container-low/90 px-4 py-2"
          >
            <div class="flex items-center gap-2">
              <i :class="[panel.icon, panel.accentClass]" class="text-sm" />
              <span class="font-bold text-xs tracking-wider text-on-surface">
                {{ panel.title }}
              </span>
            </div>

            <div class="flex items-center gap-2">
              <prime_tag
                :value="`${panel.items.length} events`"
                severity="secondary"
                class="!text-[10px] !py-0.5"
              />

              <prime_button
                v-if="panel.items.length"
                v-tooltip.left="'Scroll to Latest'"
                icon="pi pi-arrow-down"
                text
                rounded
                size="small"
                severity="secondary"
                class="!w-6 !h-6"
                @click="scrollPanelToBottom(panel.key)"
              />
            </div>
          </div>

          <!-- Logs Stream Area -->
          <div
            :ref="panel.setRef"
            class="flex-1 space-y-2 overflow-y-auto p-3 font-code-sm text-xs select-text"
          >
            <!-- Empty State -->
            <div
              v-if="!panel.items.length"
              class="flex h-full flex-col items-center justify-center gap-2 py-10 text-center text-outline"
            >
              <i class="pi pi-inbox text-3xl opacity-40" />
              <span class="text-xs italic">{{ panel.emptyText }}</span>
            </div>

            <!-- Log Card -->
            <div
              v-for="log in panel.items"
              :key="log.id"
              class="group flex flex-col gap-2 rounded-xl border bg-surface-container-low/75 p-3 transition-all hover:bg-surface-container"
              :class="getLevelMeta(log.level).borderClass"
            >
              <div class="flex items-start justify-between gap-2">
                <div class="min-w-0 flex-1">
                  <!-- Badges Row -->
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="flex items-center gap-1 text-[10px] text-outline font-mono">
                      <i class="pi pi-clock text-[10px]" />
                      {{ log.time }}
                    </span>

                    <prime_tag
                      :value="panel.key === 'backend' ? log.source : log.level.toUpperCase()"
                      :severity="getLevelMeta(log.level).severity"
                      :icon="getLevelMeta(log.level).icon"
                      class="!text-[10px] !py-0 !px-1.5"
                    />

                    <prime_tag
                      v-if="panel.key === 'backend' && log.level !== 'info'"
                      :value="log.level.toUpperCase()"
                      severity="secondary"
                      class="!text-[10px] !py-0 !px-1.5"
                    />

                    <prime_tag
                      v-if="log.metaBadge"
                      :value="log.metaBadge"
                      severity="contrast"
                      class="!text-[10px] !py-0 !px-1.5"
                    />
                  </div>

                  <!-- Log Message -->
                  <p class="mt-1.5 break-words leading-relaxed text-on-surface">
                    {{ log.message }}
                  </p>
                </div>

                <!-- Item Quick Actions -->
                <div class="flex shrink-0 items-center gap-1">
                  <prime_button
                    v-if="log.formattedPayload"
                    v-tooltip.top="isExpanded(log.id) ? 'إخفاء البيانات' : 'عرض JSON'"
                    :icon="isExpanded(log.id) ? 'pi pi-chevron-up' : 'pi pi-code'"
                    text
                    rounded
                    size="small"
                    severity="info"
                    class="!w-7 !h-7"
                    @click="togglePayload(log.id)"
                  />

                  <prime_button
                    v-tooltip.top="'نسخ السجل'"
                    icon="pi pi-copy"
                    text
                    rounded
                    size="small"
                    severity="secondary"
                    class="!w-7 !h-7 opacity-75 group-hover:opacity-100"
                    @click="copyToClipboard(log.formattedPayload || log.message)"
                  />
                </div>
              </div>

              <!-- Collapsible JSON Payload -->
              <div
                v-if="log.formattedPayload && isExpanded(log.id)"
                class="overflow-x-auto rounded-lg border border-outline-variant/30 bg-surface-container-lowest p-2.5"
              >
                <pre
                  class="whitespace-pre-wrap text-[11px] leading-relaxed text-on-surface-variant font-mono"
                  >{{ log.formattedPayload }}</pre>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- Status Footer -->
      <div
        v-if="!minimized"
        class="flex flex-wrap items-center justify-between gap-3 border-t border-outline-variant/60 bg-surface-container-low px-4 py-2 text-[11px] text-outline"
      >
        <div class="flex flex-wrap items-center gap-3">
          <div class="flex items-center gap-1.5">
            <span
              class="h-2 w-2 rounded-full"
              :class="status === 'connected' ? 'bg-emerald-400' : 'bg-red-500'"
            />
            <span>
              SOCKET: <strong class="text-on-surface uppercase">{{ status }}</strong>
            </span>
          </div>

          <prime_divider layout="vertical" class="!mx-0 !h-3" />

          <div class="flex items-center gap-1.5">
            <i class="pi pi-database text-primary text-xs" />
            <span
              >TOTAL: <strong class="text-primary">{{ logs.length }}</strong></span
            >
          </div>

          <div class="flex items-center gap-1.5">
            <i class="pi pi-times-circle text-red-400 text-xs" />
            <span
              >ERRORS: <strong class="text-red-400">{{ counts.error }}</strong></span
            >
          </div>

          <div class="flex items-center gap-1.5">
            <i class="pi pi-exclamation-triangle text-amber-400 text-xs" />
            <span
              >WARNINGS: <strong class="text-amber-400">{{ counts.warn }}</strong></span
            >
          </div>
        </div>

        <div class="flex items-center gap-1.5 text-[11px]">
          <i class="pi pi-shield text-emerald-400 text-xs" />
          <span>So_Iam_OS Observability Kernel • Max Buffer: {{ MAX_LOGS }}</span>
        </div>
      </div>
    </div>
  </div>
</template>
