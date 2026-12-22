<template>
  <div
    class="ai-chat-page flex h-screen w-full overflow-hidden bg-surface-50 dark:bg-surface-950 text-surface-900 dark:text-surface-0"
    :dir="direction"
  >
    <ChatSidebar
      :direction="direction"
      :collapsed="sidebarCollapsed"
      :conversations="conversations"
      :active-conversation-id="activeConversationId"
      :last-archived-conversation="lastArchivedConversation"
      :loading="loadingConversations"
      :backend-available="backendAvailable"
      @toggle-collapse="sidebarCollapsed = !sidebarCollapsed"
      @new-conversation="startNewConversation"
      @refresh-conversations="loadConversations"
      @select-conversation="selectConversation"
      @archive-conversation="archiveConversation"
      @delete-conversation="deleteConversation"
      @restore-archived="restoreLastArchived"
      @help="showHelp"
    />

    <main class="flex-1 flex flex-col min-w-0 h-full">
      <ChatHeader
        :title="activeConversationTitle"
        :provider-label="providerLabel(settings.preferred_provider)"
        :model="settings.preferred_model"
        :has-active-conversation="Boolean(activeConversationId)"
        @inspect-context="inspectContext"
        @open-settings="settingsOpen = true"
        @help="showHelp"
      />

      <ChatMessageList
        ref="messageListRef"
        :messages="messages"
        :sending="sending"
        :format-time="formatTime"
        @use-suggestion="draft = $event"
        @copy-message="copyMessage"
        @help="showHelp"
      />

      <ChatComposer
        v-model:draft="draft"
        v-model:useTaskRouting="useTaskRouting"
        v-model:provider="settings.preferred_provider"
        v-model:model="settings.preferred_model"
        :provider-options="providerOptions"
        :model-options="modelSelectOptions"
        :models-loading="modelsLoading"
        :saving-settings="savingSettings"
        :sending="sending"
        @provider-change="onProviderChange"
        @save-settings="saveSettings"
        @cancel-stream="cancelStream"
        @send="sendMessage"
        @open-settings="settingsOpen = true"
        @help="showHelp"
      />
    </main>

    <ChatContextDialog
      v-model:visible="contextDialog"
      :direction="direction"
      :loading="contextLoading"
      :context="conversationContext"
    />

    <ChatSettingsDialog
      v-model:visible="settingsOpen"
      :direction="direction"
      :tabs="settingsTabs"
      :settings="settings"
      :provider-options="providerOptions"
      :model-options="modelSelectOptions"
      :prompt-options="promptSelectOptions"
      :models-loading="modelsLoading"
      :saving-settings="savingSettings"
      :credentials="credentials"
      :credential-form="credentialForm"
      :credentials-busy="credentialsBusy"
      :prompt-profiles="promptProfiles"
      :prompt-form="promptForm"
      :prompts-busy="promptsBusy"
      :backend-available="backendAvailable"
      :provider-label="providerLabel"
      @provider-change="onProviderChange"
      @reload-models="loadModels"
      @test-provider="testProvider"
      @save-settings="saveSettings"
      @save-credential="saveCredentialAction"
      @remove-credential="removeCredential"
      @edit-prompt="editPrompt"
      @save-prompt="savePrompt"
      @delete-prompt="deletePrompt"
      @reset-prompt="resetPromptForm"
      @refresh-all="refreshAll"
      @help="showHelp"
    />

    <ChatHelpDialog
      v-model:visible="helpDialog.open"
      :direction="direction"
      :title="helpDialog.title"
      :body="helpDialog.body"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import aiControl from '@/services/AI/aiControl'
import { sendMessage as sendNonStreamingMessage, streamMessage } from '@/services/AI/Ai'
import { toastNotify } from '@/services/Shared/toastService'

import ChatSidebar from '@/components/ai/chat/ChatSidebar.vue'
import ChatHeader from '@/components/ai/chat/ChatHeader.vue'
import ChatMessageList from '@/components/ai/chat/ChatMessageList.vue'
import ChatComposer from '@/components/ai/chat/ChatComposer.vue'
import ChatContextDialog from '@/components/ai/chat/ChatContextDialog.vue'
import ChatSettingsDialog from '@/components/ai/chat/ChatSettingsDialog.vue'
import ChatHelpDialog from '@/components/ai/chat/ChatHelpDialog.vue'

const { locale } = useI18n()
const direction = computed(() => (locale.value === 'ar' ? 'rtl' : 'ltr'))

const providerOptions = [
  { label: 'Ollama (محلي)', value: 'ollama' },
  { label: 'OpenAI', value: 'openai' },
  { label: 'Google Gemini', value: 'gemini' },
  { label: 'DeepSeek', value: 'deepseek' },
  { label: 'OpenRouter', value: 'openrouter' },
]

const settingsTabs = [
  { id: 'general', label: 'عام', icon: 'pi pi-sliders-h' },
  { id: 'credentials', label: 'المزودات', icon: 'pi pi-key' },
  { id: 'prompts', label: 'قوالب Prompts', icon: 'pi pi-file-edit' },
  { id: 'status', label: 'الاتصال', icon: 'pi pi-server' },
]

const helpCopy = {
  newConversation: [
    'محادثة جديدة',
    'ينشئ مساحة محادثة جديدة. عند إرسال أول رسالة، يقوم Backend بإنشاء سجل المحادثة وربط الرسائل بحسابك.',
  ],
  history: [
    'سجل المحادثات',
    'يعرض المحادثات النشطة المحفوظة على الخادم. يمكنك فتح محادثة لاستكمالها أو أرشفتها.',
  ],
  backendStatus: [
    'حالة Backend',
    'هذه الحالة تعكس نجاح تحميل إعدادات AI من API، ولا تعني أن كل مزود خارجي يعمل.',
  ],
  settings: [
    'إعدادات AI Core',
    'تتيح إدارة إعدادات AISettings، وبيانات اعتماد المزود، وقوالب التعليمات من نقاط API الموجودة.',
  ],
  providerSettings: [
    'إدارة المزودات والقوالب',
    'من هنا تختار المزود الافتراضي، تحفظ مفتاح API بأمان على الخادم، وتدير Prompt Profiles.',
  ],
  provider: [
    'مزود الذكاء الاصطناعي',
    'الخدمة التي تنفذ الطلب: Ollama محلي، OpenAI، Gemini، DeepSeek أو OpenRouter.',
  ],
  model: ['النموذج', 'اسم النموذج الذي سيُطلب من المزود.'],
  generalSettings: ['إعدادات التشغيل', 'تحديث إعدادات AISettings عبر PATCH إلى /ai/settings/.'],
  context: ['استخدام سياق التطبيق', 'تضمين سياق المستخدم المتاح وفق سياسة Backend.'],
  maxContextTokens: ['حد سياق التوكنز', 'قيمة حد السياق المخزنة في AISettings.'],
  credentials: ['بيانات اعتماد المزودين', 'يُرسل المفتاح إلى الخادم ولا يُعاد عرضه.'],
  prompts: ['قوالب التعليمات', 'إدارة Prompt Profiles وتعيين قالب افتراضي.'],
  systemPrompt: ['System Prompt', 'تعليمات تحدد الدور والأسلوب المطلوب من النموذج.'],
  assistantMessage: ['رسالة المساعد', 'الاستجابة المحفوظة من Backend.'],
  taskRouting: [
    'التوجيه حسب سياسة المهمة',
    'السماح لـ Backend بتطبيق سياسة المهمة المحفوظة أو الاعتماد على اختيارك الصريح.',
  ],
}

const sidebarCollapsed = ref(false)
const settingsOpen = ref(false)
const contextDialog = ref(false)
const contextLoading = ref(false)
const conversationContext = ref(null)
const conversations = ref([])
const activeConversationId = ref(null)
const lastArchivedConversation = ref(null)
const messages = ref([])
const draft = ref('')
const useTaskRouting = ref(true)
const sending = ref(false)
const streamController = ref(null)
const retryDraft = ref('')
const retryIdempotencyKey = ref('')
const loadingConversations = ref(false)
const savingSettings = ref(false)
const modelsLoading = ref(false)
const credentialsBusy = ref(false)
const promptsBusy = ref(false)
const backendAvailable = ref(false)
const messageListRef = ref(null)
const availableModels = ref([])
const credentials = ref([])
const promptProfiles = ref([])

const settings = reactive({
  preferred_provider: 'ollama',
  preferred_model: '',
  default_prompt_profile: null,
  context_enabled: true,
  max_context_tokens: 6000,
  streaming_enabled: true,
  fallback_enabled: true,
  temperature: 0.7,
  timeout_seconds: 35,
})

const credentialForm = reactive({ provider: 'openai', api_key: '' })
const promptForm = reactive({
  id: null,
  name: '',
  system_prompt: '',
  context_instructions: '',
  temperature: null,
  max_tokens: null,
  is_default: false,
})
const helpDialog = reactive({ open: false, title: '', body: '' })

const modelSelectOptions = computed(() => [
  { label: 'استخدم الافتراضي', value: '' },
  ...availableModels.value,
])

const promptSelectOptions = computed(() => [
  { label: 'بدون قالب افتراضي', value: null },
  ...promptProfiles.value.map((p) => ({ label: p.name, value: p.id })),
])

const activeConversationTitle = computed(() => {
  const active = conversations.value.find((item) => item.id === activeConversationId.value)
  return active?.title || 'محادثة جديدة'
})

function showHelp(key) {
  const [title, body] = helpCopy[key] || ['شرح الخاصية', 'هذه الخاصية مرتبطة بعناصر واجهة AI Core.']
  helpDialog.title = title
  helpDialog.body = body
  helpDialog.open = true
}

function providerLabel(provider) {
  return (
    {
      ollama: 'Ollama',
      openai: 'OpenAI',
      openrouter: 'OpenRouter',
      gemini: 'Google Gemini',
      deepseek: 'DeepSeek',
    }[provider] ||
    provider ||
    'غير محدد'
  )
}

function normalizeList(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  if (Array.isArray(data?.models)) return data.models
  return []
}

function normalizeModel(item) {
  if (typeof item === 'string') return { value: item, label: item }
  const value = item?.id || item?.name || item?.model || item?.value
  return value ? { value, label: item.label || value } : null
}

function formatTime(value) {
  const date = new Date(value)
  return Number.isNaN(date.getTime())
    ? ''
    : date.toLocaleString('ar-EG', { dateStyle: 'short', timeStyle: 'short' })
}

function getErrorMessage(error, fallback) {
  const data = error?.response?.data
  if (typeof data?.detail === 'string') return data.detail
  if (typeof data?.error === 'string') return data.error
  if (typeof data === 'string' && data.trim()) return data
  return error?.message || fallback
}

async function scrollToBottom() {
  await nextTick()
  messageListRef.value?.scrollToBottom?.()
}

async function copyMessage(content) {
  try {
    await navigator.clipboard.writeText(content)
    toastNotify.success('تم النسخ', 'تم نسخ رد المساعد إلى الحافظة.')
  } catch {
    toastNotify.error('تعذر النسخ', 'لم نتمكن من نسخ النص.')
  }
}

async function loadSettings() {
  const data = await aiControl.getAISettings()
  Object.assign(settings, data || {})
  backendAvailable.value = true
}

async function loadConversations() {
  loadingConversations.value = true
  try {
    conversations.value = await aiControl.listAIConversations()
    backendAvailable.value = true
  } catch (error) {
    backendAvailable.value = false
    toastNotify.error('المحادثات', getErrorMessage(error, 'تعذر تحميل المحادثات.'))
  } finally {
    loadingConversations.value = false
  }
}

async function loadCredentials() {
  try {
    credentials.value = await aiControl.getCredentials()
  } catch (error) {
    toastNotify.error('بيانات الاعتماد', getErrorMessage(error, 'تعذر تحميل بيانات الاعتماد.'))
  }
}

async function loadPrompts() {
  try {
    promptProfiles.value = await aiControl.listPromptProfiles()
  } catch (error) {
    toastNotify.error('قوالب Prompts', getErrorMessage(error, 'تعذر تحميل القوالب.'))
  }
}

async function loadModels() {
  modelsLoading.value = true
  try {
    const data = await aiControl.getProviderModels(settings.preferred_provider)
    availableModels.value = normalizeList(data).map(normalizeModel).filter(Boolean)
    if (data?.success === false) throw new Error(data.error || 'فشل جلب النماذج.')
    if (!availableModels.value.length) {
      toastNotify.warn(
        'النماذج',
        'لم يرجع المزود قائمة نماذج. يمكنك كتابة اسم النموذج الافتراضي في إعدادات Backend.',
      )
    }
  } catch (error) {
    availableModels.value = []
    toastNotify.error('النماذج', getErrorMessage(error, 'تعذر تحميل النماذج لهذا المزود.'))
  } finally {
    modelsLoading.value = false
  }
}

async function testProvider() {
  modelsLoading.value = true
  try {
    const result = await aiControl.testProviderConnection(settings.preferred_provider)
    if (result?.connected) {
      availableModels.value = normalizeList({ models: result.models })
        .map(normalizeModel)
        .filter(Boolean)
      toastNotify.success(
        'اختبار الاتصال',
        `الاتصال ناجح مع ${providerLabel(settings.preferred_provider)}.`,
      )
    } else {
      throw new Error(result?.error || 'فشل الاتصال بالمزود.')
    }
  } catch (error) {
    toastNotify.error('اختبار الاتصال', getErrorMessage(error, 'فشل اختبار الاتصال بالمزود.'))
  } finally {
    modelsLoading.value = false
  }
}

async function onProviderChange() {
  settings.preferred_model = ''
  await loadModels()
}

async function saveSettings() {
  savingSettings.value = true
  try {
    const payload = {
      preferred_provider: settings.preferred_provider,
      preferred_model: settings.preferred_model,
      context_enabled: Boolean(settings.context_enabled),
      max_context_tokens: Number(settings.max_context_tokens),
      default_prompt_profile: settings.default_prompt_profile || null,
      streaming_enabled: Boolean(settings.streaming_enabled),
      fallback_enabled: Boolean(settings.fallback_enabled),
      temperature: Number(settings.temperature),
      timeout_seconds: Number(settings.timeout_seconds),
    }
    const saved = await aiControl.updateAISettings(payload)
    Object.assign(settings, saved)
    toastNotify.success('الإعدادات', 'تم حفظ إعدادات AI على الخادم.')
  } catch (error) {
    toastNotify.error('الإعدادات', getErrorMessage(error, 'تعذر حفظ الإعدادات.'))
  } finally {
    savingSettings.value = false
  }
}

async function saveCredentialAction() {
  if (!credentialForm.api_key.trim()) return
  credentialsBusy.value = true
  try {
    await aiControl.saveCredential({
      provider: credentialForm.provider,
      api_key: credentialForm.api_key,
    })
    credentialForm.api_key = ''
    await loadCredentials()
    toastNotify.success('بيانات الاعتماد', 'تم إرسال بيانات الاعتماد إلى الخادم وحفظها.')
  } catch (error) {
    toastNotify.error('بيانات الاعتماد', getErrorMessage(error, 'تعذر حفظ بيانات الاعتماد.'))
  } finally {
    credentialsBusy.value = false
  }
}

async function removeCredential(provider) {
  if (!window.confirm(`هل تريد حذف بيانات اعتماد ${providerLabel(provider)}؟`)) return
  credentialsBusy.value = true
  try {
    await aiControl.deleteCredential(provider)
    await loadCredentials()
    toastNotify.success('بيانات الاعتماد', 'تم حذف بيانات الاعتماد.')
  } catch (error) {
    toastNotify.error('بيانات الاعتماد', getErrorMessage(error, 'تعذر حذف بيانات الاعتماد.'))
  } finally {
    credentialsBusy.value = false
  }
}

function resetPromptForm() {
  Object.assign(promptForm, {
    id: null,
    name: '',
    system_prompt: '',
    context_instructions: '',
    temperature: null,
    max_tokens: null,
    is_default: false,
  })
}

function editPrompt(profile) {
  Object.assign(promptForm, {
    id: profile.id,
    name: profile.name || '',
    system_prompt: profile.system_prompt || '',
    context_instructions: profile.context_instructions || '',
    temperature: profile.temperature ?? null,
    max_tokens: profile.max_tokens ?? null,
    is_default: Boolean(profile.is_default),
  })
}

async function savePrompt() {
  promptsBusy.value = true
  try {
    const payload = {
      name: promptForm.name.trim(),
      system_prompt: promptForm.system_prompt,
      context_instructions: promptForm.context_instructions,
      temperature: promptForm.temperature === '' ? null : promptForm.temperature,
      max_tokens: promptForm.max_tokens === '' ? null : promptForm.max_tokens,
      is_default: Boolean(promptForm.is_default),
    }
    const saved = promptForm.id
      ? await aiControl.updatePromptProfile(promptForm.id, payload)
      : await aiControl.createPromptProfile(payload)
    await loadPrompts()
    if (saved?.is_default) {
      settings.default_prompt_profile = saved.id
      await saveSettings()
    }
    resetPromptForm()
    toastNotify.success('قوالب Prompts', 'تم حفظ قالب التعليمات.')
  } catch (error) {
    toastNotify.error('قوالب Prompts', getErrorMessage(error, 'تعذر حفظ القالب.'))
  } finally {
    promptsBusy.value = false
  }
}

async function deletePrompt(id) {
  if (!window.confirm('هل تريد حذف قالب التعليمات هذا؟')) return
  try {
    await aiControl.deletePromptProfile(id)
    if (settings.default_prompt_profile === id) settings.default_prompt_profile = null
    await loadPrompts()
    toastNotify.success('قوالب Prompts', 'تم حذف القالب.')
  } catch (error) {
    toastNotify.error('قوالب Prompts', getErrorMessage(error, 'تعذر حذف القالب.'))
  }
}

async function startNewConversation() {
  activeConversationId.value = null
  messages.value = []
  draft.value = ''
  try {
    const conversation = await aiControl.createAIConversation({
      title: '',
      provider: settings.preferred_provider,
      model: settings.preferred_model || '',
    })
    conversations.value = [
      conversation,
      ...conversations.value.filter((item) => item.id !== conversation.id),
    ]
    activeConversationId.value = conversation.id
    toastNotify.success('محادثة جديدة', 'تم إنشاء محادثة جديدة.')
  } catch (error) {
    toastNotify.warn(
      'المحادثات',
      getErrorMessage(error, 'تعذر إنشاء محادثة جديدة. سيتم المحاولة عند الإرسال.'),
    )
  }
}

async function selectConversation(id) {
  if (sending.value) return
  try {
    const conversation = await aiControl.getAIConversation(id)
    activeConversationId.value = conversation.id
    messages.value = (conversation.messages || []).filter((message) => message.role !== 'system')
    await scrollToBottom()
  } catch (error) {
    toastNotify.error('المحادثات', getErrorMessage(error, 'تعذر فتح المحادثة.'))
  }
}

async function archiveConversation(id) {
  if (!window.confirm('هل تريد أرشفة هذه المحادثة؟')) return
  try {
    const archived = conversations.value.find((item) => item.id === id)
    await aiControl.setAIConversationAction(id, 'archive')
    lastArchivedConversation.value = archived || { id, title: `محادثة #${id}` }
    conversations.value = conversations.value.filter((item) => item.id !== id)
    if (activeConversationId.value === id) {
      activeConversationId.value = null
      messages.value = []
    }
    toastNotify.success('تمت الأرشفة', 'تمت أرشفة المحادثة.')
  } catch (error) {
    toastNotify.error('الأرشفة', getErrorMessage(error, 'تعذرت أرشفة المحادثة.'))
  }
}

async function restoreLastArchived() {
  if (!lastArchivedConversation.value?.id) return
  try {
    const restored = await aiControl.setAIConversationAction(
      lastArchivedConversation.value.id,
      'restore',
    )
    conversations.value = [
      restored,
      ...conversations.value.filter((item) => item.id !== restored.id),
    ]
    lastArchivedConversation.value = null
    toastNotify.success('تمت الاستعادة', 'تمت استعادة المحادثة.')
  } catch (error) {
    toastNotify.error('الاستعادة', getErrorMessage(error, 'تعذرت استعادة المحادثة.'))
  }
}

async function deleteConversation(id) {
  if (!window.confirm('سيتم حذف المحادثة وإخفاؤها من السجل. هل تريد المتابعة؟')) return
  try {
    await aiControl.setAIConversationAction(id, 'delete')
    conversations.value = conversations.value.filter((item) => item.id !== id)
    if (activeConversationId.value === id) {
      activeConversationId.value = null
      messages.value = []
    }
    if (lastArchivedConversation.value?.id === id) lastArchivedConversation.value = null
    toastNotify.success('تم الحذف', 'تم حذف المحادثة.')
  } catch (error) {
    toastNotify.error('الحذف', getErrorMessage(error, 'تعذر حذف المحادثة.'))
  }
}

async function inspectContext() {
  if (!activeConversationId.value) return
  contextDialog.value = true
  contextLoading.value = true
  conversationContext.value = null
  try {
    conversationContext.value = await aiControl.getAIConversationContext(activeConversationId.value)
  } catch (error) {
    toastNotify.error('سياق المحادثة', getErrorMessage(error, 'تعذر فحص سياق المحادثة.'))
  } finally {
    contextLoading.value = false
  }
}

function cancelStream() {
  streamController.value?.abort()
}

async function sendMessage() {
  const content = draft.value.trim()
  if (!content || sending.value) return
  sending.value = true
  draft.value = ''

  const localUserId = `local-user-${Date.now()}`
  const localAssistantId = `local-assistant-${Date.now()}`
  const idempotencyKey =
    retryDraft.value === content && retryIdempotencyKey.value
      ? retryIdempotencyKey.value
      : globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`

  messages.value.push({
    id: localUserId,
    role: 'user',
    content,
    created_at: new Date().toISOString(),
  })
  messages.value.push({
    id: localAssistantId,
    role: 'assistant',
    content: '',
    provider: settings.preferred_provider,
    model: settings.preferred_model,
    streaming: true,
  })
  streamController.value = new AbortController()
  await scrollToBottom()

  try {
    const requestPayload = {
      message: content,
      conversation_id: activeConversationId.value || null,
      provider: settings.preferred_provider,
      model: settings.preferred_model || '',
      useTaskRouting: useTaskRouting.value,
      taskType: 'chat',
      idempotencyKey,
      signal: streamController.value.signal,
    }
    const response = settings.streaming_enabled
      ? await streamMessage({
          ...requestPayload,
          onChunk: (chunk) => {
            const assistantMessage = messages.value.find((item) => item.id === localAssistantId)
            if (assistantMessage) assistantMessage.content += chunk
            scrollToBottom()
          },
        })
      : await sendNonStreamingMessage(requestPayload)

    activeConversationId.value = response.conversation_id || activeConversationId.value
    retryDraft.value = ''
    retryIdempotencyKey.value = ''

    const assistant = messages.value.find((item) => item.id === localAssistantId)
    if (assistant) {
      assistant.id = response.message?.id || localAssistantId
      assistant.content = response.message?.content || assistant.content
      assistant.provider = response.provider || response.message?.provider || assistant.provider
      assistant.model = response.model || response.message?.model || assistant.model
      assistant.streaming = false
      assistant.created_at = new Date().toISOString()
    }

    await loadConversations()
    if (activeConversationId.value) {
      const conversation = await aiControl.getAIConversation(activeConversationId.value)
      messages.value = (conversation.messages || []).filter((item) => item.role !== 'system')
    }
    await scrollToBottom()
  } catch (error) {
    messages.value = messages.value.filter((item) => item.id !== localAssistantId)
    if (error?.name === 'AbortError') {
      toastNotify.info('تم الإيقاف', 'تم إيقاف البث. لم يتم تأكيد اكتمال الرسالة أو حفظها.')
    } else {
      toastNotify.error('فشل الإرسال', getErrorMessage(error, 'تعذر إرسال الرسالة إلى AI Backend.'))
    }
    draft.value = content
    retryDraft.value = content
    const responseStatus = Number(error?.response?.status ?? error?.status ?? 0)
    const terminalServerFailure =
      error?.retryWithNewKey === true ||
      (responseStatus > 0 && error?.code !== 'request_in_progress')
    retryIdempotencyKey.value = terminalServerFailure ? '' : idempotencyKey
  } finally {
    sending.value = false
    streamController.value = null
  }
}

async function refreshAll() {
  try {
    await Promise.all([loadSettings(), loadConversations(), loadCredentials(), loadPrompts()])
    await loadModels()
    toastNotify.success('تحديث', 'تم تحديث البيانات من الخادم.')
  } catch (error) {
    toastNotify.error('تحديث', getErrorMessage(error, 'تعذر تحديث كل البيانات.'))
  }
}

onMounted(async () => {
  try {
    await loadSettings()
  } catch (error) {
    backendAvailable.value = false
    toastNotify.error(
      'الاتصال',
      getErrorMessage(error, 'تعذر تحميل إعدادات AI. تحقق من تسجيل الدخول واتصال Backend.'),
    )
  }
  await Promise.all([loadConversations(), loadCredentials(), loadPrompts()])
  await loadModels()
})
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background-color: rgba(148, 163, 184, 0.35);
  border-radius: 9999px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background-color: rgba(148, 163, 184, 0.6);
}
</style>
