<template>
  <div
    class="ai-chat-page flex h-screen w-full overflow-hidden bg-surface-50 dark:bg-surface-950 text-surface-900 dark:text-surface-0"
    :dir="direction"
  >
    <!-- ==================== Sidebar ==================== -->
    <aside
      class="ai-sidebar flex flex-col border-e border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900 transition-all duration-300 shrink-0"
      :class="sidebarCollapsed ? 'w-18' : 'w-72 md:w-80'"
    >
      <!-- Brand Header -->
      <div
        class="flex items-center justify-between gap-2 p-3 border-b border-surface-200 dark:border-surface-800"
      >
        <div class="flex items-center gap-2.5 overflow-hidden">
          <div
            class="flex items-center justify-center w-9 h-9 rounded-xl bg-primary-600 text-white font-bold text-sm shrink-0 shadow-sm"
          >
            <i class="pi pi-sparkles text-base"></i>
          </div>
          <div v-if="!sidebarCollapsed" class="flex flex-col leading-tight truncate">
            <strong class="text-sm font-bold text-surface-900 dark:text-surface-0">AI Core</strong>
            <small class="text-[11px] text-surface-500 dark:text-surface-400">So_Iam_OS</small>
          </div>
        </div>
        <prime_button
          :icon="
            sidebarCollapsed
              ? 'pi pi-bars'
              : direction === 'rtl'
                ? 'pi pi-angle-right'
                : 'pi pi-angle-left'
          "
          text
          rounded
          severity="secondary"
          size="small"
          v-tooltip.bottom="sidebarCollapsed ? 'فتح القائمة' : 'طي القائمة'"
          :aria-label="sidebarCollapsed ? 'فتح القائمة' : 'طي القائمة'"
          @click="sidebarCollapsed = !sidebarCollapsed"
        />
      </div>

      <!-- New Conversation Action -->
      <div class="p-3">
        <div class="flex items-center gap-1.5">
          <prime_button
            :label="sidebarCollapsed ? undefined : 'محادثة جديدة'"
            icon="pi pi-plus"
            class="w-full"
            size="small"
            v-tooltip.bottom="sidebarCollapsed ? 'محادثة جديدة' : undefined"
            @click="startNewConversation"
          />
          <HelpButton v-if="!sidebarCollapsed" @click="showHelp('newConversation')" />
        </div>
      </div>

      <!-- Conversations List -->
      <div v-if="!sidebarCollapsed" class="flex-1 flex flex-col min-h-0 px-2 pb-2">
        <div class="flex items-center justify-between px-2 py-1.5 mb-1">
          <div class="flex items-center gap-2">
            <span
              class="text-xs font-semibold text-surface-500 dark:text-surface-400 uppercase tracking-wider"
            >
              المحادثات
            </span>
            <prime_badge :value="conversations.length" severity="secondary" />
          </div>
          <HelpButton @click="showHelp('history')" />
        </div>

        <div class="flex-1 overflow-y-auto space-y-1 pr-0.5 custom-scrollbar">
          <div
            v-if="loadingConversations"
            class="flex flex-col items-center justify-center py-8 gap-2 text-surface-500"
          >
            <prime_progress_spinner style="width: 28px; height: 28px" strokeWidth="4" />
            <span class="text-xs">جارٍ تحميل المحادثات…</span>
          </div>

          <div
            v-else-if="!conversations.length"
            class="flex flex-col items-center justify-center py-10 px-4 text-center text-surface-400 dark:text-surface-500"
          >
            <i class="pi pi-comments text-3xl mb-2 opacity-60"></i>
            <span class="text-xs">لا توجد محادثات محفوظة بعد.</span>
          </div>

          <div
            v-for="conversation in conversations"
            :key="conversation.id"
            class="group flex items-center justify-between gap-1 rounded-lg px-2 py-1.5 transition-colors cursor-pointer"
            :class="
              conversation.id === activeConversationId
                ? 'bg-primary-50 dark:bg-primary-950/60 text-primary-700 dark:text-primary-300 border border-primary-200 dark:border-primary-800'
                : 'hover:bg-surface-100 dark:hover:bg-surface-800 text-surface-700 dark:text-surface-300 border border-transparent'
            "
            @click="selectConversation(conversation.id)"
          >
            <div class="flex items-center gap-2 min-w-0 flex-1">
              <i
                class="pi text-xs shrink-0"
                :class="
                  conversation.id === activeConversationId
                    ? 'pi-comment text-primary-600 dark:text-primary-400'
                    : 'pi-comments text-surface-400'
                "
              ></i>
              <span class="text-xs font-medium truncate">
                {{ conversation.title || `محادثة #${conversation.id}` }}
              </span>
            </div>
            <div
              class="flex items-center gap-0.5 opacity-0 group-hover:opacity-100 transition-opacity shrink-0"
              @click.stop
            >
              <prime_button
                icon="pi pi-inbox"
                text
                rounded
                severity="secondary"
                size="small"
                class="!w-6 !h-6"
                v-tooltip.top="'أرشفة المحادثة'"
                aria-label="أرشفة المحادثة"
                @click="archiveConversation(conversation.id)"
              />
              <prime_button
                icon="pi pi-trash"
                text
                rounded
                severity="danger"
                size="small"
                class="!w-6 !h-6"
                v-tooltip.top="'حذف المحادثة'"
                aria-label="حذف المحادثة"
                @click="deleteConversation(conversation.id)"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- Collapsed spacer -->
      <div v-else class="flex-1"></div>

      <!-- Sidebar Footer / Backend Status -->
      <div
        class="p-3 border-t border-surface-200 dark:border-surface-800 bg-surface-50/50 dark:bg-surface-900/80"
      >
        <div
          class="flex items-center gap-2"
          :class="sidebarCollapsed ? 'justify-center' : 'justify-between'"
        >
          <div class="flex items-center gap-2 min-w-0">
            <span
              class="w-2.5 h-2.5 rounded-full shrink-0"
              :class="
                backendAvailable
                  ? 'bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.6)]'
                  : 'bg-rose-500 shadow-[0_0_8px_rgba(244,63,94,0.6)]'
              "
              v-tooltip.top="backendAvailable ? 'واجهة الخادم متاحة' : 'تعذر الاتصال بالخادم'"
            ></span>
            <span
              v-if="!sidebarCollapsed"
              class="text-xs font-medium truncate"
              :class="
                backendAvailable
                  ? 'text-emerald-700 dark:text-emerald-400'
                  : 'text-rose-600 dark:text-rose-400'
              "
            >
              {{ backendAvailable ? 'واجهة الخادم متاحة' : 'تعذر الاتصال بالخادم' }}
            </span>
          </div>
          <HelpButton v-if="!sidebarCollapsed" @click="showHelp('backendStatus')" />
        </div>

        <prime_button
          v-if="!sidebarCollapsed && lastArchivedConversation"
          label="استعادة آخر محادثة"
          icon="pi pi-history"
          text
          size="small"
          severity="warn"
          class="w-full mt-2 !justify-center"
          @click="restoreLastArchived"
        />
      </div>
    </aside>

    <!-- ==================== Main Content ==================== -->
    <main class="flex-1 flex flex-col min-w-0 h-full">
      <!-- Topbar -->
      <header
        class="flex flex-wrap items-center justify-between gap-3 px-4 md:px-6 py-3 bg-surface-0 dark:bg-surface-900 border-b border-surface-200 dark:border-surface-800 shrink-0"
      >
        <div class="min-w-0">
          <div
            class="flex items-center gap-1.5 text-[11px] font-semibold text-primary-600 dark:text-primary-400 uppercase tracking-wider"
          >
            <i class="pi pi-bolt text-[10px]"></i>
            <span>مساحة الذكاء الاصطناعي</span>
          </div>
          <h1
            class="text-base md:text-lg font-bold text-surface-900 dark:text-surface-0 truncate m-0"
          >
            {{ activeConversationTitle }}
          </h1>
          <p class="text-xs text-surface-500 dark:text-surface-400 hidden sm:block m-0">
            إعداداتك تُحفظ في Backend عبر API، وليست مجرد قيم شكلية في الواجهة.
          </p>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <prime_tag
            severity="info"
            class="!font-medium"
            icon="pi pi-microchip-ai"
            :value="`${providerLabel(settings.preferred_provider)} · ${settings.preferred_model || 'النموذج الافتراضي'}`"
          />
          <prime_button
            label="سياق المحادثة"
            icon="pi pi-code"
            severity="secondary"
            outlined
            size="small"
            :disabled="!activeConversationId"
            @click="inspectContext"
          />
          <div class="flex items-center gap-1">
            <prime_button
              label="الإعدادات"
              icon="pi pi-cog"
              severity="secondary"
              outlined
              size="small"
              @click="settingsOpen = true"
            />
            <HelpButton @click="showHelp('settings')" />
          </div>
        </div>
      </header>

      <!-- Chat Stage -->
      <section
        ref="messagesContainer"
        class="flex-1 overflow-y-auto px-4 md:px-6 py-5 space-y-5 custom-scrollbar"
      >
        <!-- Welcome State -->
        <div
          v-if="!messages.length && !sending"
          class="max-w-2xl mx-auto my-8 md:my-16 text-center flex flex-col items-center gap-4"
        >
          <div
            class="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500 to-indigo-600 text-white flex items-center justify-center shadow-lg shadow-primary-500/20"
          >
            <i class="pi pi-sparkles text-3xl"></i>
          </div>
          <div class="space-y-1.5">
            <h2 class="text-2xl font-bold text-surface-900 dark:text-surface-0 m-0">
              أهلًا بك في AI Core
            </h2>
            <p
              class="text-sm text-surface-600 dark:text-surface-400 max-w-lg mx-auto m-0 leading-relaxed"
            >
              اكتب سؤالك، أو اختر اقتراحًا للبدء. يمكنك تغيير المزود والنموذج وإدارة السياق وقوالب
              التعليمات من الإعدادات.
            </p>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full mt-4">
            <button
              type="button"
              class="flex flex-col items-start gap-2 p-4 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900 hover:border-primary-400 dark:hover:border-primary-600 hover:shadow-md transition-all text-start cursor-pointer"
              @click="useSuggestion('ساعدني في تطوير مشروع Django وVue')"
            >
              <i class="pi pi-code text-primary-600 dark:text-primary-400 text-lg"></i>
              <span class="text-xs font-semibold text-surface-800 dark:text-surface-100">
                تطوير Django وVue
              </span>
              <span class="text-[11px] text-surface-400 flex items-center gap-1">
                استخدام الاقتراح <i class="pi pi-arrow-up-left text-[10px]"></i>
              </span>
            </button>
            <button
              type="button"
              class="flex flex-col items-start gap-2 p-4 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900 hover:border-primary-400 dark:hover:border-primary-600 hover:shadow-md transition-all text-start cursor-pointer"
              @click="useSuggestion('أنشئ لي خطة تعلم عملية للغة Python')"
            >
              <i class="pi pi-graduation-cap text-emerald-600 dark:text-emerald-400 text-lg"></i>
              <span class="text-xs font-semibold text-surface-800 dark:text-surface-100">
                خطة تعلم Python
              </span>
              <span class="text-[11px] text-surface-400 flex items-center gap-1">
                استخدام الاقتراح <i class="pi pi-arrow-up-left text-[10px]"></i>
              </span>
            </button>
            <button
              type="button"
              class="flex flex-col items-start gap-2 p-4 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900 hover:border-primary-400 dark:hover:border-primary-600 hover:shadow-md transition-all text-start cursor-pointer"
              @click="useSuggestion('راجع هذه الفكرة وحدد الخطوات التالية')"
            >
              <i class="pi pi-compass text-amber-600 dark:text-amber-400 text-lg"></i>
              <span class="text-xs font-semibold text-surface-800 dark:text-surface-100">
                تخطيط الخطوات التالية
              </span>
              <span class="text-[11px] text-surface-400 flex items-center gap-1">
                استخدام الاقتراح <i class="pi pi-arrow-up-left text-[10px]"></i>
              </span>
            </button>
          </div>
        </div>

        <!-- Messages -->
        <article
          v-for="message in messages"
          :key="message.id || `${message.role}-${message.created_at || message.content}`"
          class="flex gap-3 max-w-4xl mx-auto"
          :class="message.role === 'user' ? 'flex-row-reverse' : 'flex-row'"
        >
          <prime_avatar
            :icon="
              message.role === 'assistant'
                ? 'pi pi-sparkles'
                : message.role === 'system'
                  ? 'pi pi-sliders-h'
                  : 'pi pi-user'
            "
            shape="circle"
            class="shrink-0 mt-1"
            :class="
              message.role === 'assistant'
                ? '!bg-primary-600 !text-white'
                : message.role === 'system'
                  ? '!bg-amber-500 !text-white'
                  : '!bg-surface-200 dark:!bg-surface-700 !text-surface-700 dark:!text-surface-200'
            "
          />

          <div
            class="flex flex-col gap-1 max-w-[85%] min-w-0"
            :class="message.role === 'user' ? 'items-end' : 'items-start'"
          >
            <div
              class="flex flex-wrap items-center gap-2 text-[11px] text-surface-500 dark:text-surface-400 px-1"
            >
              <strong class="font-semibold text-surface-700 dark:text-surface-200">
                {{
                  message.role === 'assistant'
                    ? 'AI Core'
                    : message.role === 'system'
                      ? 'تعليمات'
                      : 'أنت'
                }}
              </strong>
              <span v-if="message.created_at">{{ formatTime(message.created_at) }}</span>
              <span v-else-if="message.time">{{ message.time }}</span>
              <prime_tag
                v-if="message.provider || message.model"
                severity="secondary"
                class="!text-[10px] !py-0 !px-1.5"
                :value="`${message.provider || ''} ${message.model || ''}`.trim()"
              />
              <HelpButton
                v-if="message.role === 'assistant'"
                @click="showHelp('assistantMessage')"
              />
            </div>

            <div
              class="rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-sm break-words w-full"
              :class="
                message.role === 'user'
                  ? 'bg-primary-600 text-white rounded-te-sm'
                  : 'bg-surface-0 dark:bg-surface-900 border border-surface-200 dark:border-surface-800 text-surface-800 dark:text-surface-100 rounded-ts-sm'
              "
            >
              <div v-if="message.role === 'assistant'">
                <MarkdownRenderer v-if="message.content" :content="message.content" />
                <div
                  v-else-if="message.streaming"
                  class="flex items-center gap-2 text-surface-400 text-xs py-1"
                >
                  <prime_progress_spinner style="width: 16px; height: 16px" strokeWidth="5" />
                  <span>جارٍ التوليد...</span>
                </div>
              </div>
              <span v-else class="whitespace-pre-wrap">{{ message.content }}</span>
            </div>
          </div>
        </article>

        <!-- Error Banner -->
        <div v-if="errorMessage" class="max-w-4xl mx-auto">
          <prime_message severity="error" closable @close="errorMessage = ''">
            {{ errorMessage }}
          </prime_message>
        </div>
      </section>

      <!-- Composer Footer -->
      <footer
        class="border-t border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900 px-4 md:px-6 py-3 shrink-0"
      >
        <div class="max-w-4xl mx-auto space-y-2.5">
          <!-- Inline Controls -->
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="flex flex-wrap items-center gap-2">
              <div
                class="flex items-center gap-2 px-2.5 py-1 rounded-lg bg-surface-100 dark:bg-surface-800 border border-surface-200 dark:border-surface-700"
              >
                <prime_toggle_switch v-model="useTaskRouting" inputId="task-routing-switch" />
                <label
                  for="task-routing-switch"
                  class="text-xs font-medium text-surface-700 dark:text-surface-200 cursor-pointer"
                >
                  توجيه حسب سياسة المهمة
                </label>
                <HelpButton @click="showHelp('taskRouting')" />
              </div>

              <div class="flex items-center gap-1.5">
                <prime_select
                  v-model="settings.preferred_provider"
                  :options="providerOptions"
                  optionLabel="label"
                  optionValue="value"
                  size="small"
                  class="w-36"
                  @change="onProviderChange"
                />
                <HelpButton @click="showHelp('provider')" />
              </div>

              <div class="flex items-center gap-1.5">
                <prime_select
                  v-model="settings.preferred_model"
                  :options="modelSelectOptions"
                  optionLabel="label"
                  optionValue="value"
                  placeholder="النموذج الافتراضي"
                  :loading="modelsLoading"
                  :disabled="modelsLoading"
                  size="small"
                  class="w-44"
                  filter
                />
                <HelpButton @click="showHelp('model')" />
              </div>
            </div>

            <prime_button
              :label="savingSettings ? 'جارٍ الحفظ…' : 'حفظ الإعدادات'"
              icon="pi pi-save"
              text
              size="small"
              :loading="savingSettings"
              @click="saveSettings"
            />
          </div>

          <!-- Input Area -->
          <div
            class="flex items-end gap-2 p-2 rounded-2xl border border-surface-300 dark:border-surface-700 bg-surface-50 dark:bg-surface-950 focus-within:border-primary-500 focus-within:ring-2 focus-within:ring-primary-500/20 transition-all"
          >
            <prime_textarea
              v-model="draft"
              rows="1"
              autoResize
              :disabled="sending"
              placeholder="اكتب رسالتك هنا… (Enter للإرسال، Shift+Enter لسطر جديد)"
              class="flex-1 !border-0 !bg-transparent !shadow-none !ring-0 max-h-40 text-sm"
              @keydown="onComposerKeydown"
            />
            <prime_button
              :label="sending ? 'إيقاف' : 'إرسال'"
              :icon="sending ? 'pi pi-stop-circle' : 'pi pi-send'"
              :severity="sending ? 'danger' : 'primary'"
              size="small"
              class="!rounded-xl shrink-0"
              :disabled="!sending && !draft.trim()"
              @click="sending ? cancelStream() : sendMessage()"
            />
          </div>

          <!-- Footer Hint -->
          <div
            class="flex flex-wrap items-center justify-between gap-2 text-[11px] text-surface-500 dark:text-surface-400 px-1"
          >
            <span>قد تحتاج بعض المزودات إلى بيانات اعتماد محفوظة في إعداداتك.</span>
            <div class="flex items-center gap-1">
              <prime_button
                label="إدارة المزودات والقوالب"
                icon="pi pi-sliders-h"
                text
                size="small"
                class="!p-0 !text-[11px]"
                @click="settingsOpen = true"
              />
              <HelpButton @click="showHelp('providerSettings')" />
            </div>
          </div>
        </div>
      </footer>
    </main>

    <!-- ==================== Context Inspection Dialog ==================== -->
    <prime_dialog
      v-model:visible="contextDialog"
      modal
      :style="{ width: '48rem', maxWidth: '95vw' }"
      :dir="direction"
    >
      <template #header>
        <div class="flex flex-col">
          <span
            class="text-[11px] font-semibold text-primary-600 dark:text-primary-400 uppercase tracking-wider"
          >
            CONVERSATION CONTEXT
          </span>
          <h2 class="text-lg font-bold m-0">فحص سياق المحادثة</h2>
        </div>
      </template>

      <div
        v-if="contextLoading"
        class="flex items-center justify-center py-8 gap-2 text-surface-500"
      >
        <prime_progress_spinner style="width: 24px; height: 24px" strokeWidth="4" />
        <span class="text-sm">جارٍ تحميل السياق...</span>
      </div>
      <pre
        v-else-if="conversationContext"
        class="p-4 rounded-xl bg-surface-900 text-emerald-300 text-xs overflow-auto max-h-96 font-mono"
        dir="ltr"
        >{{ JSON.stringify(conversationContext, null, 2) }}</pre>
      <prime_message v-if="contextError" severity="error" class="mt-3">
        {{ contextError }}
      </prime_message>
    </prime_dialog>

    <!-- ==================== Settings Dialog ==================== -->
    <prime_dialog
      v-model:visible="settingsOpen"
      modal
      :style="{ width: '46rem', maxWidth: '96vw' }"
      :dir="direction"
    >
      <template #header>
        <div class="flex flex-col">
          <span
            class="text-[11px] font-semibold text-primary-600 dark:text-primary-400 uppercase tracking-wider"
          >
            تحكم متصل بالـ Backend
          </span>
          <h2 class="text-lg font-bold m-0 flex items-center gap-2">
            <i class="pi pi-cog text-primary-600"></i>
            إعدادات AI Core
          </h2>
        </div>
      </template>

      <!-- Tabs -->
      <div class="mb-4">
        <prime_select_button
          v-model="settingsTab"
          :options="settingsTabs"
          optionLabel="label"
          optionValue="id"
          :allowEmpty="false"
          class="w-full"
        >
          <template #option="{ option }">
            <div class="flex items-center gap-1.5 text-xs">
              <i :class="option.icon"></i>
              <span>{{ option.label }}</span>
            </div>
          </template>
        </prime_select_button>
      </div>

      <!-- Tab: General -->
      <div v-if="settingsTab === 'general'" class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-sm font-bold m-0 flex items-center gap-2">
            <i class="pi pi-sliders-v text-primary-500"></i> إعدادات التشغيل
          </h3>
          <HelpButton @click="showHelp('generalSettings')" />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold flex items-center gap-1">
              المزود الافتراضي <HelpButton @click="showHelp('provider')" />
            </label>
            <prime_select
              v-model="settings.preferred_provider"
              :options="providerOptions"
              optionLabel="label"
              optionValue="value"
              @change="onProviderChange"
            />
          </div>

          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold flex items-center gap-1">
              النموذج الافتراضي <HelpButton @click="showHelp('model')" />
            </label>
            <prime_select
              v-model="settings.preferred_model"
              :options="modelSelectOptions"
              optionLabel="label"
              optionValue="value"
              placeholder="استخدم الافتراضي"
              :loading="modelsLoading"
              filter
            />
          </div>
        </div>

        <div class="flex flex-wrap gap-2">
          <prime_button
            :label="modelsLoading ? 'جارٍ الفحص…' : 'تحديث النماذج'"
            icon="pi pi-refresh"
            severity="secondary"
            outlined
            size="small"
            :disabled="modelsLoading"
            @click="loadModels"
          />
          <prime_button
            label="اختبار الاتصال"
            icon="pi pi-wifi"
            severity="info"
            outlined
            size="small"
            :disabled="modelsLoading"
            @click="testProvider"
          />
        </div>

        <prime_divider />

        <div class="space-y-3">
          <div
            class="flex items-center justify-between gap-4 p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900"
          >
            <div>
              <strong class="text-xs block">استخدام سياق التطبيق</strong>
              <small class="text-[11px] text-surface-500">
                يسمح للخادم بإضافة سياق المستخدم المتاح له وفق الكود الحالي.
              </small>
            </div>
            <div class="flex items-center gap-2 shrink-0">
              <prime_toggle_switch v-model="settings.context_enabled" />
              <HelpButton @click="showHelp('context')" />
            </div>
          </div>

          <div
            class="flex items-center justify-between gap-4 p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900"
          >
            <div>
              <strong class="text-xs block">تفعيل البث المباشر</strong>
              <small class="text-[11px] text-surface-500">
                تفضيل Streaming عند إرسال رسائل المحادثة.
              </small>
            </div>
            <prime_toggle_switch v-model="settings.streaming_enabled" />
          </div>

          <div
            class="flex items-center justify-between gap-4 p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900"
          >
            <div>
              <strong class="text-xs block">تفعيل Fallback</strong>
              <small class="text-[11px] text-surface-500">
                السماح بالانتقال لمزود بديل عند فشل المزود الأساسي وفق سياسة الخادم.
              </small>
            </div>
            <prime_toggle_switch v-model="settings.fallback_enabled" />
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold flex items-center gap-1">
              الحد الأقصى لسياق التوكنز <HelpButton @click="showHelp('maxContextTokens')" />
            </label>
            <prime_input_number
              v-model="settings.max_context_tokens"
              :min="256"
              :max="100000"
              :step="256"
              showButtons
            />
          </div>

          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">قالب التعليمات الافتراضي</label>
            <prime_select
              v-model="settings.default_prompt_profile"
              :options="promptSelectOptions"
              optionLabel="label"
              optionValue="value"
              placeholder="بدون قالب افتراضي"
            />
          </div>

          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">Temperature</label>
            <prime_input_number
              v-model="settings.temperature"
              :min="0"
              :max="2"
              :step="0.1"
              :minFractionDigits="1"
              :maxFractionDigits="2"
              showButtons
            />
          </div>

          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">مهلة الاتصال بالثواني</label>
            <prime_input_number
              v-model="settings.timeout_seconds"
              :min="5"
              :max="300"
              showButtons
            />
          </div>
        </div>

        <prime_message severity="secondary" :closable="false">
          <span class="text-xs">
            مهلة انتظار رد النموذج (5–600 ثانية). القيمة الافتراضية 35 تعني استخدام مهلة المزود
            (Ollama: 120 ثانية افتراضيًا)؛ للنماذج المحلية الكبيرة استخدم 180 أو أكثر.
          </span>
        </prime_message>

        <div class="flex justify-end">
          <prime_button
            :label="savingSettings ? 'جارٍ الحفظ…' : 'حفظ الإعدادات'"
            icon="pi pi-save"
            :loading="savingSettings"
            @click="saveSettings"
          />
        </div>
      </div>

      <!-- Tab: Credentials -->
      <div v-else-if="settingsTab === 'credentials'" class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-sm font-bold m-0 flex items-center gap-2">
            <i class="pi pi-key text-primary-500"></i> بيانات اعتماد المزودين
          </h3>
          <HelpButton @click="showHelp('credentials')" />
        </div>

        <p class="text-xs text-surface-500 m-0">
          يُرسل المفتاح إلى الخادم فقط. لا تتم قراءة المفتاح المحفوظ أو عرضه مرة أخرى في الواجهة.
        </p>

        <div class="space-y-2">
          <div
            v-for="credential in credentials"
            :key="credential.provider"
            class="flex items-center justify-between p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900"
          >
            <div class="flex items-center gap-2.5">
              <i class="pi pi-shield text-surface-400"></i>
              <div>
                <strong class="text-xs block">{{ providerLabel(credential.provider) }}</strong>
                <prime_tag
                  :severity="credential.has_api_key ? 'success' : 'secondary'"
                  :value="credential.has_api_key ? 'مفتاح محفوظ' : 'لا يوجد مفتاح'"
                  class="!text-[10px] !py-0"
                />
              </div>
            </div>
            <prime_button
              v-if="credential.has_api_key"
              label="حذف المفتاح"
              icon="pi pi-trash"
              severity="danger"
              outlined
              size="small"
              @click="removeCredential(credential.provider)"
            />
          </div>
          <div v-if="!credentials.length" class="text-xs text-surface-400 text-center py-4">
            لم يتم إعداد بيانات اعتماد بعد.
          </div>
        </div>

        <prime_divider />

        <div
          class="space-y-3 p-4 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900"
        >
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">المزود</label>
            <prime_select
              v-model="credentialForm.provider"
              :options="providerOptions"
              optionLabel="label"
              optionValue="value"
            />
          </div>
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">مفتاح API (يُترك فارغًا إذا لم ترد تغييره)</label>
            <prime_input_password
              v-model="credentialForm.api_key"
              :feedback="false"
              toggleMask
              fluid
              placeholder="أدخل المفتاح الجديد"
            />
          </div>
          <prime_button
            :label="credentialsBusy ? 'جارٍ الحفظ…' : 'حفظ بيانات الاعتماد'"
            icon="pi pi-lock"
            :loading="credentialsBusy"
            :disabled="!credentialForm.api_key.trim() || credentialsBusy"
            @click="saveCredentialAction"
          />
        </div>
      </div>

      <!-- Tab: Prompts -->
      <div v-else-if="settingsTab === 'prompts'" class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-sm font-bold m-0 flex items-center gap-2">
            <i class="pi pi-file-edit text-primary-500"></i> قوالب التعليمات (Prompt Profiles)
          </h3>
          <HelpButton @click="showHelp('prompts')" />
        </div>

        <div class="space-y-2">
          <div
            v-for="profile in promptProfiles"
            :key="profile.id"
            class="flex items-center justify-between gap-2 p-2.5 rounded-xl border border-surface-200 dark:border-surface-800 hover:bg-surface-50 dark:hover:bg-surface-900 transition-colors"
          >
            <button
              type="button"
              class="flex-1 flex items-center justify-between text-start cursor-pointer bg-transparent border-0"
              @click="editPrompt(profile)"
            >
              <div>
                <strong class="text-xs block text-surface-900 dark:text-surface-0">{{
                  profile.name
                }}</strong>
                <small class="text-[11px] text-surface-500">
                  {{ profile.is_default ? 'القالب الافتراضي' : 'اضغط للتعديل' }}
                </small>
              </div>
              <prime_tag
                v-if="profile.is_default"
                value="افتراضي"
                severity="success"
                class="!text-[10px]"
              />
            </button>
            <prime_button
              icon="pi pi-trash"
              text
              rounded
              severity="danger"
              size="small"
              v-tooltip.top="'حذف القالب'"
              @click="deletePrompt(profile.id)"
            />
          </div>
        </div>

        <prime_divider />

        <div
          class="space-y-3 p-4 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900"
        >
          <h4 class="text-xs font-bold m-0">
            {{ promptForm.id ? 'تعديل القالب' : 'إنشاء قالب جديد' }}
          </h4>
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">اسم القالب</label>
            <prime_input_text v-model="promptForm.name" maxlength="120" fluid />
          </div>
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold flex items-center gap-1">
              System Prompt <HelpButton @click="showHelp('systemPrompt')" />
            </label>
            <prime_textarea v-model="promptForm.system_prompt" rows="3" fluid />
          </div>
          <div class="flex flex-col gap-1.5">
            <label class="text-xs font-semibold">تعليمات السياق</label>
            <prime_textarea v-model="promptForm.context_instructions" rows="2" fluid />
          </div>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div class="flex flex-col gap-1.5">
              <label class="text-xs font-semibold">Temperature</label>
              <prime_input_number
                v-model="promptForm.temperature"
                :min="0"
                :max="2"
                :step="0.1"
                :minFractionDigits="1"
              />
            </div>
            <div class="flex flex-col gap-1.5">
              <label class="text-xs font-semibold">Max tokens</label>
              <prime_input_number v-model="promptForm.max_tokens" :min="1" />
            </div>
          </div>
          <div class="flex items-center justify-between pt-1">
            <div>
              <strong class="text-xs block">اجعل القالب افتراضيًا</strong>
              <small class="text-[11px] text-surface-500">
                سيستخدمه Backend عند بناء سياق المحادثة.
              </small>
            </div>
            <prime_toggle_switch v-model="promptForm.is_default" />
          </div>
          <div class="flex flex-wrap gap-2 pt-2">
            <prime_button
              :label="promptsBusy ? 'جارٍ الحفظ…' : 'حفظ القالب'"
              icon="pi pi-save"
              :loading="promptsBusy"
              :disabled="promptsBusy || !promptForm.name.trim()"
              @click="savePrompt"
            />
            <prime_button
              label="قالب جديد"
              icon="pi pi-plus"
              severity="secondary"
              outlined
              @click="resetPromptForm"
            />
          </div>
        </div>
      </div>

      <!-- Tab: Status -->
      <div v-else class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-sm font-bold m-0 flex items-center gap-2">
            <i class="pi pi-server text-primary-500"></i> حول الاتصال والحدود
          </h3>
          <HelpButton @click="showHelp('backendStatus')" />
        </div>

        <div
          class="flex items-center gap-3 p-4 rounded-xl border"
          :class="
            backendAvailable
              ? 'border-emerald-200 dark:border-emerald-800 bg-emerald-50/50 dark:bg-emerald-950/30'
              : 'border-rose-200 dark:border-rose-800 bg-rose-50/50 dark:bg-rose-950/30'
          "
        >
          <span
            class="w-3 h-3 rounded-full shrink-0"
            :class="backendAvailable ? 'bg-emerald-500' : 'bg-rose-500'"
          ></span>
          <div>
            <strong class="text-sm block">
              {{ backendAvailable ? 'تم الاتصال بنجاح' : 'الاتصال غير مؤكد' }}
            </strong>
            <small class="text-xs text-surface-600 dark:text-surface-400">
              {{
                backendAvailable
                  ? 'تم تحميل إعدادات AI من API.'
                  : 'افحص تسجيل الدخول وعنوان API والخادم.'
              }}
            </small>
          </div>
        </div>

        <prime_message severity="info" :closable="false">
          <span class="text-xs">
            المحادثات والإعدادات والقوالب وبيانات الاعتماد تتعامل مع نقاط API الموجودة. مراقبة
            التنفيذ، حدود الميزانية، وسجل التدقيق لا يتم تمثيلها هنا كميزات فعالة لأنها تحتاج إلى
            endpoints إضافية في Backend.
          </span>
        </prime_message>

        <prime_button
          label="إعادة تحميل بيانات الخادم"
          icon="pi pi-refresh"
          severity="secondary"
          outlined
          @click="refreshAll"
        />
      </div>

      <prime_message
        v-if="settingsNotice"
        :severity="settingsNoticeType === 'error' ? 'error' : 'success'"
        class="mt-4"
        closable
        @close="settingsNotice = ''"
      >
        {{ settingsNotice }}
      </prime_message>
    </prime_dialog>

    <!-- ==================== Help Dialog ==================== -->
    <prime_dialog
      v-model:visible="helpDialog.open"
      modal
      :style="{ width: '28rem', maxWidth: '92vw' }"
      :dir="direction"
    >
      <template #header>
        <div class="flex flex-col">
          <span class="text-[11px] font-semibold text-primary-600 dark:text-primary-400 uppercase">
            مركز المساعدة
          </span>
          <h2 class="text-base font-bold m-0">{{ helpDialog.title }}</h2>
        </div>
      </template>

      <p class="text-sm text-surface-700 dark:text-surface-300 leading-relaxed m-0 mb-3">
        {{ helpDialog.body }}
      </p>
      <prime_message severity="secondary" :closable="false">
        <span class="text-xs"
          >التغيير لا يُعتبر محفوظًا إلا بعد نجاح طلب API وظهور رسالة نجاح.</span
        >
      </prime_message>

      <template #footer>
        <prime_button
          label="فهمت"
          icon="pi pi-check"
          class="w-full"
          @click="helpDialog.open = false"
        />
      </template>
    </prime_dialog>

    <!-- Floating Toast Notice -->
    <transition
      enter-active-class="transition duration-200 ease-out"
      enter-from-class="translate-y-4 opacity-0"
      leave-active-class="transition duration-150 ease-in"
      leave-to-class="translate-y-4 opacity-0"
    >
      <div
        v-if="toast"
        class="fixed bottom-5 left-1/2 -translate-x-1/2 z-[1200] px-4 py-2.5 rounded-xl bg-surface-900 dark:bg-surface-100 text-surface-0 dark:text-surface-900 text-xs font-medium shadow-xl flex items-center gap-2"
        role="status"
      >
        <i class="pi pi-info-circle"></i>
        <span>{{ toast }}</span>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { computed, defineComponent, h, onMounted, reactive, ref, nextTick } from 'vue'
import aiControl from '@/services/AI/aiControl'
import { sendMessage as sendNonStreamingMessage, streamMessage } from '@/services/AI/Ai'
import MarkdownRenderer from '@/components/ai/MarkdownRenderer.vue'
import { useI18n } from 'vue-i18n'

const { locale } = useI18n()
const direction = computed(() => (locale.value === 'ar' ? 'rtl' : 'ltr'))

const HelpButton = defineComponent({
  name: 'HelpButton',
  emits: ['click'],
  setup(_, { emit }) {
    return () =>
      h(
        'button',
        {
          class:
            'inline-flex items-center justify-center w-5 h-5 rounded-full text-[11px] font-bold text-surface-400 hover:text-primary-600 dark:hover:text-primary-400 hover:bg-surface-200 dark:hover:bg-surface-700 transition-colors cursor-pointer border-0 bg-transparent shrink-0',
          type: 'button',
          title: 'شرح هذه الخاصية',
          'aria-label': 'شرح هذه الخاصية',
          onClick: (event) => {
            event.preventDefault()
            event.stopPropagation()
            emit('click')
          },
        },
        [h('i', { class: 'pi pi-question-circle text-xs' })],
      )
  },
})

const providerOptions = [
  { label: 'Ollama (محلي)', value: 'ollama' },
  { label: 'OpenAI', value: 'openai' },
  { label: 'Google Gemini', value: 'gemini' },
  { label: 'DeepSeek', value: 'deepseek' },
  { label: 'OpenRouter', value: 'openrouter' },
]

const helpCopy = {
  newConversation: [
    'محادثة جديدة',
    'ينشئ مساحة محادثة جديدة. عند إرسال أول رسالة، يقوم Backend بإنشاء سجل المحادثة وربط الرسائل بحسابك.',
  ],
  history: [
    'سجل المحادثات',
    'يعرض المحادثات النشطة المحفوظة على الخادم. يمكنك فتح محادثة لاستكمالها أو أرشفتها. بيانات كل مستخدم معزولة بحسب صلاحيات Backend.',
  ],
  backendStatus: [
    'حالة Backend',
    'هذه الحالة تعكس نجاح تحميل إعدادات AI من API، ولا تعني أن كل مزود خارجي يعمل. لاختبار المزود، حدّث قائمة النماذج من إعدادات المزود.',
  ],
  settings: [
    'إعدادات AI Core',
    'تتيح إدارة إعدادات AISettings، وبيانات اعتماد المزود، وقوالب التعليمات من نقاط API الموجودة في المشروع.',
  ],
  providerSettings: [
    'إدارة المزودات والقوالب',
    'من هنا تختار المزود الافتراضي، تحفظ مفتاح API بأمان على الخادم، وتدير Prompt Profiles. توفر الميزات يعتمد على إعدادات Backend والمزود.',
  ],
  provider: [
    'مزود الذكاء الاصطناعي',
    'المزود هو الخدمة التي تنفذ الطلب: Ollama محلي، OpenAI، Gemini، DeepSeek أو OpenRouter. يجب حفظ مفتاح المزود السحابي في إعدادات الاعتماد قبل اختباره أو استخدامه.',
  ],
  model: [
    'النموذج',
    'اسم النموذج الذي سيُطلب من المزود. قائمة النماذج تُحمّل من endpoint المزود، وقد لا تكون متاحة إن كان المزود غير مضبوط أو غير متصل.',
  ],
  generalSettings: [
    'إعدادات التشغيل',
    'هذه الحقول تقابل حقول AISettings في Django. اضغط حفظ الإعدادات لإرسالها عبر PATCH إلى /ai/settings/.',
  ],
  context: [
    'استخدام سياق التطبيق',
    'عند التفعيل، يمكن لخدمة AI الحالية تضمين سياق من بيانات التطبيق التي يسمح Backend باسترجاعها. لا يعني ذلك إرسال كل بيانات النظام بلا قيود.',
  ],
  maxContextTokens: [
    'حد سياق التوكنز',
    'قيمة حد السياق المخزنة في AISettings. التطبيق الفعلي لهذا الحد يعتمد على تنفيذ خدمة بناء السياق في Backend.',
  ],
  credentials: [
    'بيانات اعتماد المزودين',
    'أدخل مفتاح API لحفظه على الخادم. واجهة API تعيد حالة وجود المفتاح فقط ولا تعيد المفتاح نفسه. لا تضع أسرارًا في رسائل المحادثة.',
  ],
  prompts: [
    'قوالب التعليمات',
    'قالب Prompt Profile يتضمن اسمًا وتعليمات نظام وتعليمات سياق وTemperature وMax tokens. يمكن تعيين قالب افتراضي ليستخدمه Backend عند بناء المحادثة.',
  ],
  systemPrompt: [
    'System Prompt',
    'تعليمات تحدد الدور والأسلوب المطلوب من النموذج. استخدمها فقط مع بيانات تملك حق إرسالها، ولا تضع كلمات مرور أو مفاتيح API فيها.',
  ],
  assistantMessage: [
    'رسالة المساعد',
    'هذه هي الاستجابة المحفوظة من Backend، وقد يظهر بجانبها اسم المزود والنموذج اللذان أرجعهما الخادم.',
  ],
  taskRouting: [
    'التوجيه حسب سياسة المهمة',
    'عند التفعيل، يرسل المتصفح تفضيل المزود كاختيار غير ملزم، ويسمح لـ Backend بتطبيق سياسة المهمة المحفوظة. عند الإيقاف، يصبح المزود والنموذج المختاران هما الاختيار الأساسي الصريح، مع استمرار Fallback وفق إعداد المحرك.',
  ],
}

const sidebarCollapsed = ref(false)
const settingsOpen = ref(false)
const contextDialog = ref(false)
const contextLoading = ref(false)
const conversationContext = ref(null)
const contextError = ref('')
const settingsTab = ref('general')
const settingsTabs = [
  { id: 'general', label: 'عام', icon: 'pi pi-sliders-h', help: 'generalSettings' },
  { id: 'credentials', label: 'المزودات', icon: 'pi pi-key', help: 'credentials' },
  { id: 'prompts', label: 'قوالب Prompts', icon: 'pi pi-file-edit', help: 'prompts' },
  { id: 'status', label: 'الاتصال', icon: 'pi pi-server', help: 'backendStatus' },
]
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
const errorMessage = ref('')
const settingsNotice = ref('')
const settingsNoticeType = ref('success')
const toast = ref('')
const messagesContainer = ref(null)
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
  const copy = helpCopy[key] || [
    'شرح الخاصية',
    'هذه الخاصية مرتبطة بعناصر واجهة AI Core. راجع حالة الخادم ورسالة الاستجابة لمعرفة ما إذا تم حفظ التغيير.',
  ]
  helpDialog.title = copy[0]
  helpDialog.body = copy[1]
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
function notify(message, type = 'success') {
  toast.value = message
  settingsNotice.value = message
  settingsNoticeType.value = type
  window.setTimeout(() => {
    if (toast.value === message) toast.value = ''
  }, 3200)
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
    errorMessage.value = getErrorMessage(error, 'تعذر تحميل المحادثات.')
    backendAvailable.value = false
  } finally {
    loadingConversations.value = false
  }
}
async function loadCredentials() {
  try {
    credentials.value = await aiControl.getCredentials()
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر تحميل بيانات الاعتماد.')
    settingsNoticeType.value = 'error'
  }
}
async function loadPrompts() {
  try {
    promptProfiles.value = await aiControl.listPromptProfiles()
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر تحميل القوالب.')
    settingsNoticeType.value = 'error'
  }
}
async function loadModels() {
  modelsLoading.value = true
  try {
    const data = await aiControl.getProviderModels(settings.preferred_provider)
    availableModels.value = normalizeList(data).map(normalizeModel).filter(Boolean)
    if (data?.success === false) throw new Error(data.error || 'فشل جلب النماذج.')
    if (!availableModels.value.length)
      notify(
        'لم يرجع المزود قائمة نماذج. يمكنك كتابة اسم النموذج الافتراضي في إعدادات Backend.',
        'error',
      )
  } catch (error) {
    availableModels.value = []
    settingsNotice.value = getErrorMessage(error, 'تعذر تحميل النماذج لهذا المزود.')
    settingsNoticeType.value = 'error'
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
      notify(`الاتصال ناجح مع ${providerLabel(settings.preferred_provider)}.`, 'success')
    } else {
      throw new Error(result?.error || 'فشل الاتصال بالمزود.')
    }
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'فشل اختبار الاتصال بالمزود.')
    settingsNoticeType.value = 'error'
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
    notify('تم حفظ إعدادات AI على الخادم.')
  } catch (error) {
    const message = getErrorMessage(error, 'تعذر حفظ الإعدادات.')
    settingsNotice.value = message
    settingsNoticeType.value = 'error'
    errorMessage.value = message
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
    notify('تم إرسال بيانات الاعتماد إلى الخادم وحفظها.')
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر حفظ بيانات الاعتماد.')
    settingsNoticeType.value = 'error'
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
    notify('تم حذف بيانات الاعتماد.')
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر حذف بيانات الاعتماد.')
    settingsNoticeType.value = 'error'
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
    notify('تم حفظ قالب التعليمات.')
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر حفظ القالب.')
    settingsNoticeType.value = 'error'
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
    notify('تم حذف القالب.')
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر حذف القالب.')
    settingsNoticeType.value = 'error'
  }
}
async function startNewConversation() {
  errorMessage.value = ''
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
    notify('تم إنشاء محادثة جديدة.')
  } catch (error) {
    errorMessage.value = getErrorMessage(
      error,
      'تعذر إنشاء محادثة جديدة. سيتم المحاولة عند الإرسال.',
    )
  }
}
async function selectConversation(id) {
  if (sending.value) return
  errorMessage.value = ''
  try {
    const conversation = await aiControl.getAIConversation(id)
    activeConversationId.value = conversation.id
    messages.value = (conversation.messages || []).filter((message) => message.role !== 'system')
    await scrollToBottom()
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'تعذر فتح المحادثة.')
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
    notify('تمت أرشفة المحادثة.')
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'تعذرت أرشفة المحادثة.')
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
    notify('تمت استعادة المحادثة.')
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'تعذرت استعادة المحادثة.')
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
    notify('تم حذف المحادثة.')
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'تعذر حذف المحادثة.')
  }
}
async function inspectContext() {
  if (!activeConversationId.value) return
  contextDialog.value = true
  contextLoading.value = true
  contextError.value = ''
  conversationContext.value = null
  try {
    conversationContext.value = await aiControl.getAIConversationContext(activeConversationId.value)
  } catch (error) {
    contextError.value = getErrorMessage(error, 'تعذر فحص سياق المحادثة.')
  } finally {
    contextLoading.value = false
  }
}
function useSuggestion(text) {
  draft.value = text
}
function onComposerKeydown(event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    sendMessage()
  }
}
function cancelStream() {
  streamController.value?.abort()
}

async function sendMessage() {
  const content = draft.value.trim()
  if (!content || sending.value) return
  sending.value = true
  errorMessage.value = ''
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
      errorMessage.value = 'تم إيقاف البث. لم يتم تأكيد اكتمال الرسالة أو حفظها.'
    } else {
      errorMessage.value = getErrorMessage(error, 'تعذر إرسال الرسالة إلى AI Backend.')
    }
    draft.value = content
    retryDraft.value = content
    // A received API response means the backend has already finalized this
    // attempt (including provider timeouts). Retrying it with the same key
    // would correctly produce 409 previous_attempt_failed. Keep the key only
    // while the server may still be processing, or when the network outcome is
    // unknown and an idempotent replay is safer.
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
  settingsNotice.value = ''
  try {
    await Promise.all([loadSettings(), loadConversations(), loadCredentials(), loadPrompts()])
    await loadModels()
    notify('تم تحديث البيانات من الخادم.')
  } catch (error) {
    settingsNotice.value = getErrorMessage(error, 'تعذر تحديث كل البيانات.')
    settingsNoticeType.value = 'error'
  }
}
async function scrollToBottom() {
  await nextTick()
  if (messagesContainer.value)
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
}
onMounted(async () => {
  try {
    await loadSettings()
  } catch (error) {
    backendAvailable.value = false
    errorMessage.value = getErrorMessage(
      error,
      'تعذر تحميل إعدادات AI. تحقق من تسجيل الدخول واتصال Backend.',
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
