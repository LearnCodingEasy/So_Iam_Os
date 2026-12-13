<template>
  <main class="ai-control-page" :dir="direction">
    <header class="ai-control-header">
      <div>
        <span class="eyebrow">AI CONTROL CENTER</span>
        <h1>مركز التحكم بالذكاء الاصطناعي</h1>
        <p>إدارة المزودين والمفاتيح والنماذج، واستخدام نفس إعدادات AI في تطبيقات النظام.</p>
      </div>
      <div class="header-status">
        <Tag :value="settings.preferred_provider || 'ollama'" severity="info" />
        <Tag
          :value="engineSettings.fallback_enabled ? 'Fallback ON' : 'Fallback OFF'"
          :severity="engineSettings.fallback_enabled ? 'success' : 'secondary'"
        />
      </div>
    </header>

    <section class="provider-grid">
      <Card class="provider-card">
        <template #title>إعدادات المزودين</template>
        <template #content>
          <div class="provider-form">
            <label for="ai-provider">المزود</label>
            <Select
              id="ai-provider"
              v-model="selectedProvider"
              :options="providerOptions"
              optionLabel="label"
              optionValue="value"
              placeholder="اختر المزود"
              class="w-full"
              @change="loadModels()"
            />
            <label for="ai-base-url">Base URL (اختياري)</label>
            <InputText
              id="ai-base-url"
              v-model="baseUrl"
              placeholder="https://..."
              class="w-full"
            />
            <small v-if="errors.baseUrl" class="field-error">{{ errors.baseUrl }}</small>
            <label for="ai-model">الموديل</label>
            <Select
              id="ai-model"
              v-model="selectedModel"
              :options="modelOptions"
              optionLabel="label"
              optionValue="value"
              placeholder="اختر الموديل أو اكتب اسمه"
              editable
              class="w-full"
            />
            <label for="ai-api-key">مفتاح API</label>
            <small v-if="errors.apiKey" class="field-error">{{ errors.apiKey }}</small>
            <Password
              id="ai-api-key"
              v-model="apiKey"
              :feedback="false"
              toggleMask
              :placeholder="
                credentialStatus ? 'اتركه فارغًا للاحتفاظ بالمفتاح الحالي' : 'أدخل API Key'
              "
              class="w-full"
              inputClass="w-full"
            />
            <label for="ai-priority">أولوية المزود</label>
            <InputText id="ai-priority" v-model="priority" inputmode="numeric" class="w-full" />
            <div class="setting-toggle">
              <Checkbox v-model="providerEnabled" inputId="provider-enabled" binary />
              <label for="provider-enabled">السماح باستخدام هذا المزود في التوجيه</label>
            </div>
            <small v-if="errors.priority" class="field-error">{{ errors.priority }}</small>
            <div class="provider-actions">
              <Button
                label="حفظ إعدادات المزود"
                icon="pi pi-lock"
                :loading="savingCredential"
                @click="saveProviderCredential"
              />
              <Button
                label="اختبار الاتصال"
                icon="pi pi-bolt"
                severity="secondary"
                outlined
                :loading="testingProvider"
                @click="testProvider"
              />
            </div>
            <div class="provider-actions">
              <Button
                label="تعيين كمزود افتراضي"
                icon="pi pi-check"
                :loading="savingSettings"
                @click="saveProviderSettings"
              />
              <Button
                label="تحميل النماذج"
                icon="pi pi-refresh"
                severity="secondary"
                outlined
                :loading="loadingModels"
                @click="loadModels"
              />
            </div>
            <Message
              v-if="providerMessage"
              :severity="providerMessage.severity"
              :closable="true"
              @close="providerMessage = null"
              >{{ providerMessage.text }}</Message
            >
            <small class="security-note"
              >المفتاح يُرسل إلى Django ويُخزن مشفرًا. لا يتم إرجاع قيمته إلى المتصفح بعد
              الحفظ.</small
            >
          </div>
        </template>
      </Card>

      <Card class="provider-card">
        <template #title>حالة المزودين</template>
        <template #content>
          <div v-if="providerRows.length" class="provider-list">
            <div v-for="item in providerRows" :key="item.provider" class="provider-row">
              <div>
                <strong>{{ providerLabel(item.provider) }}</strong>
                <small>{{ providerHealthLabel(item) }} · الأولوية {{ item.priority ?? 100 }}</small>
              </div>
              <div class="provider-tags">
                <Tag v-if="item.is_default" value="افتراضي" severity="success" />
                <Tag
                  :value="item.enabled === false ? 'موقوف' : 'مسموح بالتوجيه'"
                  :severity="item.enabled === false ? 'secondary' : 'info'"
                />
                <Tag
                  :value="
                    credentialFor(item.provider)?.status === 'valid'
                      ? 'تم التحقق'
                      : credentialFor(item.provider)?.status === 'invalid'
                        ? 'بيانات الاعتماد غير صالحة'
                        : credentialFor(item.provider)?.status === 'needs_review' && item.has_api_key
                          ? 'يحتاج مراجعة'
                          : item.has_api_key
                            ? 'غير مختبر'
                            : 'غير مُعد'
                  "
                  :severity="
                    credentialFor(item.provider)?.status === 'valid'
                      ? 'success'
                      : credentialFor(item.provider)?.status === 'invalid'
                        ? 'danger'
                        : credentialFor(item.provider)?.status === 'needs_review' && item.has_api_key
                          ? 'warn'
                          : 'secondary'
                  "
                />
                <Button
                  v-if="item.has_api_key"
                  icon="pi pi-trash"
                  text
                  rounded
                  severity="danger"
                  aria-label="حذف المفتاح"
                  @click="removeCredential(item.provider)"
                />
              </div>
            </div>
          </div>
          <Message v-else severity="info">لا توجد بيانات مزودين حتى الآن.</Message>
        </template>
      </Card>
    </section>

    <section class="engine-settings-grid">
      <Card class="engine-settings-card">
        <template #title>سياسات محرك الذكاء الاصطناعي</template>
        <template #content>
          <div class="engine-settings-form">
            <div class="setting-toggle">
              <Checkbox
                v-model="engineSettings.fallback_enabled"
                inputId="fallback-enabled"
                binary
              />
              <label for="fallback-enabled">تفعيل Fallback Chain</label>
              <Tag
                :value="engineSettings.fallback_enabled ? 'مفعّل' : 'متوقف'"
                :severity="engineSettings.fallback_enabled ? 'success' : 'secondary'"
              />
            </div>
            <small
              >عند الإيقاف، لن ينتقل النظام تلقائيًا إلى مزود آخر. سياسة إعادة المحاولة تظل
              مستقلة.</small
            >
            <div class="setting-toggle">
              <Checkbox v-model="engineSettings.context_enabled" inputId="context-enabled" binary />
              <label for="context-enabled">تفعيل بناء السياق</label>
            </div>
            <div class="setting-toggle">
              <Checkbox
                v-model="engineSettings.streaming_enabled"
                inputId="streaming-enabled"
                binary
              />
              <label for="streaming-enabled">تفعيل Streaming</label>
            </div>
            <label for="ai-temperature">Temperature</label>
            <InputText
              id="ai-temperature"
              v-model.number="engineSettings.temperature"
              type="number"
              min="0"
              max="2"
              step="0.1"
            />
            <label for="ai-timeout">Timeout بالثواني</label>
            <InputText
              id="ai-timeout"
              v-model.number="engineSettings.timeout_seconds"
              type="number"
              min="3"
              max="300"
            />
            <label for="ai-context-tokens">أقصى Context Tokens</label>
            <InputText
              id="ai-context-tokens"
              v-model.number="engineSettings.max_context_tokens"
              type="number"
              min="256"
            />
            <Button
              label="حفظ سياسات المحرك"
              icon="pi pi-save"
              :loading="savingEngineSettings"
              @click="saveEngineSettings"
            />
          </div>
        </template>
      </Card>

      <Card class="engine-settings-card">
        <template #title>توجيه المهام Task Routing</template>
        <template #content>
          <div class="engine-settings-form">
            <label for="task-type">نوع المهمة</label>
            <Select
              id="task-type"
              v-model="selectedTaskType"
              :options="taskTypeOptions"
              optionLabel="label"
              optionValue="value"
              class="w-full"
            />
            <div class="setting-toggle">
              <Checkbox v-model="taskFallbackEnabled" inputId="task-policy-enabled" binary />
              <label for="task-policy-enabled">السماح بالـ Fallback لهذه المهمة</label>
            </div>
            <label for="task-primary-provider">المزود الأساسي للمهمة</label>
            <Select
              id="task-primary-provider"
              v-model="taskPrimaryProvider"
              :options="providerOptions"
              optionLabel="label"
              optionValue="value"
              class="w-full"
            />
            <label for="task-fallback-providers">مزودو Fallback بالترتيب</label>
            <MultiSelect
              id="task-fallback-providers"
              v-model="taskFallbackProviders"
              :options="providerOptions.filter((item) => item.value !== taskPrimaryProvider)"
              optionLabel="label"
              optionValue="value"
              display="chip"
              class="w-full"
              placeholder="اختر البدائل"
            />
            <label for="task-model">موديل مفضل للمهمة (اختياري)</label>
            <InputText
              id="task-model"
              v-model="taskPreferredModel"
              placeholder="اتركه فارغًا لاستخدام الموديل الافتراضي"
            />
            <Button
              label="حفظ سياسة المهمة"
              icon="pi pi-check"
              :loading="savingTaskPolicy"
              @click="saveTaskPolicy"
            />
            <small
              >يتم حفظ السياسة في AISettings.task_routing_policies، وتُطبق فقط على أنواع المهام التي
              يدعمها Backend.</small
            >
          </div>
        </template>
      </Card>
    </section>

    <section class="ai-workspace-grid">
      <Card>
        <template #title>المحادثة</template>
        <template #content>
          <div class="conversation-toolbar">
            <Select
              v-model="activeConversationId"
              :options="conversationOptions"
              optionLabel="label"
              optionValue="value"
              placeholder="محادثة جديدة"
              class="conversation-select"
              @change="selectConversation"
            />
            <div class="conversation-actions">
              <Button
                label="محادثة جديدة"
                icon="pi pi-plus"
                severity="secondary"
                outlined
                @click="startNewConversation"
              />
              <Button
                v-if="activeConversationId"
                label="أرشفة"
                icon="pi pi-inbox"
                severity="secondary"
                text
                @click="archiveConversation"
              />
            </div>
          </div>
          <div class="messages">
            <div v-for="m in messages" :key="m.id" :class="['message', m.role]">
              <small
                >{{ m.role }}
                <span v-if="m.provider">· {{ m.provider }} / {{ m.model }}</span></small
              >
              <MarkdownRenderer v-if="m.role === 'assistant'" :content="m.content" />
              <div v-else>{{ m.content }}</div>
            </div>
            <Message v-if="chatError" severity="error">{{ chatError }}</Message>
          </div>
          <div class="composer">
            <div class="setting-toggle">
              <Checkbox v-model="useTaskRouting" inputId="chat-use-task-routing" binary />
              <label for="chat-use-task-routing">استخدم توجيه المهمة المحفوظ بدل فرض المزود المختار</label>
            </div>
            <small>عند التفعيل، يستطيع Backend تطبيق المزود والنموذج المحددين لسياسة مهمة chat. عند الإيقاف، يصبح المزود والنموذج المختاران هما الاختيار الأساسي الصريح، مع استمرار Fallback وفق إعداد المحرك.</small>
            <Textarea v-model="prompt" rows="4" placeholder="اكتب طلبك..." />
            <div class="composer-actions">
              <Button
                label="إرسال"
                icon="pi pi-send"
                :loading="sending"
                :disabled="!prompt.trim() || sending"
                @click="send"
              />
              <Button
                v-if="sending"
                label="إيقاف التوليد"
                icon="pi pi-stop"
                severity="danger"
                outlined
                @click="cancelGeneration"
              />
            </div>
          </div>
        </template>
      </Card>

      <Card>
        <template #title>إنشاء خطة تعلم</template>
        <template #content>
          <Textarea
            v-model="planPrompt"
            rows="5"
            placeholder="مثال: أريد تعلم Django Advanced خلال 8 أسابيع"
          />
          <div class="provider-actions">
            <Button
              label="إنشاء معاينة"
              icon="pi pi-sparkles"
              :loading="generating"
              :disabled="!planPrompt.trim()"
              @click="generate"
            />
            <Button
              label="توليد بالخلفية"
              icon="pi pi-clock"
              severity="secondary"
              outlined
              :loading="asyncGenerating"
              :disabled="!planPrompt.trim()"
              @click="generateAsync"
            />
            <Button
              v-if="plan"
              label="اعتماد وإنشاء"
              severity="success"
              icon="pi pi-check"
              :loading="approving"
              @click="approve"
            />
          </div>
          <Message v-if="planError" severity="error">{{ planError }}</Message>
          <Message v-if="taskStatus" severity="info">حالة المهمة: {{ taskStatus.status }}</Message>
          <MarkdownRenderer v-if="plan" :content="planMarkdown" />
        </template>
      </Card>
    </section>

    <section class="ai-operations-embedded">
      <div class="operations-heading">
        <div>
          <span class="eyebrow">OBSERVABILITY & GOVERNANCE</span>
          <h2>مراقبة وتشغيل محرك AI</h2>
          <p>الاستهلاك والتكلفة والتنفيذات والميزانيات وسير العمل والتدقيق والتشخيص.</p>
        </div>
      </div>
      <AIOperationsView />
    </section>
  </main>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { gsap } from 'gsap'
import { useForm } from 'vee-validate'
import { toTypedSchema } from '@vee-validate/zod'
import { z } from 'zod'
import NProgress from 'nprogress'
import Button from 'primevue/button'
import Card from 'primevue/card'
import Message from 'primevue/message'
import Password from 'primevue/password'
import Select from 'primevue/select'
import Tag from 'primevue/tag'
import Textarea from 'primevue/textarea'
import InputText from 'primevue/inputtext'
import Checkbox from 'primevue/checkbox'
import MultiSelect from 'primevue/multiselect'
import AIOperationsView from './AIOperationsView.vue'
import MarkdownRenderer from '@/components/ai/MarkdownRenderer.vue'
import { sendMessage, streamMessage } from '@/services/AI/Ai'
import {
  approveLearningPlan,
  deleteCredential,
  getAISettings,
  getCredentials,
  getProviderModels,
  listAIProviders,
  previewLearningPlan,
  saveCredential,
  testProviderConnection,
  updateAISettings,
  getTaskStatus,
  startLearningPlanAsync,
  listAIConversations,
  createAIConversation,
  getAIConversation,
  setAIConversationAction,
} from '@/services/AI/aiControl'

const { locale } = useI18n()
const direction = computed(() => (locale.value === 'ar' ? 'rtl' : 'ltr'))

const providerOptions = [
  { label: 'Ollama', value: 'ollama' },
  { label: 'OpenAI', value: 'openai' },
  { label: 'OpenRouter', value: 'openrouter' },
  { label: 'Google Gemini', value: 'gemini' },
  { label: 'DeepSeek', value: 'deepseek' },
]
const settings = ref({ preferred_provider: 'ollama', preferred_model: '' })
const selectedProvider = ref('ollama')
const selectedModel = ref('')
const useTaskRouting = ref(true)

const credentials = ref([])
const providerRows = ref([])
const modelOptions = ref([])
const providerMessage = ref(null)
const chatError = ref('')
const planError = ref('')
const messages = ref([])
const prompt = ref('')
const planPrompt = ref('')
const plan = ref(null)
const taskStatus = ref(null)
const sending = ref(false)
const streamController = ref(null)
const generating = ref(false)
const asyncGenerating = ref(false)
const approving = ref(false)
const savingCredential = ref(false)
const savingSettings = ref(false)
const testingProvider = ref(false)
const loadingModels = ref(false)
const savingEngineSettings = ref(false)
const savingTaskPolicy = ref(false)
const providerEnabled = ref(true)
const providerTestResults = ref({})
const engineSettings = ref({
  fallback_enabled: true,
  context_enabled: true,
  streaming_enabled: true,
  temperature: 0.7,
  timeout_seconds: 35,
  max_context_tokens: 6000,
  task_routing_policies: {},
})
const taskTypeOptions = [
  'chat',
  'agent_plan',
  'agent_step',
  'workflow_plan',
  'tool_design',
  'tool_evaluation',
  'codex_analysis',
  'goal_plan',
  'goal_coach',
  'idea_analysis',
  'job_analysis',
  'job_cover_letter',
  'learning_content',
  'learning_tutor',
  'finance_analysis',
  'task_generation',
  'knowledge_synthesis',
  'memory_recall',
  'project_planning',
].map((value) => ({ value, label: value.replaceAll('_', ' ') }))
const selectedTaskType = ref('chat')
const taskPrimaryProvider = ref('ollama')
const taskFallbackProviders = ref([])
const taskPreferredModel = ref('')
const taskFallbackEnabled = ref(true)
const conversations = ref([])
const activeConversationId = ref(null)
const conversationOptions = computed(() =>
  conversations.value.map((item) => ({
    value: item.id,
    label: item.title || `محادثة #${item.id}`,
  })),
)

const credentialSchema = toTypedSchema(
  z.object({
    apiKey: z.string().trim().optional().or(z.literal('')),
    baseUrl: z.string().trim().url('Base URL غير صالح').or(z.literal('')),
    model: z.string().trim().max(255).optional(),
    priority: z.coerce.number().int().min(1).max(999),
  }),
)
const { handleSubmit, errors, defineField } = useForm({
  validationSchema: credentialSchema,
  initialValues: { apiKey: '', baseUrl: '', model: '', priority: 100 },
})
const [apiKey] = defineField('apiKey')
const [baseUrl] = defineField('baseUrl')
const [model] = defineField('model')
const [priority] = defineField('priority')

const planMarkdown = computed(() =>
  plan.value ? `\`\`\`json\n${JSON.stringify(plan.value, null, 2)}\n\`\`\`` : '',
)

const credentialStatus = computed(() =>
  credentials.value.some((item) => item.provider === selectedProvider.value && item.has_api_key),
)

function syncProviderConfiguration(provider = selectedProvider.value) {
  const saved = credentials.value.find((item) => item.provider === provider)
  if (!saved) {
    baseUrl.value = ''
    model.value = ''
    priority.value = 100
    providerEnabled.value = true
    if (settings.value.preferred_provider !== provider) selectedModel.value = ''
    return
  }
  baseUrl.value = saved.base_url || ''
  model.value = saved.model || ''
  priority.value = saved.priority ?? 100
  providerEnabled.value = saved.enabled !== false
  if (saved.model) selectedModel.value = saved.model
  else if (settings.value.preferred_provider !== provider) selectedModel.value = ''
}

function loadTaskPolicy(taskType = selectedTaskType.value) {
  const policy = engineSettings.value.task_routing_policies?.[taskType] || {}
  taskPrimaryProvider.value = policy.primary_provider || selectedProvider.value || 'ollama'
  taskFallbackEnabled.value = policy.enabled !== false
  taskFallbackProviders.value = Array.isArray(policy.fallback_providers)
    ? [...policy.fallback_providers]
    : []
  taskPreferredModel.value = policy.model_overrides?.[taskPrimaryProvider.value] || ''
}

function providerLabel(provider) {
  return providerOptions.find((item) => item.value === provider)?.label || provider
}

function credentialFor(provider) {
  return credentials.value.find((item) => item.provider === provider) || null
}

function providerHealthLabel(item) {
  const tested = providerTestResults.value[item.provider]
  if (tested === true) return 'اتصال وتوليد تم التحقق منهما'
  if (tested === false) return 'فشل آخر اختبار اتصال/توليد'
  const credential = credentialFor(item.provider)
  if (credential?.status === 'invalid') return 'فشل التحقق من بيانات الاعتماد؛ راجع المفتاح المحفوظ'
  if (credential?.status === 'needs_review' && item.has_api_key)
    return 'لم يكتمل التحقق؛ قد يكون السبب اتصال المزود أو إعداداته'
  if (credential?.status === 'valid') return 'تم التحقق سابقًا من بيانات الاعتماد'
  if (item.has_api_key) return 'مفتاح محفوظ — لم يتم التحقق من الاتصال'
  return item.provider === 'ollama'
    ? 'مزود محلي — لم يتم التحقق من الاتصال'
    : 'لا يوجد مفتاح مستخدم محفوظ'
}

async function refreshProviderData() {
  const [savedCredentials, providers] = await Promise.all([getCredentials(), listAIProviders()])
  credentials.value = savedCredentials
  providerRows.value = providers.providers || []
  syncProviderConfiguration()
}

async function load() {
  try {
    settings.value = await getAISettings()
    engineSettings.value = {
      ...engineSettings.value,
      ...settings.value,
      task_routing_policies: settings.value.task_routing_policies || {},
    }
    selectedProvider.value = settings.value.preferred_provider || 'ollama'
    selectedModel.value = settings.value.preferred_model || ''
    gsap.fromTo(
      '.ai-control-header',
      { opacity: 0, y: 8 },
      { opacity: 1, y: 0, duration: 0.35, ease: 'power2.out' },
    )
    await refreshProviderData()
    loadTaskPolicy()
    await Promise.all([loadModels(), refreshConversations()])
  } catch (error) {
    providerMessage.value = {
      severity: 'error',
      text: error?.response?.data?.detail || 'تعذر تحميل إعدادات الذكاء الاصطناعي.',
    }
  }
}

const saveProviderCredential = handleSubmit(async (values) => {
  savingCredential.value = true
  providerMessage.value = null
  try {
    NProgress.start()
    const credentialPayload = {
      provider: selectedProvider.value,
      base_url: values.baseUrl,
      model: values.model || selectedModel.value,
      priority: values.priority,
      enabled: providerEnabled.value,
    }
    if (values.apiKey.trim()) credentialPayload.api_key = values.apiKey.trim()
    await saveCredential(credentialPayload)
    apiKey.value = ''
    await refreshProviderData()
    providerMessage.value = {
      severity: 'success',
      text: `تم حفظ إعدادات ${providerLabel(selectedProvider.value)} بشكل آمن.`,
    }
  } catch (error) {
    providerMessage.value = {
      severity: 'error',
      text: error?.response?.data?.detail || 'تعذر حفظ المفتاح.',
    }
  } finally {
    savingCredential.value = false
    NProgress.done()
  }
})

async function removeCredential(provider) {
  if (!window.confirm(`هل تريد حذف بيانات اعتماد ${providerLabel(provider)}؟`)) return
  try {
    await deleteCredential(provider)
    await refreshProviderData()
    providerMessage.value = {
      severity: 'success',
      text: `تم حذف بيانات ${providerLabel(provider)}.`,
    }
  } catch {
    providerMessage.value = { severity: 'error', text: 'تعذر حذف بيانات المزود.' }
  }
}

async function saveProviderSettings() {
  savingSettings.value = true
  try {
    settings.value = await updateAISettings({
      preferred_provider: selectedProvider.value,
      preferred_model: selectedModel.value,
    })
    providerMessage.value = { severity: 'success', text: 'تم تحديث المزود الافتراضي.' }
    await refreshProviderData()
  } catch (error) {
    providerMessage.value = {
      severity: 'error',
      text: error?.response?.data?.detail || 'تعذر تحديث الإعدادات.',
    }
  } finally {
    savingSettings.value = false
  }
}

async function testProvider() {
  testingProvider.value = true
  try {
    const result = await testProviderConnection(selectedProvider.value, selectedModel.value)
    providerTestResults.value = {
      ...providerTestResults.value,
      [selectedProvider.value]: Boolean(result.connected && result.generation_verified !== false),
    }
    providerMessage.value = {
      severity: result.connected && result.generation_verified !== false ? 'success' : 'error',
      text:
        result.connected && result.generation_verified !== false
          ? `تم التحقق من الاتصال والتوليد باستخدام ${result.model || selectedModel.value || selectedProvider.value}.`
          : result.error || 'فشل الاتصال أو اختبار التوليد.',
    }
    if (result.connected) await loadModels(true)
    await refreshProviderData()
  } catch (error) {
    providerTestResults.value = { ...providerTestResults.value, [selectedProvider.value]: false }
    providerMessage.value = {
      severity: 'error',
      text: error?.response?.data?.error || 'فشل اختبار الاتصال.',
    }
  } finally {
    testingProvider.value = false
  }
}

async function loadModels(force = false) {
  loadingModels.value = true
  modelOptions.value = []
  try {
    const result = await getProviderModels(selectedProvider.value, force)
    modelOptions.value = (result.models || []).map((item) => ({
      label: item.name || item.id,
      value: item.id,
    }))
  } catch (error) {
    providerMessage.value = {
      severity: 'warn',
      text:
        error?.response?.data?.error || 'تعذر تحميل قائمة النماذج؛ يمكنك كتابة اسم الموديل يدويًا.',
    }
  } finally {
    loadingModels.value = false
  }
}

async function refreshConversations() {
  try {
    conversations.value = await listAIConversations()
  } catch {
    conversations.value = []
  }
}

async function startNewConversation() {
  try {
    const conversation = await createAIConversation({
      provider: selectedProvider.value,
      model: selectedModel.value,
      title: '',
    })
    activeConversationId.value = conversation.id
    messages.value = conversation.messages || []
    await refreshConversations()
  } catch (error) {
    chatError.value = error?.response?.data?.detail || 'تعذر إنشاء محادثة جديدة.'
  }
}

async function selectConversation() {
  if (!activeConversationId.value) {
    messages.value = []
    return
  }
  try {
    const conversation = await getAIConversation(activeConversationId.value)
    if (conversation.provider) selectedProvider.value = conversation.provider
    if (conversation.model) selectedModel.value = conversation.model
    messages.value = conversation.messages || []
  } catch (error) {
    chatError.value = error?.response?.data?.detail || 'تعذر تحميل المحادثة.'
  }
}

async function archiveConversation() {
  if (!activeConversationId.value || !window.confirm('هل تريد أرشفة المحادثة الحالية؟')) return
  try {
    await setAIConversationAction(activeConversationId.value, 'archive')
    activeConversationId.value = null
    messages.value = []
    await refreshConversations()
  } catch (error) {
    chatError.value = error?.response?.data?.detail || 'تعذر أرشفة المحادثة.'
  }
}

async function saveEngineSettings() {
  savingEngineSettings.value = true
  try {
    const payload = {
      fallback_enabled: Boolean(engineSettings.value.fallback_enabled),
      context_enabled: Boolean(engineSettings.value.context_enabled),
      streaming_enabled: Boolean(engineSettings.value.streaming_enabled),
      temperature: Number(engineSettings.value.temperature),
      timeout_seconds: Number(engineSettings.value.timeout_seconds),
      max_context_tokens: Number(engineSettings.value.max_context_tokens),
      task_routing_policies: engineSettings.value.task_routing_policies || {},
    }
    const saved = await updateAISettings(payload)
    engineSettings.value = { ...engineSettings.value, ...saved }
    settings.value = { ...settings.value, ...saved }
    providerMessage.value = { severity: 'success', text: 'تم حفظ سياسات محرك AI.' }
  } catch (error) {
    providerMessage.value = {
      severity: 'error',
      text: error?.response?.data?.detail || 'تعذر حفظ سياسات المحرك.',
    }
  } finally {
    savingEngineSettings.value = false
  }
}

async function saveTaskPolicy() {
  savingTaskPolicy.value = true
  try {
    const policies = { ...(engineSettings.value.task_routing_policies || {}) }
    const current = { ...(policies[selectedTaskType.value] || {}) }
    const modelOverrides = { ...(current.model_overrides || {}) }
    if (taskPreferredModel.value.trim())
      modelOverrides[taskPrimaryProvider.value] = taskPreferredModel.value.trim()
    else delete modelOverrides[taskPrimaryProvider.value]
    policies[selectedTaskType.value] = {
      ...current,
      enabled: Boolean(taskFallbackEnabled.value),
      primary_provider: taskPrimaryProvider.value,
      fallback_providers: taskFallbackProviders.value.filter(
        (name) => name !== taskPrimaryProvider.value,
      ),
      allowed_providers: [taskPrimaryProvider.value, ...taskFallbackProviders.value].filter(
        (name, index, list) => list.indexOf(name) === index,
      ),
      model_overrides: modelOverrides,
    }
    const saved = await updateAISettings({ task_routing_policies: policies })
    engineSettings.value = { ...engineSettings.value, ...saved }
    settings.value = { ...settings.value, ...saved }
    providerMessage.value = {
      severity: 'success',
      text: `تم حفظ توجيه مهمة ${selectedTaskType.value}.`,
    }
  } catch (error) {
    providerMessage.value = {
      severity: 'error',
      text:
        error?.response?.data?.task_routing_policies?.[0] ||
        error?.response?.data?.detail ||
        'تعذر حفظ سياسة المهمة.',
    }
  } finally {
    savingTaskPolicy.value = false
  }
}

async function send() {
  if (!prompt.value.trim() || sending.value) return
  sending.value = true
  chatError.value = ''
  const question = prompt.value.trim()
  const userMessageId = `user-${Date.now()}`
  const assistantMessage = {
    id: `assistant-${Date.now()}`,
    role: 'assistant',
    content: '',
    provider: selectedProvider.value,
    model: selectedModel.value,
  }
  messages.value.push({ id: userMessageId, role: 'user', content: question }, assistantMessage)
  prompt.value = ''
  streamController.value = new AbortController()
  try {
    const options = {
      message: question,
      conversation_id: activeConversationId.value,
      provider: selectedProvider.value,
      model: selectedModel.value,
      useTaskRouting: useTaskRouting.value,
      taskType: 'chat',
      timeoutSeconds: engineSettings.value.timeout_seconds,
      idempotencyKey:
        window.crypto?.randomUUID?.() || `ai-${Date.now()}-${Math.random().toString(36).slice(2)}`,
      signal: streamController.value.signal,
    }
    const result = engineSettings.value.streaming_enabled
      ? await streamMessage({
          ...options,
          signal: streamController.value.signal,
          onChunk: (chunk) => {
            assistantMessage.content += chunk
          },
        })
      : await sendMessage(options)
    activeConversationId.value = result.conversation_id || activeConversationId.value
    assistantMessage.content = result.message?.content || assistantMessage.content || 'لم يصل رد.'
    assistantMessage.provider =
      result.message?.provider || result.provider || assistantMessage.provider
    assistantMessage.model = result.message?.model || result.model || assistantMessage.model
    await refreshConversations()
  } catch (error) {
    if (error?.name === 'AbortError' || error?.code === 'ERR_CANCELED') {
      chatError.value = 'تم إيقاف التوليد بناءً على طلبك.'
      if (!assistantMessage.content) assistantMessage.content = 'تم إيقاف الاستجابة قبل اكتمالها.'
    } else {
      chatError.value =
        error?.response?.data?.error ||
        error?.message ||
        'تعذر الاتصال بمزود الذكاء الاصطناعي. راجع إعدادات المزودين.'
      if (!assistantMessage.content)
        messages.value = messages.value.filter((item) => item.id !== assistantMessage.id)
    }
  } finally {
    streamController.value = null
    sending.value = false
  }
}

function cancelGeneration() {
  streamController.value?.abort()
}

async function generate() {
  if (!planPrompt.value.trim()) return
  generating.value = true
  planError.value = ''
  plan.value = null
  try {
    const result = await previewLearningPlan({
      message: planPrompt.value,
      provider: settings.value.preferred_provider,
      model: settings.value.preferred_model,
    })
    plan.value = result.plan
  } catch (error) {
    planError.value = error?.response?.data?.error || 'تعذر إنشاء المعاينة.'
  } finally {
    generating.value = false
  }
}

async function poll(taskId) {
  for (let index = 0; index < 30; index += 1) {
    await new Promise((resolve) => setTimeout(resolve, 2000))
    taskStatus.value = await getTaskStatus(taskId)
    if (['completed', 'success', 'failed', 'failure'].includes(taskStatus.value.status)) {
      if (taskStatus.value.status === 'success' && taskStatus.value.result)
        plan.value = taskStatus.value.result.plan || taskStatus.value.result
      if (['failed', 'failure'].includes(taskStatus.value.status))
        planError.value = taskStatus.value.error || 'فشلت مهمة توليد خطة التعلم.'
      break
    }
  }
}

async function generateAsync() {
  if (!planPrompt.value.trim()) return
  asyncGenerating.value = true
  planError.value = ''
  taskStatus.value = null
  try {
    const task = await startLearningPlanAsync({
      message: planPrompt.value,
      provider: settings.value.preferred_provider,
      model: settings.value.preferred_model,
    })
    taskStatus.value = task
    await poll(task.task_id)
  } catch (error) {
    planError.value =
      error?.response?.data?.detail ||
      error?.response?.data?.error ||
      error?.message ||
      'تعذر بدء مهمة التعلم.'
  } finally {
    asyncGenerating.value = false
  }
}

async function approve() {
  if (!plan.value) return
  approving.value = true
  try {
    await approveLearningPlan(plan.value)
    planError.value = ''
  } catch (error) {
    planError.value = error?.response?.data?.error || 'تعذر اعتماد خطة التعلم.'
  } finally {
    approving.value = false
  }
}

watch(selectedProvider, (provider) => syncProviderConfiguration(provider))
watch(selectedTaskType, (taskType) => loadTaskPolicy(taskType))

onMounted(load)
</script>

<style lang="scss" src="@/assets/scss/AI/AIControl.scss"></style>
