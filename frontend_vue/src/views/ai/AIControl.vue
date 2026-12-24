<template>
  <main class="ai-control-page p-4 md:p-6 space-y-6" :dir="direction">
    <ControlHeader
      :provider-label="providerLabel(settings.preferred_provider || 'ollama')"
      :fallback-enabled="engineSettings.fallback_enabled"
      :streaming-enabled="engineSettings.streaming_enabled"
    />

    <section class="provider-grid grid grid-cols-1 xl:grid-cols-12 gap-5">
      <ProviderFormCard
        v-model:selected-provider="selectedProvider"
        v-model:selected-model="selectedModel"
        v-model:priority="priority"
        v-model:base-url="baseUrl"
        v-model:api-key="apiKey"
        v-model:provider-enabled="providerEnabled"
        :provider-options="providerOptions"
        :model-options="modelOptions"
        :has-credential="credentialStatus"
        :errors="errors"
        :loading-models="loadingModels"
        :saving-credential="savingCredential"
        :saving-settings="savingSettings"
        :testing-provider="testingProvider"
        @reload-models="loadModels"
        @save-credential="saveProviderCredential"
        @save-settings="saveProviderSettings"
        @test-provider="testProvider"
      />

      <ProviderStatusCard
        :provider-rows="providerRows"
        :credentials="credentials"
        :selected-provider="selectedProvider"
        :provider-test-results="providerTestResults"
        :provider-label="providerLabel"
        @select-provider="selectedProvider = $event"
        @remove-credential="removeCredential"
      />
    </section>

    <section class="engine-settings-grid grid grid-cols-1 xl:grid-cols-2 gap-5">
      <EnginePoliciesCard
        :engine-settings="engineSettings"
        :saving="savingEngineSettings"
        @save="saveEngineSettings"
      />

      <TaskRoutingCard
        v-model:selected-task-type="selectedTaskType"
        v-model:task-fallback-enabled="taskFallbackEnabled"
        v-model:task-primary-provider="taskPrimaryProvider"
        v-model:task-fallback-providers="taskFallbackProviders"
        v-model:task-preferred-model="taskPreferredModel"
        :task-type-options="taskTypeOptions"
        :provider-options="providerOptions"
        :saving="savingTaskPolicy"
        @save="saveTaskPolicy"
      />
    </section>

    <section class="ai-workspace-grid grid grid-cols-1 xl:grid-cols-12 gap-5">
      <TestBenchChatCard
        v-model:active-conversation-id="activeConversationId"
        v-model:use-task-routing="useTaskRouting"
        v-model:prompt="prompt"
        :conversation-options="conversationOptions"
        :messages="messages"
        :sending="sending"
        @select-conversation="selectConversation"
        @new-conversation="startNewConversation"
        @archive-conversation="archiveConversation"
        @send="send"
        @cancel="cancelGeneration"
      />

      <LearningPlanCard
        v-model:plan-prompt="planPrompt"
        :plan="plan"
        :generating="generating"
        :async-generating="asyncGenerating"
        :approving="approving"
        @generate="generate"
        @generate-async="generateAsync"
        @approve="approve"
      />
    </section>

    <section class="ai-operations-embedded pt-2">
      <div class="operations-heading mb-4">
        <div class="flex items-center gap-2 mb-1">
          <i class="pi pi-chart-line text-primary-600 dark:text-primary-400" />
          <span
            class="eyebrow text-xs font-bold tracking-widest text-primary-600 dark:text-primary-400 uppercase"
          >
            OBSERVABILITY & GOVERNANCE
          </span>
        </div>
        <h2 class="text-xl font-bold m-0 text-surface-900 dark:text-surface-0">
          مراقبة وتشغيل محرك AI
        </h2>
        <p class="text-sm text-surface-500 m-0">
          الاستهلاك والتكلفة والتنفيذات والميزانيات وسير العمل والتدقيق والتشخيص.
        </p>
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
import AIOperationsView from '@/components/ai/control/AIOperationsView.vue'
import ControlHeader from '@/components/ai/control/ControlHeader.vue'
import ProviderFormCard from '@/components/ai/control/ProviderFormCard.vue'
import ProviderStatusCard from '@/components/ai/control/ProviderStatusCard.vue'
import EnginePoliciesCard from '@/components/ai/control/EnginePoliciesCard.vue'
import TaskRoutingCard from '@/components/ai/control/TaskRoutingCard.vue'
import TestBenchChatCard from '@/components/ai/control/TestBenchChatCard.vue'
import LearningPlanCard from '@/components/ai/control/LearningPlanCard.vue'
import { toastNotify } from '@/services/Shared/toastService'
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
import { resolveConversationModel, resolveProviderModel } from '@/services/AI/aiModelSelection'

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
const conversationSelection = ref(null)
let modelDiscoveryRequest = 0
const useTaskRouting = ref(true)

const credentials = ref([])
const providerRows = ref([])
const modelOptions = ref([])
const messages = ref([])
const prompt = ref('')
const planPrompt = ref('')
const plan = ref(null)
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

const credentialStatus = computed(() =>
  credentials.value.some((item) => item.provider === selectedProvider.value && item.has_api_key),
)

function syncProviderConfiguration(provider = selectedProvider.value) {
  const saved = credentials.value.find((item) => item.provider === provider)
  baseUrl.value = saved?.base_url || ''
  model.value = saved?.model || ''
  priority.value = saved?.priority ?? 100
  providerEnabled.value = saved?.enabled !== false

  selectedModel.value = resolveProviderModel({
    provider,
    preferredProvider: settings.value.preferred_provider,
    preferredModel: settings.value.preferred_model,
    credentialModel: saved?.model,
  })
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
    toastNotify.error(
      'تعذر التحميل',
      error?.response?.data?.detail || 'تعذر تحميل إعدادات الذكاء الاصطناعي.',
    )
  }
}

const saveProviderCredential = handleSubmit(async (values) => {
  savingCredential.value = true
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
    if (selectedProvider.value === settings.value.preferred_provider) {
      settings.value = await updateAISettings({ preferred_model: selectedModel.value })
    }
    apiKey.value = ''
    await refreshProviderData()
    toastNotify.success(
      'تم الحفظ',
      `تم حفظ إعدادات ${providerLabel(selectedProvider.value)} بشكل آمن.`,
    )
  } catch (error) {
    toastNotify.error('فشل الحفظ', error?.response?.data?.detail || 'تعذر حفظ المفتاح.')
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
    toastNotify.success('تم الحذف', `تم حذف بيانات ${providerLabel(provider)}.`)
  } catch {
    toastNotify.error('فشل الحذف', 'تعذر حذف بيانات المزود.')
  }
}

async function saveProviderSettings() {
  savingSettings.value = true
  try {
    settings.value = await updateAISettings({
      preferred_provider: selectedProvider.value,
      preferred_model: selectedModel.value,
    })
    toastNotify.success('تم التحديث', 'تم تحديث المزود الافتراضي.')
    await refreshProviderData()
  } catch (error) {
    toastNotify.error('فشل التحديث', error?.response?.data?.detail || 'تعذر تحديث الإعدادات.')
  } finally {
    savingSettings.value = false
  }
}

async function testProvider() {
  testingProvider.value = true
  try {
    const result = await testProviderConnection(selectedProvider.value, selectedModel.value)
    const ok = Boolean(result.connected && result.generation_verified !== false)
    providerTestResults.value = {
      ...providerTestResults.value,
      [selectedProvider.value]: ok,
    }
    const msg = ok
      ? `تم التحقق من الاتصال والتوليد باستخدام ${result.model || selectedModel.value || selectedProvider.value}.`
      : result.error || 'فشل الاتصال أو اختبار التوليد.'
    if (ok) toastNotify.success('نجاح الاختبار', msg)
    else toastNotify.error('فشل الاختبار', msg)
    if (result.connected) await loadModels(true)
    await refreshProviderData()
  } catch (error) {
    providerTestResults.value = { ...providerTestResults.value, [selectedProvider.value]: false }
    const failure = error?.response?.data || {}
    const diagnostic =
      failure.error_code === 'authentication'
        ? 'المزود رفض مفتاح API. راجع المفتاح والصلاحيات، ثم احفظ مفتاحًا صحيحًا وأعد الاختبار.'
        : failure.error_code === 'quota_exhausted'
          ? 'تم استنفاد حصة المزود أو حد الفوترة. راجع خطة الحساب والفوترة.'
          : failure.error_code === 'rate_limit'
            ? 'المزود فرض حدًا مؤقتًا للطلبات. انتظر قليلًا ثم أعد المحاولة.'
            : failure.error_code === 'timeout'
              ? 'انتهت مهلة الاتصال بالمزود. تحقق من تشغيل الخدمة أو جرّب مهلة أطول.'
              : failure.error
    toastNotify.error('فشل الاتصال', diagnostic || error?.message || 'فشل اختبار الاتصال.')
  } finally {
    testingProvider.value = false
  }
}

async function loadModels(force = false) {
  const provider = selectedProvider.value
  const requestId = ++modelDiscoveryRequest
  loadingModels.value = true
  try {
    const result = await getProviderModels(provider, force)
    if (requestId !== modelDiscoveryRequest || provider !== selectedProvider.value) return
    modelOptions.value = (result.models || []).map((item) => ({
      label: item.name || item.id,
      value: item.id,
    }))
    if (force) toastNotify.info('تحديث النماذج', `تم تحديث قائمة نماذج ${providerLabel(provider)}.`)
  } catch (error) {
    if (requestId !== modelDiscoveryRequest || provider !== selectedProvider.value) return
    toastNotify.warn(
      'تنبيه النماذج',
      error?.response?.data?.error || 'تعذر تحميل قائمة النماذج؛ يمكنك كتابة اسم الموديل يدويًا.',
    )
  } finally {
    if (requestId === modelDiscoveryRequest) loadingModels.value = false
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
    conversationSelection.value = resolveConversationModel(
      conversation,
      selectedProvider.value,
      selectedModel.value,
    )
    messages.value = conversation.messages || []
    await refreshConversations()
    toastNotify.success('محادثة جديدة', 'تم إنشاء محادثة جديدة بنجاح.')
  } catch (error) {
    toastNotify.error('تعذر الإنشاء', error?.response?.data?.detail || 'تعذر إنشاء محادثة جديدة.')
  }
}

async function selectConversation() {
  if (!activeConversationId.value) {
    conversationSelection.value = null
    messages.value = []
    return
  }
  try {
    const conversation = await getAIConversation(activeConversationId.value)
    conversationSelection.value = resolveConversationModel(conversation, selectedProvider.value, '')
    messages.value = conversation.messages || []
  } catch (error) {
    toastNotify.error('تعذر التحميل', error?.response?.data?.detail || 'تعذر تحميل المحادثة.')
  }
}

async function archiveConversation() {
  if (!activeConversationId.value || !window.confirm('هل تريد أرشفة المحادثة الحالية؟')) return
  try {
    await setAIConversationAction(activeConversationId.value, 'archive')
    activeConversationId.value = null
    conversationSelection.value = null
    messages.value = []
    await refreshConversations()
    toastNotify.success('تمت الأرشفة', 'تمت أرشفة المحادثة الحالية.')
  } catch (error) {
    toastNotify.error('فشلت الأرشفة', error?.response?.data?.detail || 'تعذر أرشفة المحادثة.')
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
    toastNotify.success('تم الحفظ', 'تم حفظ سياسات محرك AI.')
  } catch (error) {
    toastNotify.error('فشل الحفظ', error?.response?.data?.detail || 'تعذر حفظ سياسات المحرك.')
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
    toastNotify.success('تم الحفظ', `تم حفظ توجيه مهمة ${selectedTaskType.value}.`)
  } catch (error) {
    toastNotify.error(
      'فشل الحفظ',
      error?.response?.data?.task_routing_policies?.[0] ||
        error?.response?.data?.detail ||
        'تعذر حفظ سياسة المهمة.',
    )
  } finally {
    savingTaskPolicy.value = false
  }
}

async function send() {
  if (!prompt.value.trim() || sending.value) return
  sending.value = true
  const question = prompt.value.trim()
  const userMessageId = `user-${Date.now()}`
  // The current controls are the user's active choice. A conversation's stored
  // provider/model is historical metadata and must never override a new selection.
  const requestProvider = selectedProvider.value
  const requestModel = selectedModel.value
  const assistantMessage = {
    id: `assistant-${Date.now()}`,
    role: 'assistant',
    content: '',
    provider: requestProvider,
    model: requestModel,
  }
  messages.value.push({ id: userMessageId, role: 'user', content: question }, assistantMessage)
  prompt.value = ''
  streamController.value = new AbortController()
  try {
    const options = {
      message: question,
      conversation_id: activeConversationId.value,
      provider: requestProvider,
      model: requestModel,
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
    const savedConversation = conversations.value.find(
      (item) => item.id === activeConversationId.value,
    )
    if (savedConversation) {
      conversationSelection.value = resolveConversationModel(
        savedConversation,
        requestProvider,
        requestModel,
      )
    }
  } catch (error) {
    if (error?.name === 'AbortError' || error?.code === 'ERR_CANCELED') {
      toastNotify.info('تم الإيقاف', 'تم إيقاف التوليد بناءً على طلبك.')
      if (!assistantMessage.content) assistantMessage.content = 'تم إيقاف الاستجابة قبل اكتمالها.'
    } else {
      toastNotify.error(
        'فشل الإرسال',
        error?.response?.data?.error ||
          error?.message ||
          'تعذر الاتصال بمزود الذكاء الاصطناعي. راجع إعدادات المزودين.',
      )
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
  plan.value = null
  try {
    const result = await previewLearningPlan({
      message: planPrompt.value,
      provider: selectedProvider.value,
      model: selectedModel.value,
    })
    plan.value = result.plan
    toastNotify.success('تمت المعاينة', 'تم إنشاء معاينة خطة التعلم.')
  } catch (error) {
    toastNotify.error('فشل الإنشاء', error?.response?.data?.error || 'تعذر إنشاء المعاينة.')
  } finally {
    generating.value = false
  }
}

async function poll(taskId) {
  for (let index = 0; index < 30; index += 1) {
    await new Promise((resolve) => setTimeout(resolve, 2000))
    const status = await getTaskStatus(taskId)
    if (['completed', 'success', 'failed', 'failure'].includes(status.status)) {
      if (status.status === 'success' && status.result) {
        plan.value = status.result.plan || status.result
        toastNotify.success('اكتملت الخطة', 'تم توليد خطة التعلم في الخلفية.')
      }
      if (['failed', 'failure'].includes(status.status)) {
        toastNotify.error('فشلت المهمة', status.error || 'فشلت مهمة توليد خطة التعلم.')
      }
      break
    }
  }
}

async function generateAsync() {
  if (!planPrompt.value.trim()) return
  asyncGenerating.value = true
  try {
    const task = await startLearningPlanAsync({
      message: planPrompt.value,
      provider: selectedProvider.value,
      model: selectedModel.value,
    })
    toastNotify.info('بدأت المهمة', 'جاري توليد خطة التعلم في الخلفية...')
    await poll(task.task_id)
  } catch (error) {
    toastNotify.error(
      'تعذر البدء',
      error?.response?.data?.detail ||
        error?.response?.data?.error ||
        error?.message ||
        'تعذر بدء مهمة التعلم.',
    )
  } finally {
    asyncGenerating.value = false
  }
}

async function approve() {
  if (!plan.value) return
  approving.value = true
  try {
    await approveLearningPlan(plan.value)
    toastNotify.success('تم الاعتماد', 'تم اعتماد خطة التعلم وإنشاؤها بنجاح.')
  } catch (error) {
    toastNotify.error('فشل الاعتماد', error?.response?.data?.error || 'تعذر اعتماد خطة التعلم.')
  } finally {
    approving.value = false
  }
}

watch(selectedProvider, (provider) => {
  conversationSelection.value = null
  modelOptions.value = []
  syncProviderConfiguration(provider)
  loadModels()
})
watch(selectedTaskType, (taskType) => loadTaskPolicy(taskType))

onMounted(load)
</script>

<style lang="scss" src="@/assets/scss/AI/AIControl.scss"></style>
