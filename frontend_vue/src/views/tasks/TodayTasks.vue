<template>
  <div class="workspace-page p-4 md:p-6 space-y-5">
    <TodayHeader
      :generating="generating"
      :loading="loading"
      @generate="generate"
      @create="openCreate"
    />

    <section class="task-layout grid grid-cols-1 xl:grid-cols-12 gap-5">
      <div class="xl:col-span-9">
        <TodayTasksListCard
          v-model:search="search"
          v-model:status-filter="statusFilter"
          v-model:priority-filter="priorityFilter"
          v-model:sort-by="sortBy"
          :tasks="visibleTasks"
          :total-count="tasks.length"
          :loading="loading"
          :busy-task-id="busyTaskId"
          @complete="finish"
          @start="startTask"
          @reopen="reopen"
          @postpone="openPostpone"
          @edit="editTask"
          @delete="removeTask"
        />
      </div>

      <div class="xl:col-span-3">
        <TodaySummaryAside
          :completion="completion"
          :completed="completed"
          :in-progress="inProgressCount"
          :remaining="remainingCount"
          :estimated-minutes="estimated"
        />
      </div>
    </section>

    <TaskFormModal
      v-model:visible="dialog"
      :editing-id="editing"
      :form="form"
      :saving="saving"
      @submit="save"
    />

    <PostponeTaskModal
      v-model:visible="postponeDialog"
      v-model:date="postponeDate"
      :saving="busyTaskId !== null"
      @quick-date="applyQuickPostpone"
      @submit="postpone"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import TodayHeader from '@/components/tasks/today/TodayHeader.vue'
import TodayTasksListCard from '@/components/tasks/today/TodayTasksListCard.vue'
import TodaySummaryAside from '@/components/tasks/today/TodaySummaryAside.vue'
import TaskFormModal from '@/components/tasks/today/TaskFormModal.vue'
import PostponeTaskModal from '@/components/tasks/today/PostponeTaskModal.vue'
import { toastNotify } from '@/services/Shared/toastService'
import {
  completeTask,
  createTask,
  deleteTask,
  listTodayTasks,
  postponeTask,
  updateTask,
  generateTodayTasks,
  reopenTask,
} from '@/services/Tasks/tasks'

const toLocalDateKey = (offsetDays = 0) => {
  const d = new Date()
  d.setDate(d.getDate() + offsetDays)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

const tasks = ref([])
const loading = ref(false)
const saving = ref(false)
const dialog = ref(false)
const postponeDialog = ref(false)
const editing = ref(null)
const postponing = ref(null)
const search = ref('')
const statusFilter = ref('all')
const priorityFilter = ref('all')
const sortBy = ref('time')
const postponeDate = ref('')
const busyTaskId = ref(null)
const generating = ref(false)
let reloadTimer = null

const form = reactive({
  title: '',
  description: '',
  scheduled_date: toLocalDateKey(0),
  scheduled_start: '',
  priority: 'medium',
  status: 'pending',
  estimated_minutes: 0,
})

const priorityRank = { critical: 4, high: 3, medium: 2, low: 1 }

const completed = computed(() => tasks.value.filter((t) => t.status === 'completed').length)
const inProgressCount = computed(() => tasks.value.filter((t) => t.status === 'in_progress').length)
const remainingCount = computed(() => Math.max(tasks.value.length - completed.value, 0))
const completion = computed(() =>
  tasks.value.length ? Math.round((completed.value / tasks.value.length) * 100) : 0,
)
const estimated = computed(() =>
  tasks.value.reduce((acc, t) => acc + Number(t.estimated_minutes || 0), 0),
)

const visibleTasks = computed(() => {
  const q = search.value.trim().toLowerCase()
  const filtered = tasks.value.filter((t) => {
    const matchesStatus = statusFilter.value === 'all' || t.status === statusFilter.value
    const matchesPriority = priorityFilter.value === 'all' || t.priority === priorityFilter.value
    const matchesQuery =
      !q ||
      String(t.title || '')
        .toLowerCase()
        .includes(q) ||
      String(t.description || '')
        .toLowerCase()
        .includes(q)
    return matchesStatus && matchesPriority && matchesQuery
  })

  return [...filtered].sort((a, b) => {
    if (sortBy.value === 'priority') {
      return (priorityRank[b.priority] || 0) - (priorityRank[a.priority] || 0)
    }
    if (sortBy.value === 'duration') {
      return Number(b.estimated_minutes || 0) - Number(a.estimated_minutes || 0)
    }
    return String(a.scheduled_start || '99:99').localeCompare(String(b.scheduled_start || '99:99'))
  })
})

const load = async () => {
  loading.value = true
  try {
    const response = await listTodayTasks()
    tasks.value = Array.isArray(response) ? response : response?.results || response?.data || []
  } catch (e) {
    toastNotify.error('تعذر التحميل', e?.response?.data?.detail || 'تعذر تحميل المهام.')
  } finally {
    loading.value = false
  }
}

const generate = async () => {
  if (generating.value) return
  generating.value = true
  try {
    await generateTodayTasks({ async: true })
    toastNotify.info('قيد التوليد', 'تم إرسال توليد المهام إلى الخلفية.')
    if (reloadTimer) clearTimeout(reloadTimer)
    reloadTimer = setTimeout(load, 1500)
  } catch (e) {
    toastNotify.error('تعذر التوليد', e?.response?.data?.detail || 'تعذر توليد المهام.')
  } finally {
    generating.value = false
  }
}

const reset = () =>
  Object.assign(form, {
    title: '',
    description: '',
    scheduled_date: toLocalDateKey(0),
    scheduled_start: '',
    priority: 'medium',
    status: 'pending',
    estimated_minutes: 0,
  })

const openCreate = () => {
  editing.value = null
  reset()
  dialog.value = true
}

const editTask = (t) => {
  editing.value = t.id
  Object.assign(form, {
    title: t.title,
    description: t.description || '',
    scheduled_date: t.scheduled_date || toLocalDateKey(0),
    scheduled_start: t.scheduled_start || '',
    priority: t.priority || 'medium',
    status: t.status || 'pending',
    estimated_minutes: t.estimated_minutes || 0,
  })
  dialog.value = true
}

const save = async () => {
  saving.value = true
  try {
    const payload = { ...form, scheduled_start: form.scheduled_start || null }
    if (editing.value) await updateTask(editing.value, payload)
    else await createTask(payload)
    dialog.value = false
    toastNotify.success('تم الحفظ', 'تم حفظ المهمة بنجاح.')
    await load()
  } catch (e) {
    toastNotify.error('تعذر الحفظ', e?.response?.data?.detail || 'تعذر حفظ المهمة.')
  } finally {
    saving.value = false
  }
}

const startTask = async (t) => {
  if (busyTaskId.value !== null) return
  busyTaskId.value = t.id
  try {
    await updateTask(t.id, { status: 'in_progress' })
    toastNotify.info('بدأ التنفيذ', `تم بدء المهمة "${t.title}".`)
    await load()
  } catch (e) {
    toastNotify.error('تعذر البدء', e?.response?.data?.detail || 'تعذر تحديث حالة المهمة.')
  } finally {
    busyTaskId.value = null
  }
}

const finish = async (t) => {
  if (busyTaskId.value !== null) return
  busyTaskId.value = t.id
  try {
    await completeTask(t.id, t.actual_minutes || t.estimated_minutes || 0)
    toastNotify.success('تم الإكمال', 'تم إكمال المهمة بنجاح.')
    await load()
  } catch (e) {
    toastNotify.error('تعذر الإكمال', e?.response?.data?.detail || 'تعذر إكمال المهمة.')
  } finally {
    busyTaskId.value = null
  }
}

const reopen = async (task) => {
  if (busyTaskId.value !== null) return
  busyTaskId.value = task.id
  try {
    await reopenTask(task.id)
    toastNotify.success('تمت إعادة الفتح', 'تمت إعادة فتح المهمة.')
    await load()
  } catch (e) {
    toastNotify.error('تعذر إعادة الفتح', e?.response?.data?.detail || 'تعذر إعادة فتح المهمة.')
  } finally {
    busyTaskId.value = null
  }
}

const openPostpone = (t) => {
  postponing.value = t.id
  postponeDate.value = toLocalDateKey(1)
  postponeDialog.value = true
}

const applyQuickPostpone = (days) => {
  postponeDate.value = toLocalDateKey(days)
}

const postpone = async () => {
  if (!postponing.value || !postponeDate.value) return
  const targetId = postponing.value
  busyTaskId.value = targetId
  try {
    await postponeTask(targetId, postponeDate.value)
    postponeDialog.value = false
    toastNotify.success('تم التأجيل', 'تم تأجيل المهمة بنجاح.')
    await load()
  } catch (e) {
    toastNotify.error('تعذر التأجيل', e?.response?.data?.detail || 'تعذر تأجيل المهمة.')
  } finally {
    busyTaskId.value = null
  }
}

const removeTask = async (t) => {
  if (busyTaskId.value !== null) return
  if (!window.confirm(`حذف المهمة "${t.title}"؟`)) return
  busyTaskId.value = t.id
  try {
    await deleteTask(t.id)
    toastNotify.success('تم الحذف', 'تم حذف المهمة.')
    await load()
  } catch (e) {
    toastNotify.error('تعذر الحذف', e?.response?.data?.detail || 'تعذر حذف المهمة.')
  } finally {
    busyTaskId.value = null
  }
}

onMounted(load)
onUnmounted(() => {
  if (reloadTimer) clearTimeout(reloadTimer)
})
</script>
