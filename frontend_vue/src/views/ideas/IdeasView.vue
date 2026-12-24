<template>
  <main class="p-4 md:p-6 space-y-5" dir="rtl">
    <IdeasHeader @create="openCreate" />

    <IdeasToolbar
      v-model:search="search"
      v-model:status-filter="statusFilter"
      v-model:priority-filter="priorityFilter"
      v-model:sort-by="sortBy"
      :status-options="statusOptions"
      :priority-options="priorityOptions"
      :has-active-filters="hasActiveFilters"
      :loading="store.loading"
      @reset-filters="resetFilters"
      @refresh="load"
    />

    <IdeasSummaryCards
      :total="store.count"
      :exploring="exploringCount"
      :converted="convertedCount"
      :conversion-rate="conversionRate"
    />

    <IdeasTableCard
      :ideas="visibleIdeas"
      :loading="store.loading"
      :busy-id="busyId"
      :status-label="statusLabel"
      :status-severity="statusSeverity"
      :priority-label="priorityLabel"
      @edit="openEdit"
      @analyze="analyze"
      @convert-goal="convertToGoal"
      @create-project="createProject"
      @create-content="createContent"
      @restore="restore"
      @archive="archive"
    />

    <IdeaEditorDialog
      v-model:visible="editorVisible"
      v-model:tags-input="tagsInput"
      :editing-id="editingId"
      :form="form"
      :priority-options="priorityOptions"
      :saving="store.saving"
      @submit="saveIdea"
    />

    <IdeaProposalDialog
      v-model:visible="proposalVisible"
      :proposal="activeProposal"
      :approving="approvingProposal"
      @approve="approveProposal"
    />
  </main>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import IdeasHeader from '@/components/ideas/IdeasHeader.vue'
import IdeasToolbar from '@/components/ideas/IdeasToolbar.vue'
import IdeasSummaryCards from '@/components/ideas/IdeasSummaryCards.vue'
import IdeasTableCard from '@/components/ideas/IdeasTableCard.vue'
import IdeaEditorDialog from '@/components/ideas/IdeaEditorDialog.vue'
import IdeaProposalDialog from '@/components/ideas/IdeaProposalDialog.vue'
import { toastNotify } from '@/services/Shared/toastService'
import { useIdeasStore } from '@/stores/ideas/ideasStore'
import * as ideasApi from '@/services/Ideas/ideas'

const store = useIdeasStore()

const search = ref('')
const statusFilter = ref(null)
const priorityFilter = ref(null)
const sortBy = ref('newest')
const editorVisible = ref(false)
const proposalVisible = ref(false)
const editingId = ref(null)
const busyId = ref(null)
const approvingProposal = ref(false)
const activeIdeaId = ref(null)
const activeProposal = ref(null)
const tagsInput = ref('')

const form = reactive({
  title: '',
  description: '',
  category: '',
  priority: 'medium',
  tags: [],
  source: '',
  source_url: '',
  notes: '',
})

const statusOptions = [
  { label: 'مسودة', value: 'draft' },
  { label: 'قيد الاستكشاف', value: 'exploring' },
  { label: 'تم التحقق', value: 'validated' },
  { label: 'تم التحويل', value: 'converted' },
  { label: 'مرفوضة', value: 'rejected' },
  { label: 'مؤرشفة', value: 'archived' },
]

const priorityOptions = [
  { label: 'منخفضة', value: 'low' },
  { label: 'متوسطة', value: 'medium' },
  { label: 'عالية', value: 'high' },
  { label: 'حرجة', value: 'critical' },
]

const priorityRank = { critical: 4, high: 3, medium: 2, low: 1 }

const hasActiveFilters = computed(
  () => Boolean(search.value.trim() || statusFilter.value || priorityFilter.value),
)

const exploringCount = computed(
  () => store.items.filter((x) => x.status === 'exploring').length,
)

const convertedCount = computed(
  () => store.items.filter((x) => Boolean(x.goal)).length,
)

const conversionRate = computed(() =>
  store.count ? Math.round((convertedCount.value / store.count) * 100) : 0,
)

const visibleIdeas = computed(() => {
  const query = search.value.trim().toLowerCase()
  const filtered = store.items.filter((idea) => {
    const matchesStatus = !statusFilter.value || idea.status === statusFilter.value
    const matchesPriority = !priorityFilter.value || idea.priority === priorityFilter.value
    const matchesSearch =
      !query ||
      `${idea.title || ''} ${idea.description || ''} ${(idea.tags || []).join(' ')}`
        .toLowerCase()
        .includes(query)
    return matchesStatus && matchesPriority && matchesSearch
  })

  return [...filtered].sort((a, b) => {
    if (sortBy.value === 'priority') {
      return (priorityRank[b.priority] || 0) - (priorityRank[a.priority] || 0)
    }
    if (sortBy.value === 'title') {
      return String(a.title || '').localeCompare(String(b.title || ''), 'ar')
    }
    return Number(b.id || 0) - Number(a.id || 0)
  })
})

function statusLabel(status) {
  return (
    {
      draft: 'مسودة',
      exploring: 'استكشاف',
      validated: 'تم التحقق',
      converted: 'تم التحويل',
      rejected: 'مرفوضة',
      archived: 'مؤرشفة',
    }[status] || status
  )
}

function statusSeverity(status) {
  return (
    {
      validated: 'success',
      converted: 'success',
      rejected: 'danger',
      exploring: 'info',
      archived: 'secondary',
    }[status] || 'secondary'
  )
}

function priorityLabel(priority) {
  return (
    { low: 'منخفضة', medium: 'متوسطة', high: 'عالية', critical: 'حرجة' }[priority] || priority
  )
}

function resetFilters() {
  search.value = ''
  statusFilter.value = null
  priorityFilter.value = null
  sortBy.value = 'newest'
}

function resetForm() {
  Object.assign(form, {
    title: '',
    description: '',
    category: '',
    priority: 'medium',
    tags: [],
    source: '',
    source_url: '',
    notes: '',
  })
  tagsInput.value = ''
}

function openCreate() {
  editingId.value = null
  resetForm()
  editorVisible.value = true
}

function openEdit(idea) {
  editingId.value = idea.id
  Object.assign(form, {
    title: idea.title || '',
    description: idea.description || '',
    category: idea.category || '',
    priority: idea.priority || 'medium',
    tags: idea.tags || [],
    source: idea.source || '',
    source_url: idea.source_url || '',
    notes: idea.notes || '',
  })
  tagsInput.value = (idea.tags || []).join(', ')
  editorVisible.value = true
}

async function load() {
  try {
    await store.fetchIdeas({ include_archived: statusFilter.value === 'archived' })
  } catch (error) {
    toastNotify.error(
      'تعذر التحميل',
      error?.response?.data?.detail || 'تعذر تحميل الأفكار من الخادم.',
    )
  }
}

async function saveIdea() {
  const payload = {
    ...form,
    tags: tagsInput.value
      .split(',')
      .map((tag) => tag.trim())
      .filter(Boolean),
  }
  try {
    if (editingId.value) await store.updateIdea(editingId.value, payload)
    else await store.createIdea(payload)
    editorVisible.value = false
    toastNotify.success('تم الحفظ', 'تم حفظ الفكرة بنجاح.')
  } catch (error) {
    toastNotify.error(
      'تعذر الحفظ',
      error?.response?.data?.detail || 'راجع البيانات وحاول مرة أخرى.',
    )
  }
}

async function analyze(idea) {
  busyId.value = idea.id
  try {
    const result = await ideasApi.analyzeIdea(idea.id)
    activeIdeaId.value = idea.id
    activeProposal.value = result.proposal
    proposalVisible.value = true
    await load()
  } catch (error) {
    toastNotify.error(
      'تعذر التحليل',
      error?.response?.data?.error || 'تحقق من إعداد مزود الذكاء الاصطناعي.',
    )
  } finally {
    busyId.value = null
  }
}

async function approveProposal() {
  if (!activeIdeaId.value || approvingProposal.value) return
  approvingProposal.value = true
  try {
    await ideasApi.approveIdeaProposal(activeIdeaId.value, [
      'title',
      'description',
      'category',
      'priority',
      'evaluation',
    ])
    proposalVisible.value = false
    await load()
    toastNotify.success('تم الاعتماد', 'تم اعتماد الحقول التي اقترحها الذكاء الاصطناعي.')
  } catch (error) {
    toastNotify.error(
      'تعذر الاعتماد',
      error?.response?.data?.detail || 'تعذر اعتماد الاقتراح.',
    )
  } finally {
    approvingProposal.value = false
  }
}

async function convertToGoal(idea) {
  if (busyId.value !== null) return
  if (!window.confirm(`هل توافق على تحويل "${idea.title}" إلى هدف؟`)) return
  busyId.value = idea.id
  try {
    const suggestion = idea.ai_proposal?.goal_suggestion
    const goalCategories = [
      'personal',
      'professional',
      'educational',
      'financial',
      'health',
      'business',
      'project',
      'other',
    ]
    const priorities = ['low', 'medium', 'high', 'critical']
    const goal =
      suggestion && typeof suggestion === 'object'
        ? {
            title: suggestion.title || idea.title,
            description: suggestion.description || idea.description,
            category: goalCategories.includes(suggestion.category)
              ? suggestion.category
              : 'personal',
            priority: priorities.includes(suggestion.priority)
              ? suggestion.priority
              : priorities.includes(idea.priority)
                ? idea.priority
                : 'medium',
            target_date: /^\d{4}-\d{2}-\d{2}$/.test(suggestion.target_date || '')
              ? suggestion.target_date
              : null,
          }
        : {}
    await ideasApi.convertIdeaToGoal(idea.id, goal)
    await load()
    toastNotify.success('تم إنشاء الهدف', 'تم ربط الهدف بالفكرة الأصلية.')
  } catch (error) {
    toastNotify.error(
      'تعذر التحويل',
      error?.response?.data?.detail || 'تعذر تحويل الفكرة إلى هدف.',
    )
  } finally {
    busyId.value = null
  }
}

async function createProject(idea) {
  if (busyId.value !== null) return
  if (!window.confirm(`هل توافق على إنشاء مشروع مرتبط بهدف "${idea.title}"؟`)) return
  busyId.value = idea.id
  const suggestedTasks = Array.isArray(idea.ai_proposal?.tasks)
    ? idea.ai_proposal.tasks
        .map((task) => {
          if (typeof task === 'string') return { title: task, description: '' }
          if (!task || typeof task !== 'object') return null
          return { title: task.title || '', description: task.description || '' }
        })
        .filter((task) => task?.title)
    : []
  const plan = idea.ai_proposal?.project_plan
  const project =
    plan && typeof plan === 'object'
      ? {
          title: plan.title || idea.title,
          description: plan.description || idea.description,
          tasks: suggestedTasks,
        }
      : { tasks: suggestedTasks }
  try {
    await ideasApi.createIdeaProject(idea.id, project)
    await load()
    toastNotify.success(
      'تم إنشاء المشروع',
      `تم إنشاء المشروع وربط ${suggestedTasks.length} مهمة مقترحة.`,
    )
  } catch (error) {
    toastNotify.error(
      'تعذر إنشاء المشروع',
      error?.response?.data?.detail || 'تعذر إنشاء المشروع.',
    )
  } finally {
    busyId.value = null
  }
}

async function createContent(idea) {
  if (busyId.value !== null) return
  if (!window.confirm(`هل تريد إنشاء مسودة محتوى مرتبطة بالفكرة "${idea.title}"؟`)) return
  busyId.value = idea.id
  try {
    await ideasApi.createIdeaContent(idea.id, {
      title: idea.title,
      body: idea.description || '',
      content_type: 'post',
    })
    toastNotify.success(
      'تم إنشاء المسودة',
      'تم حفظ مسودة في تطبيق Marketing وربطها بالفكرة والمشروع إن وجد.',
    )
  } catch (error) {
    toastNotify.error(
      'تعذر إنشاء المسودة',
      error?.response?.data?.detail || 'تعذر إنشاء محتوى تسويقي.',
    )
  } finally {
    busyId.value = null
  }
}

async function restore(idea) {
  if (busyId.value !== null) return
  busyId.value = idea.id
  try {
    await ideasApi.restoreIdea(idea.id)
    await load()
    toastNotify.success('تمت الاستعادة', 'تمت استعادة الفكرة إلى حالتها السابقة.')
  } catch (error) {
    toastNotify.error(
      'تعذرت الاستعادة',
      error?.response?.data?.detail || 'تعذرت استعادة الفكرة.',
    )
  } finally {
    busyId.value = null
  }
}

async function archive(idea) {
  if (busyId.value !== null) return
  if (!window.confirm(`هل تريد أرشفة "${idea.title}"؟`)) return
  busyId.value = idea.id
  try {
    await ideasApi.archiveIdea(idea.id)
    await load()
    toastNotify.success('تمت الأرشفة', 'تم نقل الفكرة إلى الأرشيف.')
  } catch (error) {
    toastNotify.error(
      'تعذر الأرشفة',
      error?.response?.data?.detail || 'تعذر أرشفة الفكرة.',
    )
  } finally {
    busyId.value = null
  }
}

watch(statusFilter, load)
onMounted(load)
</script>

