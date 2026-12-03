<template>
  <main class="ideas-page" dir="rtl">
    <header class="ideas-header">
      <div>
        <span class="ideas-eyebrow">SO_IAM_OS · IDEAS WORKSPACE</span>
        <h1>مساحة الأفكار</h1>
        <p>اجمع أفكارك، قيّمها، واستعن بالذكاء الاصطناعي ثم حوّل ما توافق عليه إلى هدف ومشروع ومهام.</p>
      </div>
      <prime_button label="فكرة جديدة" icon="pi pi-plus" @click="openCreate" />
    </header>

    <prime_message v-if="errorMessage" severity="error" :closable="false">
      {{ errorMessage }}
      <prime_button label="إعادة المحاولة" text size="small" @click="load" />
    </prime_message>

    <section class="ideas-toolbar">
      <prime_input_text v-model="search" placeholder="ابحث في الأفكار..." aria-label="بحث" />
      <prime_select
        v-model="statusFilter"
        :options="statusOptions"
        option-label="label"
        option-value="value"
        placeholder="كل الحالات"
        show-clear
      />
      <prime_button
        icon="pi pi-refresh"
        severity="secondary"
        outlined
        aria-label="تحديث"
        :loading="store.loading"
        @click="load"
      />
    </section>

    <section class="ideas-summary">
      <div><span>إجمالي الأفكار</span><strong>{{ store.count }}</strong></div>
      <div><span>قيد الاستكشاف</span><strong>{{ store.items.filter((x) => x.status === 'exploring').length }}</strong></div>
      <div><span>تم تحويلها إلى أهداف</span><strong>{{ store.items.filter((x) => Boolean(x.goal)).length }}</strong></div>
    </section>

    <prime_card>
      <template #content>
        <prime_data_table
          :value="visibleIdeas"
          :loading="store.loading"
          data-key="id"
          paginator
          :rows="10"
          responsive-layout="scroll"
          striped-rows
        >
          <template #empty>
            <div class="ideas-empty">
              <i class="pi pi-lightbulb" />
              <strong>لا توجد أفكار بعد</strong>
              <span>ابدأ بإضافة فكرة تريد دراستها أو تطويرها.</span>
            </div>
          </template>
          <prime_column field="title" header="الفكرة">
            <template #body="{ data }">
              <strong>{{ data.title }}</strong>
              <small class="idea-description">{{ data.description || 'لا يوجد وصف بعد' }}</small>
              <div class="idea-tags">
                <span v-for="tag in data.tags || []" :key="tag">{{ tag }}</span>
              </div>
            </template>
          </prime_column>
          <prime_column field="status" header="الحالة">
            <template #body="{ data }">
              <prime_tag :value="statusLabel(data.status)" :severity="statusSeverity(data.status)" />
            </template>
          </prime_column>
          <prime_column field="priority" header="الأولوية">
            <template #body="{ data }">{{ priorityLabel(data.priority) }}</template>
          </prime_column>
          <prime_column header="التقدم">
            <template #body="{ data }">
              <span v-if="data.goal">هدف #{{ data.goal }}</span>
              <span v-else-if="data.project">مشروع #{{ data.project }}</span>
              <span v-else>لم يتم التحويل</span>
            </template>
          </prime_column>
          <prime_column header="الإجراءات">
            <template #body="{ data }">
              <div class="idea-actions">
                <prime_button icon="pi pi-pencil" text rounded aria-label="تعديل" @click="openEdit(data)" />
                <prime_button
                  icon="pi pi-sparkles"
                  text
                  rounded
                  severity="help"
                  aria-label="تحليل بالذكاء الاصطناعي"
                  :loading="busyId === data.id"
                  :disabled="data.status === 'archived'"
                  @click="analyze(data)"
                />
                <prime_button
                  icon="pi pi-arrow-right"
                  text
                  rounded
                  severity="success"
                  aria-label="تحويل إلى هدف"
                  :disabled="Boolean(data.goal) || data.status === 'archived'"
                  @click="convertToGoal(data)"
                />
                <prime_button
                  icon="pi pi-folder"
                  text
                  rounded
                  severity="info"
                  aria-label="إنشاء مشروع"
                  :disabled="!data.goal || Boolean(data.project) || data.status === 'archived'"
                  @click="createProject(data)"
                />
                <prime_button
                  icon="pi pi-megaphone"
                  text
                  rounded
                  severity="help"
                  aria-label="إنشاء مسودة محتوى"
                  :disabled="data.status === 'archived'"
                  @click="createContent(data)"
                />
                <prime_button
                  v-if="data.status === 'archived'"
                  icon="pi pi-undo"
                  text
                  rounded
                  severity="success"
                  aria-label="استعادة"
                  @click="restore(data)"
                />
                <prime_button
                  v-else
                  icon="pi pi-box"
                  text
                  rounded
                  severity="secondary"
                  aria-label="أرشفة"
                  @click="archive(data)"
                />
              </div>
            </template>
          </prime_column>
        </prime_data_table>
      </template>
    </prime_card>

    <prime_dialog
      v-model:visible="editorVisible"
      modal
      :header="editingId ? 'تعديل الفكرة' : 'إضافة فكرة'"
      :style="{ width: 'min(680px, 94vw)' }"
      :draggable="false"
    >
      <form class="idea-form" @submit.prevent="saveIdea">
        <label>عنوان الفكرة
          <prime_input_text v-model.trim="form.title" required maxlength="255" />
        </label>
        <label>الوصف
          <prime_textarea v-model="form.description" rows="4" auto-resize />
        </label>
        <div class="idea-form-grid">
          <label>التصنيف
            <prime_input_text v-model.trim="form.category" placeholder="مثال: تعليم، منتج، أعمال" />
          </label>
          <label>الأولوية
            <prime_select v-model="form.priority" :options="priorityOptions" option-label="label" option-value="value" />
          </label>
        </div>
        <label>الوسوم (افصل بينها بفاصلة)
          <prime_input_text v-model="tagsInput" placeholder="تعلم، AI، مشروع" />
        </label>
        <label>المصدر أو رابط الفكرة
          <prime_input_text v-model.trim="form.source" placeholder="المصدر" />
          <prime_input_text v-model.trim="form.source_url" placeholder="https://..." />
        </label>
        <label>ملاحظات
          <prime_textarea v-model="form.notes" rows="3" auto-resize />
        </label>
        <div class="idea-form-actions">
          <prime_button label="إلغاء" severity="secondary" text type="button" @click="editorVisible = false" />
          <prime_button label="حفظ الفكرة" icon="pi pi-check" type="submit" :loading="store.saving" />
        </div>
      </form>
    </prime_dialog>

    <prime_dialog
      v-model:visible="proposalVisible"
      modal
      header="اقتراح الذكاء الاصطناعي"
      :style="{ width: 'min(760px, 94vw)' }"
    >
      <div v-if="activeProposal" class="proposal-content">
        <p>{{ activeProposal.summary || 'تم إعداد تحليل للفكرة.' }}</p>
        <h3>التقييم المقترح</h3>
        <pre>{{ JSON.stringify(activeProposal.evaluation || {}, null, 2) }}</pre>
        <h3>الفرص والمخاطر</h3>
        <pre>{{ JSON.stringify({ opportunities: activeProposal.opportunities, risks: activeProposal.risks }, null, 2) }}</pre>
        <h3>المعرفة والمهارات المطلوبة</h3>
        <pre>{{ JSON.stringify({ required_knowledge: activeProposal.required_knowledge, missing_skills: activeProposal.missing_skills }, null, 2) }}</pre>
        <h3>اقتراح الهدف وخطة المشروع والمهام</h3>
        <pre>{{ JSON.stringify({ goal_suggestion: activeProposal.goal_suggestion, project_plan: activeProposal.project_plan, tasks: activeProposal.tasks }, null, 2) }}</pre>
        <p class="proposal-note">هذا اقتراح فقط. لن تتغير بيانات الفكرة أو تُنشأ سجلات تابعة إلا بعد موافقتك.</p>
        <div class="idea-form-actions">
          <prime_button label="إغلاق" severity="secondary" text @click="proposalVisible = false" />
          <prime_button label="اعتماد الحقول المقترحة" icon="pi pi-check" @click="approveProposal" />
        </div>
      </div>
    </prime_dialog>
  </main>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useToast } from 'primevue/usetoast'
import { useIdeasStore } from '@/stores/ideas/ideasStore'
import * as ideasApi from '@/services/Ideas/ideas'

const store = useIdeasStore()
const toast = useToast()
const search = ref('')
const statusFilter = ref(null)
const editorVisible = ref(false)
const proposalVisible = ref(false)
const editingId = ref(null)
const busyId = ref(null)
const activeIdeaId = ref(null)
const activeProposal = ref(null)
const errorMessage = ref('')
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
const visibleIdeas = computed(() => {
  const query = search.value.trim().toLowerCase()
  return store.items.filter((idea) => {
    const matchesStatus = !statusFilter.value || idea.status === statusFilter.value
    const matchesSearch = !query || `${idea.title} ${idea.description} ${(idea.tags || []).join(' ')}`.toLowerCase().includes(query)
    return matchesStatus && matchesSearch
  })
})

function statusLabel(status) {
  return ({ draft: 'مسودة', exploring: 'استكشاف', validated: 'تم التحقق', converted: 'تم التحويل', rejected: 'مرفوضة', archived: 'مؤرشفة' })[status] || status
}
function statusSeverity(status) {
  return ({ validated: 'success', converted: 'success', rejected: 'danger', exploring: 'info', archived: 'secondary' })[status] || 'secondary'
}
function priorityLabel(priority) {
  return ({ low: 'منخفضة', medium: 'متوسطة', high: 'عالية', critical: 'حرجة' })[priority] || priority
}
function resetForm() {
  Object.assign(form, { title: '', description: '', category: '', priority: 'medium', tags: [], source: '', source_url: '', notes: '' })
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
  errorMessage.value = ''
  try {
    await store.fetchIdeas({ include_archived: statusFilter.value === 'archived' })
  } catch (error) {
    errorMessage.value = error?.response?.data?.detail || 'تعذر تحميل الأفكار من الخادم.'
  }
}
async function saveIdea() {
  const payload = { ...form, tags: tagsInput.value.split(',').map((tag) => tag.trim()).filter(Boolean) }
  try {
    if (editingId.value) await store.updateIdea(editingId.value, payload)
    else await store.createIdea(payload)
    editorVisible.value = false
    toast.add({ severity: 'success', summary: 'تم الحفظ', detail: 'تم حفظ الفكرة بنجاح.', life: 3000 })
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذر الحفظ', detail: error?.response?.data?.detail || 'راجع البيانات وحاول مرة أخرى.', life: 4000 })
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
    toast.add({ severity: 'error', summary: 'تعذر التحليل', detail: error?.response?.data?.error || 'تحقق من إعداد مزود الذكاء الاصطناعي.', life: 5000 })
  } finally {
    busyId.value = null
  }
}
async function approveProposal() {
  try {
    await ideasApi.approveIdeaProposal(activeIdeaId.value, ['title', 'description', 'category', 'priority', 'evaluation'])
    proposalVisible.value = false
    await load()
    toast.add({ severity: 'success', summary: 'تم الاعتماد', detail: 'تم اعتماد الحقول التي اقترحها الذكاء الاصطناعي.', life: 3000 })
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذر الاعتماد', detail: error?.response?.data?.detail || 'تعذر اعتماد الاقتراح.', life: 4000 })
  }
}
async function convertToGoal(idea) {
  if (!window.confirm(`هل توافق على تحويل "${idea.title}" إلى هدف؟`)) return
  try {
    const suggestion = idea.ai_proposal?.goal_suggestion
    const goalCategories = ['personal', 'professional', 'educational', 'financial', 'health', 'business', 'project', 'other']
    const priorities = ['low', 'medium', 'high', 'critical']
    const goal = suggestion && typeof suggestion === 'object'
      ? {
          title: suggestion.title || idea.title,
          description: suggestion.description || idea.description,
          category: goalCategories.includes(suggestion.category) ? suggestion.category : 'personal',
          priority: priorities.includes(suggestion.priority) ? suggestion.priority : (priorities.includes(idea.priority) ? idea.priority : 'medium'),
          target_date: /^\\d{4}-\\d{2}-\\d{2}$/.test(suggestion.target_date || '') ? suggestion.target_date : null,
        }
      : {}
    await ideasApi.convertIdeaToGoal(idea.id, goal)
    await load()
    toast.add({ severity: 'success', summary: 'تم إنشاء الهدف', detail: 'تم ربط الهدف بالفكرة الأصلية.', life: 3500 })
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذر التحويل', detail: error?.response?.data?.detail || 'تعذر تحويل الفكرة إلى هدف.', life: 4000 })
  }
}
async function createProject(idea) {
  if (!window.confirm(`هل توافق على إنشاء مشروع مرتبط بهدف "${idea.title}"؟`)) return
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
  const project = plan && typeof plan === 'object'
    ? { title: plan.title || idea.title, description: plan.description || idea.description, tasks: suggestedTasks }
    : { tasks: suggestedTasks }
  try {
    await ideasApi.createIdeaProject(idea.id, project)
    await load()
    toast.add({ severity: 'success', summary: 'تم إنشاء المشروع', detail: `تم إنشاء المشروع وربط ${suggestedTasks.length} مهمة مقترحة.`, life: 3500 })
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذر إنشاء المشروع', detail: error?.response?.data?.detail || 'تعذر إنشاء المشروع.', life: 4000 })
  }
}
async function createContent(idea) {
  if (!window.confirm(`هل تريد إنشاء مسودة محتوى مرتبطة بالفكرة "${idea.title}"؟`)) return
  try {
    await ideasApi.createIdeaContent(idea.id, {
      title: idea.title,
      body: idea.description || '',
      content_type: 'post',
    })
    toast.add({ severity: 'success', summary: 'تم إنشاء المسودة', detail: 'تم حفظ مسودة في تطبيق Marketing وربطها بالفكرة والمشروع إن وجد.', life: 3500 })
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذر إنشاء المسودة', detail: error?.response?.data?.detail || 'تعذر إنشاء محتوى تسويقي.', life: 4000 })
  }
}
async function restore(idea) {
  try {
    await ideasApi.restoreIdea(idea.id)
    await load()
    toast.add({ severity: 'success', summary: 'تمت الاستعادة', detail: 'تمت استعادة الفكرة إلى حالتها السابقة.', life: 3000 })
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذرت الاستعادة', detail: error?.response?.data?.detail || 'تعذرت استعادة الفكرة.', life: 4000 })
  }
}
async function archive(idea) {
  if (!window.confirm(`هل تريد أرشفة "${idea.title}"؟`)) return
  try {
    await ideasApi.archiveIdea(idea.id)
    await load()
  } catch (error) {
    toast.add({ severity: 'error', summary: 'تعذر الأرشفة', detail: error?.response?.data?.detail || 'تعذر أرشفة الفكرة.', life: 4000 })
  }
}
watch(statusFilter, load)
onMounted(load)
</script>

<style scoped>
.ideas-page { display: grid; gap: 1.25rem; padding: clamp(1rem, 2vw, 2rem); color: var(--p-text-color); }
.ideas-header { display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
.ideas-header h1 { margin: .35rem 0; font-size: clamp(1.7rem, 3vw, 2.4rem); }
.ideas-header p { margin: 0; color: var(--p-text-muted-color); max-width: 760px; }
.ideas-eyebrow { color: var(--p-primary-color); font-size: .75rem; font-weight: 700; letter-spacing: .08em; }
.ideas-toolbar { display: flex; gap: .75rem; flex-wrap: wrap; }
.ideas-toolbar > * { min-width: 180px; }
.ideas-summary { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .8rem; }
.ideas-summary > div { display: grid; gap: .35rem; padding: 1rem; border: 1px solid var(--p-content-border-color); border-radius: 14px; background: var(--p-content-background); }
.ideas-summary span, .idea-description { color: var(--p-text-muted-color); font-size: .82rem; }
.ideas-summary strong { font-size: 1.5rem; }
.idea-description { display: block; margin-top: .25rem; max-width: 420px; }
.idea-tags { display: flex; gap: .3rem; flex-wrap: wrap; margin-top: .4rem; }
.idea-tags span { padding: .15rem .45rem; border-radius: 20px; background: var(--p-surface-100); font-size: .72rem; }
.idea-actions { display: flex; align-items: center; white-space: nowrap; }
.ideas-empty { display: grid; justify-items: center; gap: .5rem; padding: 2.5rem 1rem; color: var(--p-text-muted-color); }
.ideas-empty i { font-size: 2rem; }
.idea-form { display: grid; gap: 1rem; }
.idea-form label { display: grid; gap: .45rem; font-weight: 600; }
.idea-form label > * { width: 100%; }
.idea-form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .8rem; }
.idea-form-actions { display: flex; justify-content: flex-end; gap: .5rem; margin-top: .5rem; }
.proposal-content pre { white-space: pre-wrap; overflow-wrap: anywhere; padding: .8rem; border-radius: 10px; background: var(--p-surface-100); }
.proposal-note { color: var(--p-text-muted-color); font-size: .9rem; }
@media (max-width: 680px) { .ideas-summary, .idea-form-grid { grid-template-columns: 1fr; } .ideas-header { align-items: stretch; } }
</style>
