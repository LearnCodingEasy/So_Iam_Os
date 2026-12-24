<template>
  <main class="goals-page" dir="auto">
    <PageHeader
      eyebrow="SO_IAM_OS · PLANNING"
      title="الأهداف والإنجازات"
      description="حوّل أهدافك إلى مراحل ومهام قابلة للتنفيذ، وتابع التقدم الفعلي من بيانات النظام."
      illustration="goals"
    >
      <template #actions>
        <HelpPopover
          title="إدارة الأهداف"
          description="أنشئ أهدافاً جديدة، حدّث نسب الإنجاز، وتابع المراحل والمهام المرتبطة من مكان واحد."
        />
        <prime_button
          icon="pi pi-refresh"
          severity="secondary"
          outlined
          :loading="store.loading"
          aria-label="تحديث"
          @click="refresh"
        />
        <prime_button icon="pi pi-plus" label="هدف جديد" @click="openCreate" />
      </template>
    </PageHeader>

    <GoalStats :analytics="analytics" />

    <GoalsToolbar
      v-model:search="search"
      v-model:statusFilter="statusFilter"
      v-model:categoryFilter="categoryFilter"
      v-model:sortBy="sortBy"
      :statusOptions="statusOptions"
      :categoryOptions="categoryOptions"
      :sortOptions="sortOptions"
      @reset="resetFilters"
    />

    <GoalsSliderControl v-model="pageSize" @change="onPageSizeChange" />

    <section v-if="store.loading" class="goals-grid">
      <prime_card v-for="n in 3" :key="n" class="goal-card">
        <template #content>
          <prime_skeleton height="1.2rem" />
          <prime_skeleton height="5rem" class="mt-3" />
          <prime_skeleton height="0.7rem" class="mt-3" />
        </template>
      </prime_card>
    </section>

    <section v-else-if="visibleGoals.length" ref="gridEl" class="goals-grid">
      <GoalCard
        v-for="goal in visibleGoals"
        :key="goal.id"
        :goal="goal"
        :statusLabel="statusLabel"
        :categoryLabel="categoryLabel"
        :priorityLabel="priorityLabel"
        :statusSeverity="statusSeverity"
        @details="openDetails"
        @edit="openEdit"
        @action="runAction"
        @duplicate="duplicate"
        @remove="requestRemoveGoal"
      />
    </section>

    <prime_paginator
      v-if="!store.loading && store.count > pageSize"
      :first="(page - 1) * pageSize"
      :rows="pageSize"
      :total-records="store.count"
      @page="onPage"
    />

    <StateBlock
      v-if="!store.loading && visibleGoals.length === 0"
      state="empty"
      illustration="goals"
      title="لا توجد أهداف مطابقة"
      message="أنشئ هدفًا جديدًا أو غيّر عوامل البحث والتصفية."
      action-label="إنشاء هدف"
      action-icon="pi pi-plus"
      @action="openCreate"
    />

    <!-- حوار إنشاء/تعديل الهدف -->
    <prime_dialog
      v-model:visible="editorVisible"
      modal
      :header="editingId ? 'تعديل الهدف' : 'إنشاء هدف جديد'"
      :style="{ width: 'min(680px, 94vw)' }"
      :draggable="false"
    >
      <form class="goal-form" @submit.prevent="saveGoal">
        <label class="field full">
          <span
            >عنوان الهدف
            <HelpPopover
              title="عنوان الهدف"
              description="اسم مختصر وواضح يعبر عن النتيجة المطلوبة."
          /></span>
          <prime_input_text v-model.trim="form.title" required maxlength="255" />
        </label>
        <label class="field full">
          <span>الوصف</span>
          <prime_textarea v-model="form.description" rows="3" auto-resize />
        </label>
        <div class="form-columns">
          <label class="field">
            <span>التصنيف</span>
            <prime_select
              v-model="form.category"
              :options="categoryOptions"
              option-label="label"
              option-value="value"
            />
          </label>
          <label class="field">
            <span>الأولوية</span>
            <prime_select
              v-model="form.priority"
              :options="priorityOptions"
              option-label="label"
              option-value="value"
            />
          </label>
          <label class="field">
            <span>الحالة</span>
            <prime_select
              v-model="form.status"
              :options="editableStatusOptions"
              option-label="label"
              option-value="value"
            />
          </label>
          <label class="field">
            <span>تاريخ البداية</span>
            <input v-model="form.start_date" type="date" />
          </label>
          <label class="field">
            <span>الموعد المستهدف</span>
            <input v-model="form.target_date" type="date" />
          </label>
          <label class="field">
            <span>المدة التقديرية بالدقائق</span>
            <prime_input_number v-model="form.estimated_minutes" :min="0" :max="1000000" />
          </label>
          <label class="field">
            <span>وحدة القياس</span>
            <prime_input_text
              v-model="form.measurement_unit"
              placeholder="مثال: ساعة، كتاب، جنيه"
            />
          </label>
          <label class="field">
            <span>القيمة الابتدائية</span>
            <prime_input_number
              v-model="form.initial_value"
              :min-fraction-digits="0"
              :max-fraction-digits="2"
            />
          </label>
          <label class="field">
            <span>القيمة الحالية</span>
            <prime_input_number
              v-model="form.current_value"
              :min-fraction-digits="0"
              :max-fraction-digits="2"
            />
          </label>
          <label class="field">
            <span>القيمة المستهدفة</span>
            <prime_input_number
              v-model="form.target_value"
              :min-fraction-digits="0"
              :max-fraction-digits="2"
            />
          </label>
          <label class="field full">
            <span>التقدم المبلغ عنه (%)</span>
            <prime_input_number v-model="form.progress_percent" :min="0" :max="100" suffix="%" />
          </label>
          <label class="field full">
            <span>أهداف التعلم المرتبطة</span>
            <prime_list_box
              v-model="form.learning_goals"
              :options="learningGoalOptions"
              option-label="title"
              option-value="id"
              multiple
              list-style="max-height: 9rem"
            />
          </label>
        </div>
        <div class="dialog-actions">
          <prime_button
            label="إلغاء"
            severity="secondary"
            text
            type="button"
            @click="editorVisible = false"
          />
          <prime_button label="حفظ الهدف" icon="pi pi-check" type="submit" :loading="saving" />
        </div>
      </form>
    </prime_dialog>

    <!-- حوار تفاصيل الهدف (كما هو مع إبقاء الربط) -->
    <prime_dialog
      v-model:visible="detailsVisible"
      modal
      :header="selectedGoal?.title || 'تفاصيل الهدف'"
      :style="{ width: 'min(980px, 96vw)' }"
      :draggable="false"
      maximizable
    >
      <div v-if="selectedGoal" class="goal-details">
        <div class="detail-summary">
          <div>
            <span class="eyebrow">التقدم الحالي</span>
            <strong>{{ selectedGoal.progress_percent }}%</strong>
            <prime_progress_bar :value="selectedGoal.progress_percent" />
          </div>
          <div class="detail-summary-meta">
            <prime_tag
              :value="statusLabel(selectedGoal.status)"
              :severity="statusSeverity(selectedGoal.status)"
            />
            <span>الموعد: {{ selectedGoal.target_date || 'غير محدد' }}</span>
            <span
              >المهام: {{ linkedTasks.filter((t) => t.status === 'completed').length }}/{{
                linkedTasks.length
              }}</span
            >
          </div>
        </div>
      </div>
    </prime_dialog>

    <GoalProposalDialog
      v-model:visible="proposalVisible"
      :proposal="proposal"
      :approving="approving"
      @approve="approvePlan"
      @reject="rejectPlan"
    />

    <ConfirmDeleteDialog
      v-model:visible="deleteDialogVisible"
      :goal-title="goalPendingDelete?.title || ''"
      :loading="deleting"
      @confirm="confirmRemoveGoal"
    />
  </main>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useGoalsStore } from '@/stores/goals/goalsStore'
import { toastNotify } from '@/services/Shared/toastService'
import * as goalApi from '@/services/Goals/goals'
import { listTasks } from '@/services/Tasks/tasks'
import { getLearningGoals } from '@/services/Learning/learning'

import GoalStats from '@/components/goals/widgets/GoalStats.vue'
import GoalsToolbar from '@/components/goals/components/GoalsToolbar.vue'
import GoalsSliderControl from '@/components/goals/components/GoalsSliderControl.vue'
import GoalCard from '@/components/goals/cards/GoalCard.vue'
import GoalProposalDialog from '@/components/goals/dialogs/GoalProposalDialog.vue'
import ConfirmDeleteDialog from '@/components/goals/dialogs/ConfirmDeleteDialog.vue'
import HelpPopover from '@/components/Shared/HelpPopover.vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import { revealChildren } from '@/composables/useMotion'

const SLIDER_STORAGE_KEY = 'goals_page_size_v1'

const store = useGoalsStore()
const gridEl = ref(null)
let gridCtx = null

watch(
  () => store.loading,
  async (isLoading, wasLoading) => {
    if (isLoading || !wasLoading) return
    gridCtx?.revert()
    await nextTick()
    if (gridEl.value) {
      gridCtx = revealChildren(gridEl.value, { selector: ':scope > *', y: 16, stagger: 0.05 })
    }
  },
)
onBeforeUnmount(() => gridCtx?.revert())

const search = ref('')
const statusFilter = ref(null)
const categoryFilter = ref(null)
const sortBy = ref('-created_at')
const page = ref(1)
const pageSize = ref(Number(localStorage.getItem(SLIDER_STORAGE_KEY)) || 20)

const editorVisible = ref(false)
const detailsVisible = ref(false)
const proposalVisible = ref(false)
const deleteDialogVisible = ref(false)
const goalPendingDelete = ref(null)
const deleting = ref(false)

const saving = ref(false)
const approving = ref(false)
const editingId = ref(null)
const selectedGoal = ref(null)
const milestones = ref([])
const linkedTasks = ref([])
const history = ref([])
const linkedProjects = ref([])
const learningGoalOptions = ref([])
const proposal = ref(null)

const form = reactive({
  title: '',
  description: '',
  category: 'personal',
  priority: 'medium',
  status: 'active',
  start_date: new Date().toISOString().slice(0, 10),
  target_date: '',
  estimated_minutes: 0,
  measurement_unit: '',
  initial_value: null,
  current_value: null,
  target_value: null,
  progress_percent: 0,
  learning_goals: [],
})

const analytics = computed(() => store.analytics)
const statusOptions = [
  { label: 'مسودة', value: 'draft' },
  { label: 'مخطط', value: 'planned' },
  { label: 'نشط', value: 'active' },
  { label: 'متوقف مؤقتًا', value: 'paused' },
  { label: 'معرض للخطر', value: 'at_risk' },
  { label: 'مكتمل', value: 'completed' },
  { label: 'ملغي', value: 'cancelled' },
  { label: 'مؤرشف', value: 'archived' },
]
const statusTransitions = {
  draft: ['planned', 'active', 'cancelled', 'archived'],
  planned: ['active', 'paused', 'cancelled', 'archived'],
  active: ['paused', 'at_risk', 'completed', 'cancelled', 'archived'],
  paused: ['active', 'at_risk', 'cancelled', 'archived'],
  at_risk: ['active', 'paused', 'completed', 'cancelled', 'archived'],
  completed: ['active', 'archived'],
  cancelled: ['archived'],
  archived: [],
}
const editableStatusOptions = computed(() => {
  const current = editingId.value
    ? store.items.find((item) => item.id === editingId.value)?.status
    : null
  if (!current)
    return statusOptions.filter((item) => !['completed', 'archived'].includes(item.value))
  const allowed = new Set([current, ...(statusTransitions[current] || [])])
  return statusOptions.filter((item) => allowed.has(item.value))
})
const categoryOptions = [
  { label: 'شخصي', value: 'personal' },
  { label: 'مهني', value: 'professional' },
  { label: 'تعليمي', value: 'educational' },
  { label: 'مالي', value: 'financial' },
  { label: 'صحة ولياقة', value: 'health' },
  { label: 'أعمال', value: 'business' },
  { label: 'مشروع', value: 'project' },
  { label: 'أخرى', value: 'other' },
]
const priorityOptions = [
  { label: 'منخفضة', value: 'low' },
  { label: 'متوسطة', value: 'medium' },
  { label: 'عالية', value: 'high' },
  { label: 'حرجة', value: 'critical' },
]
const sortOptions = [
  { label: 'الأحدث أولًا', value: '-created_at' },
  { label: 'الأقدم أولًا', value: 'created_at' },
  { label: 'أقرب موعد', value: 'target_date' },
  { label: 'أبعد موعد', value: '-target_date' },
  { label: 'الأعلى تقدمًا', value: '-progress_percent' },
]

const visibleGoals = computed(() =>
  store.items
    .filter(
      (goal) =>
        (!statusFilter.value || goal.status === statusFilter.value) &&
        (!categoryFilter.value || goal.category === categoryFilter.value) &&
        `${goal.title} ${goal.description || ''}`
          .toLowerCase()
          .includes(search.value.toLowerCase()),
    )
    .sort((a, b) => {
      const key = sortBy.value.replace('-', '')
      const factor = sortBy.value.startsWith('-') ? -1 : 1
      const av = a[key] ?? ''
      const bv = b[key] ?? ''
      return av > bv ? factor : av < bv ? -factor : 0
    }),
)

function statusLabel(value) {
  return statusOptions.find((item) => item.value === value)?.label || value
}
function categoryLabel(value) {
  return categoryOptions.find((item) => item.value === value)?.label || value
}
function priorityLabel(value) {
  return priorityOptions.find((item) => item.value === value)?.label || value
}
function statusSeverity(value) {
  return value === 'completed'
    ? 'success'
    : value === 'at_risk' || value === 'cancelled'
      ? 'danger'
      : value === 'paused'
        ? 'warn'
        : 'info'
}

function queryParams() {
  return {
    page: page.value,
    page_size: pageSize.value,
    ...(search.value.trim() ? { search: search.value.trim() } : {}),
    ...(statusFilter.value ? { status: statusFilter.value } : {}),
    ...(categoryFilter.value ? { category: categoryFilter.value } : {}),
    ordering: sortBy.value,
  }
}

async function loadGoals() {
  try {
    await store.fetchGoals(queryParams())
  } catch (error) {
    toastNotify.error('تعذر تحميل الأهداف', error?.message || 'حاول مرة أخرى')
  }
}

async function refresh() {
  try {
    await Promise.all([loadGoals(), store.fetchAnalytics()])
    toastNotify.info('تم التحديث', 'تمت مزامنة الأهداف والإحصائيات.', { life: 3000 })
  } catch (error) {
    toastNotify.error('تعذر تحديث الأهداف', error?.message || '')
  }
}

function resetFilters() {
  search.value = ''
  statusFilter.value = null
  categoryFilter.value = null
  sortBy.value = '-created_at'
  page.value = 1
  toastNotify.info('تمت إعادة الضبط', 'تم مسح عوامل التصفية.', { life: 2500 })
}

function onPageSizeChange(value) {
  localStorage.setItem(SLIDER_STORAGE_KEY, String(value))
  page.value = 1
  loadGoals()
}

function onPage(event) {
  page.value = event.page + 1
  loadGoals()
}

function resetForm() {
  Object.assign(form, {
    title: '',
    description: '',
    category: 'personal',
    priority: 'medium',
    status: 'active',
    start_date: new Date().toISOString().slice(0, 10),
    target_date: '',
    estimated_minutes: 0,
    measurement_unit: '',
    initial_value: null,
    current_value: null,
    target_value: null,
    progress_percent: 0,
    learning_goals: [],
  })
}

function openCreate() {
  editingId.value = null
  resetForm()
  editorVisible.value = true
}

function openEdit(goal) {
  editingId.value = goal.id
  Object.assign(form, {
    title: goal.title,
    description: goal.description || '',
    category: goal.category || 'personal',
    priority: goal.priority,
    status: goal.status,
    start_date: goal.start_date,
    target_date: goal.target_date || '',
    estimated_minutes: goal.estimated_minutes || 0,
    measurement_unit: goal.measurement_unit || '',
    initial_value: goal.initial_value === null ? null : Number(goal.initial_value),
    current_value: goal.current_value === null ? null : Number(goal.current_value),
    target_value: goal.target_value === null ? null : Number(goal.target_value),
    progress_percent: goal.progress_percent || 0,
    learning_goals: goal.learning_goals || [],
  })
  editorVisible.value = true
}

async function saveGoal() {
  saving.value = true
  try {
    const payload = {
      ...form,
      target_date: form.target_date || null,
      initial_value: form.initial_value ?? null,
      current_value: form.current_value ?? null,
      target_value: form.target_value ?? null,
    }
    if (editingId.value) {
      const previous = store.items.find((item) => item.id === editingId.value)
      delete payload.progress_percent
      await goalApi.updateGoal(editingId.value, payload)
      if (previous && Number(previous.progress_percent) !== Number(form.progress_percent)) {
        await goalApi.updateGoalProgress(editingId.value, form.progress_percent)
      }
      toastNotify.success('تم التحديث', 'تم حفظ تعديلات الهدف.')
    } else {
      await goalApi.createGoal(payload)
      toastNotify.success('تم الإنشاء', 'تمت إضافة الهدف الجديد.')
    }
    editorVisible.value = false
    await refresh()
  } catch (error) {
    toastNotify.error('تعذر حفظ الهدف', error?.message || '')
  } finally {
    saving.value = false
  }
}

async function runAction(goal, action) {
  try {
    if (action === 'pause') await goalApi.pauseGoal(goal.id)
    else if (action === 'complete') await goalApi.completeGoal(goal.id)
    else if (action === 'archive') await goalApi.archiveGoal(goal.id)
    else await goalApi.resumeGoal(goal.id)
    toastNotify.success('تم التحديث', 'تم تغيير حالة الهدف.')
    await refresh()
  } catch (error) {
    toastNotify.error('تعذر تنفيذ الإجراء', error?.message || '')
  }
}

async function duplicate(goal) {
  try {
    await goalApi.duplicateGoal(goal.id)
    toastNotify.success('تم النسخ', 'تم إنشاء نسخة مسودة من الهدف.')
    await refresh()
  } catch (error) {
    toastNotify.error('تعذر نسخ الهدف', error?.message || '')
  }
}

function requestRemoveGoal(goal) {
  goalPendingDelete.value = goal
  deleteDialogVisible.value = true
}

async function confirmRemoveGoal() {
  if (!goalPendingDelete.value) return
  deleting.value = true
  try {
    await goalApi.deleteGoal(goalPendingDelete.value.id)
    toastNotify.success('تم الحذف', `تم حذف الهدف «${goalPendingDelete.value.title}».`)
    deleteDialogVisible.value = false
    goalPendingDelete.value = null
    await refresh()
  } catch (error) {
    toastNotify.error('تعذر حذف الهدف', error?.message || '')
  } finally {
    deleting.value = false
  }
}

async function openDetails(goal) {
  selectedGoal.value = goal
  detailsVisible.value = true
  await loadDetails()
}

async function loadDetails() {
  if (!selectedGoal.value) return
  try {
    const [detail, stageData, taskData, historyData, projectsData] = await Promise.all([
      goalApi.getGoal(selectedGoal.value.id),
      goalApi.listGoalMilestones(selectedGoal.value.id),
      listTasks({ goal_id: selectedGoal.value.id }),
      goalApi.getGoalHistory(selectedGoal.value.id),
      goalApi.listGoalProjects(selectedGoal.value.id),
    ])
    selectedGoal.value = detail
    milestones.value = stageData
    linkedTasks.value = taskData
    history.value = historyData
    linkedProjects.value = projectsData
  } catch (error) {
    toastNotify.error('تعذر تحميل التفاصيل', error?.message || '')
  }
}

async function approvePlan() {
  if (!proposal.value?.id) return
  approving.value = true
  try {
    await goalApi.approveGoalPlan(proposal.value.id)
    toastNotify.success('تم الاعتماد', 'تم إنشاء المراحل والمهام المقترحة.')
    proposalVisible.value = false
    await loadDetails()
  } catch (error) {
    toastNotify.error('تعذر اعتماد الخطة', error?.message || '')
  } finally {
    approving.value = false
  }
}

async function rejectPlan() {
  if (!proposal.value?.id) return
  approving.value = true
  try {
    await goalApi.rejectGoalPlan(proposal.value.id)
    toastNotify.info('تم الرفض', 'تم رفض المقترح دون إنشاء عناصر.')
    proposalVisible.value = false
  } catch (error) {
    toastNotify.error('تعذر رفض المقترح', error?.message || '')
  } finally {
    approving.value = false
  }
}

watch([search, statusFilter, categoryFilter, sortBy], () => {
  page.value = 1
  loadGoals()
})

onMounted(async () => {
  await Promise.all([loadGoals(), store.fetchAnalytics()])
  try {
    learningGoalOptions.value = await getLearningGoals()
  } catch (error) {
    toastNotify.error('تعذر تحميل أهداف التعلم', error?.message || '')
  }
})
</script>

