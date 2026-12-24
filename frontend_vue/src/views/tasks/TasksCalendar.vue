<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import CalendarHeader from '@/components/tasks/calendar/CalendarHeader.vue'
import CalendarDaysHeader from '@/components/tasks/calendar/CalendarDaysHeader.vue'
import CalendarGrid from '@/components/tasks/calendar/CalendarGrid.vue'
import CalendarFooter from '@/components/tasks/calendar/CalendarFooter.vue'
import { toastNotify } from '@/services/Shared/toastService'
import {
  listTasks,
  createTask,
  completeTask,
  postponeTask,
  generateTodayTasks,
} from '@/services/Tasks/tasks'

const cursor = ref(new Date())
const view = ref('week')

const tasks = ref([])
const loading = ref(false)
const generating = ref(false)
const busyTaskIds = ref(new Set())
const requestId = ref(0)

const pad = (value) => String(value).padStart(2, '0')

const formatDateKey = (date) => {
  const d = new Date(date)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

const parseDateKey = (value) => {
  if (!value) return null
  const match = String(value).match(/^(\d{4})-(\d{2})-(\d{2})$/)
  if (!match) return null
  const date = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]))
  return formatDateKey(date) === value ? date : null
}

const startOfWeek = (date) => {
  const d = new Date(date)
  d.setHours(0, 0, 0, 0)
  d.setDate(d.getDate() - d.getDay())
  return d
}

const monthNames = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
]

const currentMonthYear = computed(
  () => `${monthNames[cursor.value.getMonth()]} ${cursor.value.getFullYear()}`,
)

const rangeStart = computed(() => {
  if (view.value === 'month') {
    return new Date(cursor.value.getFullYear(), cursor.value.getMonth(), 1)
  }
  return startOfWeek(cursor.value)
})

const rangeEnd = computed(() => {
  if (view.value === 'month') {
    return new Date(cursor.value.getFullYear(), cursor.value.getMonth() + 1, 0)
  }
  const end = new Date(rangeStart.value)
  end.setDate(end.getDate() + 6)
  return end
})

const days = computed(() => {
  const result = []
  const base = new Date(rangeStart.value)
  const count = view.value === 'month' ? rangeEnd.value.getDate() : 7
  for (let i = 0; i < count; i += 1) {
    const day = new Date(base)
    day.setDate(base.getDate() + i)
    result.push(day)
  }
  return result
})

const todayKey = computed(() => formatDateKey(new Date()))

const normalizeTaskList = (response) => {
  let data = response
  if (data && !Array.isArray(data) && data.data !== undefined) data = data.data
  if (data && !Array.isArray(data) && Array.isArray(data.results)) return data.results
  if (data && !Array.isArray(data) && Array.isArray(data.items)) return data.items
  return Array.isArray(data) ? data : []
}

const getErrorMessage = (error, fallback) => {
  const data = error?.response?.data
  if (typeof data?.detail === 'string') return data.detail
  if (typeof data?.message === 'string') return data.message
  if (data && typeof data === 'object') {
    const firstKey = Object.keys(data)[0]
    const firstValue = firstKey ? data[firstKey] : null
    if (typeof firstValue === 'string') return firstValue
    if (Array.isArray(firstValue) && firstValue.length) return String(firstValue[0])
  }
  return error?.message || fallback
}

const loadTasks = async () => {
  const currentRequest = ++requestId.value
  loading.value = true

  try {
    const response = await listTasks({
      date_from: formatDateKey(rangeStart.value),
      date_to: formatDateKey(rangeEnd.value),
    })
    if (currentRequest !== requestId.value) return
    const result = normalizeTaskList(response)
    tasks.value = result.filter((task) => task && task.id !== undefined && task.id !== null)
  } catch (error) {
    if (currentRequest === requestId.value) {
      toastNotify.error('تعذر التحميل', getErrorMessage(error, 'Unable to load calendar tasks.'))
    }
  } finally {
    if (currentRequest === requestId.value) loading.value = false
  }
}

const prevPeriod = () => {
  const date = new Date(cursor.value)
  if (view.value === 'month') {
    date.setDate(1)
    date.setMonth(date.getMonth() - 1)
  } else {
    date.setDate(date.getDate() - 7)
  }
  cursor.value = date
}

const nextPeriod = () => {
  const date = new Date(cursor.value)
  if (view.value === 'month') {
    date.setDate(1)
    date.setMonth(date.getMonth() + 1)
  } else {
    date.setDate(date.getDate() + 7)
  }
  cursor.value = date
}

const goToToday = () => {
  cursor.value = new Date()
}

watch([rangeStart, rangeEnd, view], () => loadTasks(), { deep: true })

const getTaskDate = (task) => (task?.scheduled_date ? String(task.scheduled_date).slice(0, 10) : '')

const getTasksByDay = (date) => {
  const key = formatDateKey(date)
  return tasks.value
    .filter((task) => getTaskDate(task) === key)
    .sort((a, b) => {
      const orderDiff = Number(a.sort_order ?? 0) - Number(b.sort_order ?? 0)
      if (orderDiff !== 0) return orderDiff
      return String(a.scheduled_start || '').localeCompare(String(b.scheduled_start || ''))
    })
}

const isTaskBusy = (taskId) => busyTaskIds.value.has(taskId)

const setTaskBusy = (taskId, busy) => {
  const next = new Set(busyTaskIds.value)
  if (busy) next.add(taskId)
  else next.delete(taskId)
  busyTaskIds.value = next
}

const updateTaskInList = (updatedTask) => {
  if (!updatedTask || updatedTask.id == null) return
  const index = tasks.value.findIndex((task) => String(task.id) === String(updatedTask.id))
  if (index === -1) tasks.value = [...tasks.value, updatedTask]
  else {
    const next = [...tasks.value]
    next[index] = { ...next[index], ...updatedTask }
    tasks.value = next
  }
}

const handleAddQuickTask = async (date) => {
  const title = window.prompt('Enter task title:')
  if (title === null) return
  const cleanTitle = title.trim()
  if (!cleanTitle) {
    toastNotify.warn('تنبيه', 'Task title is required.')
    return
  }

  try {
    const response = await createTask({
      title: cleanTitle,
      scheduled_date: formatDateKey(date),
      estimated_minutes: 30,
      priority: 'medium',
      description: '',
    })
    const createdTask = response?.data !== undefined ? response.data : response
    if (createdTask?.id != null) updateTaskInList(createdTask)
    else await loadTasks()
    toastNotify.success('تم الإنشاء', 'Task created successfully.')
  } catch (error) {
    toastNotify.error('فشل الإنشاء', getErrorMessage(error, 'Unable to create task.'))
  }
}

const handleGenerateTasks = async () => {
  if (generating.value) return
  generating.value = true
  try {
    const response = await generateTodayTasks({ count: 3, async: false })
    const result = normalizeTaskList(response)
    if (result.length) {
      const merged = new Map(tasks.value.map((task) => [String(task.id), task]))
      result.forEach((task) => {
        if (task?.id != null) merged.set(String(task.id), task)
      })
      tasks.value = [...merged.values()]
    }
    await loadTasks()
    toastNotify.success('تم التوليد', 'Task generation request completed.')
  } catch (error) {
    toastNotify.error('فشل التوليد', getErrorMessage(error, 'Unable to generate tasks.'))
  } finally {
    generating.value = false
  }
}

const handleComplete = async (task) => {
  if (!task?.id || task.status === 'completed' || isTaskBusy(task.id)) return
  setTaskBusy(task.id, true)
  try {
    const actualMinutes =
      Number.isFinite(Number(task.actual_minutes)) && Number(task.actual_minutes) >= 0
        ? Number(task.actual_minutes)
        : Number(task.estimated_minutes) || 30
    const response = await completeTask(task.id, actualMinutes)
    const updatedTask = response?.data !== undefined ? response.data : response
    if (updatedTask && typeof updatedTask === 'object') updateTaskInList(updatedTask)
    else await loadTasks()
    toastNotify.success('تم الإكمال', 'Task completed successfully.')
  } catch (error) {
    toastNotify.error('تعذر الإكمال', getErrorMessage(error, 'Unable to complete task.'))
  } finally {
    setTaskBusy(task.id, false)
  }
}

const handlePostpone = async (task) => {
  if (!task?.id || isTaskBusy(task.id)) return
  const newDate = window.prompt(
    'Postpone until (YYYY-MM-DD):',
    task.scheduled_date || todayKey.value,
  )
  if (newDate === null) return
  const cleanDate = newDate.trim()
  if (!parseDateKey(cleanDate)) {
    toastNotify.warn('تاريخ غير صالح', 'Enter a valid date in YYYY-MM-DD format.')
    return
  }

  setTaskBusy(task.id, true)
  try {
    const response = await postponeTask(task.id, cleanDate)
    const updatedTask = response?.data !== undefined ? response.data : response
    if (updatedTask && typeof updatedTask === 'object') updateTaskInList(updatedTask)
    await loadTasks()
    toastNotify.success('تم التأجيل', 'Task postponed successfully.')
  } catch (error) {
    toastNotify.error('تعذر التأجيل', getErrorMessage(error, 'Unable to postpone task.'))
  } finally {
    setTaskBusy(task.id, false)
  }
}

onMounted(loadTasks)
</script>

<template>
  <div class="h-full flex flex-col overflow-hidden text-sm bg-surface-0 dark:bg-surface-900">
    <CalendarHeader
      :title="currentMonthYear"
      :view="view"
      :loading="loading"
      :generating="generating"
      @today="goToToday"
      @prev="prevPeriod"
      @next="nextPeriod"
      @generate="handleGenerateTasks"
      @update:view="view = $event"
    />

    <main class="flex-1 flex flex-col h-full overflow-hidden relative">
      <CalendarDaysHeader :days="days" :today-key="todayKey" :format-date-key="formatDateKey" />

      <CalendarGrid
        :days="days"
        :loading="loading"
        :format-date-key="formatDateKey"
        :get-tasks-by-day="getTasksByDay"
        :is-task-busy="isTaskBusy"
        @add-task="handleAddQuickTask"
        @complete-task="handleComplete"
        @postpone-task="handlePostpone"
      />

      <div
        v-if="loading"
        class="px-4 py-2 text-center text-xs text-surface-500 flex items-center justify-center gap-2 border-t border-surface-200 dark:border-surface-800 bg-surface-0/90 dark:bg-surface-950/90"
        role="status"
      >
        <prime_progress_spinner style="width: 16px; height: 16px" strokeWidth="4" />
        <span>Loading calendar tasks...</span>
      </div>

      <CalendarFooter />
    </main>
  </div>
</template>
