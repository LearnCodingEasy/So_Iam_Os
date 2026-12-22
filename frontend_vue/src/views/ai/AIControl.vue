<template>
  <main class="ai-control-page p-4 md:p-6 space-y-6" :dir="direction">
    <!-- Header -->
    <header
      class="ai-control-header flex flex-col md:flex-row md:items-center md:justify-between gap-4 p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900 shadow-sm"
    >
      <div class="space-y-1.5">
        <div class="flex items-center gap-2">
          <i class="pi pi-microchip-ai text-primary text-lg" />
          <span class="eyebrow text-xs font-bold tracking-widest text-primary uppercase">
            AI CONTROL CENTER
          </span>
        </div>
        <h1 class="text-2xl md:text-3xl font-bold text-surface-900 dark:text-surface-0 m-0">
          مركز التحكم بالذكاء الاصطناعي
        </h1>
        <p class="text-sm text-surface-600 dark:text-surface-400 m-0">
          إدارة المزودين والمفاتيح والنماذج، وتوحيد إعدادات AI عبر جميع تطبيقات النظام.
        </p>
      </div>

      <div class="header-status flex flex-wrap items-center gap-2">
        <prime_tag
          :value="providerLabel(settings.preferred_provider || 'ollama')"
          icon="pi pi-server"
          severity="info"
          rounded
        />
        <prime_tag
          :value="engineSettings.fallback_enabled ? 'Fallback ON' : 'Fallback OFF'"
          :icon="engineSettings.fallback_enabled ? 'pi pi-shield' : 'pi pi-ban'"
          :severity="engineSettings.fallback_enabled ? 'success' : 'secondary'"
          rounded
        />
        <prime_tag
          :value="engineSettings.streaming_enabled ? 'Streaming ON' : 'Streaming OFF'"
          :icon="engineSettings.streaming_enabled ? 'pi pi-bolt' : 'pi pi-pause'"
          :severity="engineSettings.streaming_enabled ? 'warn' : 'secondary'"
          rounded
        />
      </div>
    </header>

    <!-- Section 1: Providers Config & Status -->
    <section class="provider-grid grid grid-cols-1 xl:grid-cols-12 gap-5">
      <!-- Provider Form -->
      <prime_card
        class="provider-card xl:col-span-7 border border-surface-200 dark:border-surface-800 shadow-sm"
      >
        <template #title>
          <div class="flex items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <i class="pi pi-key text-primary" />
              <span>إعدادات المزودين والمفاتيح</span>
            </div>
            <prime_tag
              :value="credentialStatus ? 'مفتاح محفوظ' : 'بدون مفتاح'"
              :severity="credentialStatus ? 'success' : 'secondary'"
              :icon="credentialStatus ? 'pi pi-lock' : 'pi pi-lock-open'"
            />
          </div>
        </template>

        <template #content>
          <div class="provider-form grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
            <!-- Provider Select -->
            <div class="flex flex-col gap-1.5">
              <label for="ai-provider" class="text-sm font-medium flex items-center gap-1.5">
                <i class="pi pi-cloud text-surface-500 text-xs" />
                <span>المزود</span>
              </label>
              <prime_select
                id="ai-provider"
                v-model="selectedProvider"
                :options="providerOptions"
                optionLabel="label"
                optionValue="value"
                placeholder="اختر المزود"
                class="w-full"
              />
            </div>

            <!-- Priority -->
            <div class="flex flex-col gap-1.5">
              <label for="ai-priority" class="text-sm font-medium flex items-center gap-1.5">
                <i class="pi pi-sort-numeric-down text-surface-500 text-xs" />
                <span>أولوية المزود (1 = الأعلى)</span>
              </label>
              <prime_input_text
                id="ai-priority"
                v-model="priority"
                inputmode="numeric"
                class="w-full"
                placeholder="100"
              />
              <small v-if="errors.priority" class="field-error text-red-500">
                {{ errors.priority }}
              </small>
            </div>

            <!-- Model Select -->
            <div class="flex flex-col gap-1.5 md:col-span-2">
              <div class="flex items-center justify-between">
                <label for="ai-model" class="text-sm font-medium flex items-center gap-1.5">
                  <i class="pi pi-box text-surface-500 text-xs" />
                  <span>الموديل (النموذج)</span>
                </label>
                <prime_button
                  label="تحديث القائمة"
                  icon="pi pi-refresh"
                  size="small"
                  text
                  :loading="loadingModels"
                  @click="loadModels(true)"
                />
              </div>
              <prime_select
                id="ai-model"
                v-model="selectedModel"
                :options="modelOptions"
                optionLabel="label"
                optionValue="value"
                placeholder="اختر الموديل أو اكتب اسمه يدويًا"
                editable
                class="w-full"
              />
            </div>

            <!-- Base URL -->
            <div class="flex flex-col gap-1.5 md:col-span-2">
              <label for="ai-base-url" class="text-sm font-medium flex items-center gap-1.5">
                <i class="pi pi-link text-surface-500 text-xs" />
                <span>Base URL (اختياري)</span>
              </label>
              <prime_input_text
                id="ai-base-url"
                v-model="baseUrl"
                placeholder="https://api.example.com/v1"
                class="w-full"
              />
              <small v-if="errors.baseUrl" class="field-error text-red-500">
                {{ errors.baseUrl }}
              </small>
            </div>

            <!-- API Key -->
            <div class="flex flex-col gap-1.5 md:col-span-2">
              <label for="ai-api-key" class="text-sm font-medium flex items-center gap-1.5">
                <i class="pi pi-shield text-surface-500 text-xs" />
                <span>مفتاح API</span>
              </label>
              <prime_input_password
                id="ai-api-key"
                v-model="apiKey"
                :feedback="false"
                toggleMask
                :placeholder="
                  credentialStatus ? 'اتركه فارغًا للاحتفاظ بالمفتاح المشفر الحالي' : 'أدخل API Key'
                "
                class="w-full"
                inputClass="w-full"
              />
              <small v-if="errors.apiKey" class="field-error text-red-500">
                {{ errors.apiKey }}
              </small>
              <small
                class="security-note text-xs text-surface-500 flex items-center gap-1.5 mt-0.5"
              >
                <i class="pi pi-info-circle" />
                <span
                  >المفتاح يُرسل إلى Django ويُخزن مشفرًا. لا يتم إرجاع قيمته إلى المتصفح بعد
                  الحفظ.</span
                >
              </small>
            </div>

            <!-- Routing Toggle -->
            <div
              class="setting-toggle md:col-span-2 flex items-center justify-between p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-950/50"
            >
              <div class="flex items-center gap-2">
                <i class="pi pi-directions text-primary" />
                <label for="provider-enabled" class="text-sm font-medium cursor-pointer">
                  السماح باستخدام هذا المزود في التوجيه (Routing)
                </label>
              </div>
              <prime_toggle_switch v-model="providerEnabled" inputId="provider-enabled" />
            </div>

            <!-- Actions -->
            <div class="md:col-span-2 pt-2">
              <prime_divider class="my-2" />
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 mt-3">
                <prime_button
                  label="حفظ إعدادات المزود"
                  icon="pi pi-lock"
                  :loading="savingCredential"
                  @click="saveProviderCredential"
                />
                <prime_button
                  label="تعيين كمزود افتراضي"
                  icon="pi pi-star"
                  severity="success"
                  outlined
                  :loading="savingSettings"
                  @click="saveProviderSettings"
                />
                <prime_button
                  label="اختبار الاتصال والتوليد"
                  icon="pi pi-bolt"
                  severity="info"
                  outlined
                  :loading="testingProvider"
                  @click="testProvider"
                />
                <prime_button
                  label="تحميل النماذج"
                  icon="pi pi-refresh"
                  severity="secondary"
                  outlined
                  :loading="loadingModels"
                  @click="loadModels"
                />
              </div>
            </div>
          </div>
        </template>
      </prime_card>

      <!-- Provider Status List -->
      <prime_card
        class="provider-card xl:col-span-5 border border-surface-200 dark:border-surface-800 shadow-sm"
      >
        <template #title>
          <div class="flex items-center gap-2">
            <i class="pi pi-server text-primary" />
            <span>حالة المزودين</span>
          </div>
        </template>

        <template #content>
          <div v-if="providerRows.length" class="provider-list flex flex-col gap-3 pt-2">
            <div
              v-for="item in providerRows"
              :key="item.provider"
              class="provider-row flex flex-col gap-2.5 p-3.5 rounded-xl border transition-all cursor-pointer"
              :class="
                selectedProvider === item.provider
                  ? 'border-primary bg-primary/5 dark:bg-primary/10'
                  : 'border-surface-200 dark:border-surface-800 hover:border-surface-300 dark:hover:border-surface-700'
              "
              @click="selectedProvider = item.provider"
            >
              <div class="flex items-start justify-between gap-2">
                <div class="flex flex-col gap-0.5">
                  <div class="flex items-center gap-2">
                    <i
                      class="pi pi-circle-fill text-[8px]"
                      :class="
                        credentialFor(item.provider)?.status === 'valid'
                          ? 'text-green-500'
                          : credentialFor(item.provider)?.status === 'invalid'
                            ? 'text-red-500'
                            : item.has_api_key
                              ? 'text-amber-500'
                              : 'text-surface-400'
                      "
                    />
                    <strong class="text-sm font-bold text-surface-900 dark:text-surface-0">
                      {{ providerLabel(item.provider) }}
                    </strong>
                    <prime_tag
                      v-if="item.is_default"
                      value="افتراضي"
                      icon="pi pi-star-fill"
                      severity="success"
                      class="text-xs"
                    />
                  </div>
                  <small class="text-xs text-surface-500">
                    {{ providerHealthLabel(item) }} · الأولوية {{ item.priority ?? 100 }}
                  </small>
                </div>

                <prime_button
                  v-if="item.has_api_key"
                  icon="pi pi-trash"
                  text
                  rounded
                  size="small"
                  severity="danger"
                  aria-label="حذف المفتاح"
                  v-tooltip.top="'حذف بيانات الاعتماد'"
                  @click.stop="removeCredential(item.provider)"
                />
              </div>

              <div class="provider-tags flex flex-wrap items-center gap-1.5">
                <prime_tag
                  :value="item.enabled === false ? 'موقوف' : 'مسموح بالتوجيه'"
                  :severity="item.enabled === false ? 'secondary' : 'info'"
                  :icon="item.enabled === false ? 'pi pi-pause' : 'pi pi-check-circle'"
                />
                <prime_tag
                  :value="
                    credentialFor(item.provider)?.status === 'valid'
                      ? 'تم التحقق'
                      : credentialFor(item.provider)?.status === 'invalid'
                        ? 'بيانات غير صالحة'
                        : credentialFor(item.provider)?.status === 'needs_review' &&
                            item.has_api_key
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
                        : credentialFor(item.provider)?.status === 'needs_review' &&
                            item.has_api_key
                          ? 'warn'
                          : 'secondary'
                  "
                />
              </div>
            </div>
          </div>

          <prime_message v-else severity="info" :closable="false">
            لا توجد بيانات مزودين حتى الآن.
          </prime_message>
        </template>
      </prime_card>
    </section>

    <!-- Section 2: Engine Policies & Task Routing -->
    <section class="engine-settings-grid grid grid-cols-1 xl:grid-cols-2 gap-5">
      <!-- Engine Policies -->
      <prime_card
        class="engine-settings-card border border-surface-200 dark:border-surface-800 shadow-sm"
      >
        <template #title>
          <div class="flex items-center gap-2">
            <i class="pi pi-sliders-h text-primary" />
            <span>سياسات محرك الذكاء الاصطناعي</span>
          </div>
        </template>

        <template #content>
          <div class="engine-settings-form flex flex-col gap-4 pt-2">
            <!-- Switches Group -->
            <div class="space-y-2.5">
              <div
                class="flex items-center justify-between p-3 rounded-xl border border-surface-200 dark:border-surface-800"
              >
                <div>
                  <label for="fallback-enabled" class="text-sm font-medium block cursor-pointer">
                    تفعيل Fallback Chain
                  </label>
                  <small class="text-xs text-surface-500">
                    الانتقال التلقائي لمزود بديل عند الفشل (سياسة إعادة المحاولة مستقلة).
                  </small>
                </div>
                <prime_toggle_switch
                  v-model="engineSettings.fallback_enabled"
                  inputId="fallback-enabled"
                />
              </div>

              <div
                class="flex items-center justify-between p-3 rounded-xl border border-surface-200 dark:border-surface-800"
              >
                <div class="flex items-center gap-2">
                  <i class="pi pi-database text-surface-500" />
                  <label for="context-enabled" class="text-sm font-medium cursor-pointer">
                    تفعيل بناء السياق (Context Builder)
                  </label>
                </div>
                <prime_toggle_switch
                  v-model="engineSettings.context_enabled"
                  inputId="context-enabled"
                />
              </div>

              <div
                class="flex items-center justify-between p-3 rounded-xl border border-surface-200 dark:border-surface-800"
              >
                <div class="flex items-center gap-2">
                  <i class="pi pi-bolt text-surface-500" />
                  <label for="streaming-enabled" class="text-sm font-medium cursor-pointer">
                    تفعيل البث المباشر (Streaming)
                  </label>
                </div>
                <prime_toggle_switch
                  v-model="engineSettings.streaming_enabled"
                  inputId="streaming-enabled"
                />
              </div>
            </div>

            <!-- Numeric Controls -->
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div class="flex flex-col gap-1.5">
                <label
                  for="ai-temperature"
                  class="text-xs font-semibold text-surface-600 dark:text-surface-300"
                >
                  Temperature
                </label>
                <prime_input_text
                  id="ai-temperature"
                  v-model.number="engineSettings.temperature"
                  type="number"
                  min="0"
                  max="2"
                  step="0.1"
                  class="w-full"
                />
              </div>

              <div class="flex flex-col gap-1.5">
                <label
                  for="ai-timeout"
                  class="text-xs font-semibold text-surface-600 dark:text-surface-300"
                >
                  Timeout (ثانية)
                </label>
                <prime_input_text
                  id="ai-timeout"
                  v-model.number="engineSettings.timeout_seconds"
                  type="number"
                  min="5"
                  max="300"
                  class="w-full"
                />
              </div>

              <div class="flex flex-col gap-1.5">
                <label
                  for="ai-context-tokens"
                  class="text-xs font-semibold text-surface-600 dark:text-surface-300"
                >
                  أقصى Context Tokens
                </label>
                <prime_input_text
                  id="ai-context-tokens"
                  v-model.number="engineSettings.max_context_tokens"
                  type="number"
                  min="256"
                  class="w-full"
                />
              </div>
            </div>

            <prime_button
              label="حفظ سياسات المحرك"
              icon="pi pi-save"
              class="w-full sm:w-auto self-start"
              :loading="savingEngineSettings"
              @click="saveEngineSettings"
            />
          </div>
        </template>
      </prime_card>

      <!-- Task Routing -->
      <prime_card
        class="engine-settings-card border border-surface-200 dark:border-surface-800 shadow-sm"
      >
        <template #title>
          <div class="flex items-center gap-2">
            <i class="pi pi-sitemap text-primary" />
            <span>توجيه المهام (Task Routing)</span>
          </div>
        </template>

        <template #content>
          <div class="engine-settings-form flex flex-col gap-3.5 pt-2">
            <div class="flex flex-col gap-1.5">
              <label for="task-type" class="text-sm font-medium">نوع المهمة</label>
              <prime_select
                id="task-type"
                v-model="selectedTaskType"
                :options="taskTypeOptions"
                optionLabel="label"
                optionValue="value"
                class="w-full"
              />
            </div>

            <div
              class="flex items-center justify-between p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-950/50"
            >
              <label for="task-policy-enabled" class="text-sm font-medium cursor-pointer">
                السماح بالـ Fallback لهذه المهمة
              </label>
              <prime_toggle_switch v-model="taskFallbackEnabled" inputId="task-policy-enabled" />
            </div>

            <div class="flex flex-col gap-1.5">
              <label for="task-primary-provider" class="text-sm font-medium">
                المزود الأساسي للمهمة
              </label>
              <prime_select
                id="task-primary-provider"
                v-model="taskPrimaryProvider"
                :options="providerOptions"
                optionLabel="label"
                optionValue="value"
                class="w-full"
              />
            </div>

            <div class="flex flex-col gap-1.5">
              <label for="task-fallback-providers" class="text-sm font-medium">
                مزودو Fallback بالترتيب
              </label>
              <MultiSelect
                id="task-fallback-providers"
                v-model="taskFallbackProviders"
                :options="providerOptions.filter((item) => item.value !== taskPrimaryProvider)"
                optionLabel="label"
                optionValue="value"
                display="chip"
                class="w-full"
                placeholder="اختر البدائل بالترتيب"
              />
            </div>

            <div class="flex flex-col gap-1.5">
              <label for="task-model" class="text-sm font-medium">
                موديل مفضل للمهمة (اختياري)
              </label>
              <prime_input_text
                id="task-model"
                v-model="taskPreferredModel"
                placeholder="اتركه فارغًا لاستخدام الموديل الافتراضي"
                class="w-full"
              />
            </div>

            <prime_button
              label="حفظ سياسة المهمة"
              icon="pi pi-check"
              severity="success"
              class="w-full sm:w-auto self-start"
              :loading="savingTaskPolicy"
              @click="saveTaskPolicy"
            />

            <small class="text-xs text-surface-500">
              يتم حفظ السياسة في <code>AISettings.task_routing_policies</code> وتُطبق فقط على أنواع
              المهام المدعومة في Backend.
            </small>
          </div>
        </template>
      </prime_card>
    </section>

    <!-- Section 3: AI Workspace (Chat & Learning Plan) -->
    <section class="ai-workspace-grid grid grid-cols-1 xl:grid-cols-12 gap-5">
      <!-- Chat Card -->
      <prime_card class="xl:col-span-7 border border-surface-200 dark:border-surface-800 shadow-sm">
        <template #title>
          <div class="flex items-center gap-2">
            <i class="pi pi-comments text-primary" />
            <span>المحادثة المباشرة (Test Bench)</span>
          </div>
        </template>

        <template #content>
          <div class="conversation-toolbar flex flex-col sm:flex-row gap-2.5 mb-4">
            <prime_select
              v-model="activeConversationId"
              :options="conversationOptions"
              optionLabel="label"
              optionValue="value"
              placeholder="محادثة جديدة"
              class="conversation-select flex-1"
              @change="selectConversation"
            />
            <div class="conversation-actions flex items-center gap-2">
              <prime_button
                label="جديدة"
                icon="pi pi-plus"
                severity="secondary"
                outlined
                @click="startNewConversation"
              />
              <prime_button
                v-if="activeConversationId"
                label="أرشفة"
                icon="pi pi-inbox"
                severity="secondary"
                text
                @click="archiveConversation"
              />
            </div>
          </div>

          <div
            class="messages flex flex-col gap-3 min-h-[240px] max-h-[420px] overflow-y-auto p-3.5 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-950/40 mb-4"
          >
            <div
              v-if="!messages.length"
              class="flex flex-col items-center justify-center h-40 text-surface-400 text-sm gap-2"
            >
              <i class="pi pi-comment text-2xl opacity-50" />
              <span>ابدأ محادثة لاختبار المزود والنماذج مباشرة.</span>
            </div>

            <div
              v-for="m in messages"
              :key="m.id"
              :class="[
                'message p-3 rounded-xl max-w-[92%] text-sm',
                m.role === 'user'
                  ? 'self-end bg-primary text-primary-contrast'
                  : 'self-start bg-surface-0 dark:bg-surface-900 border border-surface-200 dark:border-surface-800',
              ]"
            >
              <small class="block opacity-75 text-[11px] mb-1">
                {{ m.role === 'user' ? 'أنت' : 'المساعد' }}
                <span v-if="m.provider">· {{ m.provider }} / {{ m.model }}</span>
              </small>
              <MarkdownRenderer v-if="m.role === 'assistant'" :content="m.content" />
              <div v-else>{{ m.content }}</div>
            </div>

            <prime_message v-if="chatError" severity="error" :closable="false">
              {{ chatError }}
            </prime_message>
          </div>

          <div class="composer flex flex-col gap-3">
            <div
              class="flex items-start gap-2.5 p-2.5 rounded-lg bg-surface-50 dark:bg-surface-900/60 border border-surface-200 dark:border-surface-800"
            >
              <prime_check_box
                v-model="useTaskRouting"
                inputId="chat-use-task-routing"
                binary
                class="mt-0.5"
              />
              <div class="text-xs">
                <label for="chat-use-task-routing" class="font-medium cursor-pointer block">
                  استخدام توجيه المهمة المحفوظ بدل فرض المزود المختار
                </label>
                <span class="text-surface-500">
                  عند الإيقاف، يُستخدم المزود والنموذج المختاران أعلاه كخيار أساسي صريح.
                </span>
              </div>
            </div>

            <prime_textarea
              v-model="prompt"
              rows="3"
              placeholder="اكتب طلبك هنا..."
              class="w-full"
              @keydown.ctrl.enter="send"
            />

            <div class="composer-actions flex items-center gap-2">
              <prime_button
                label="إرسال"
                icon="pi pi-send"
                :loading="sending"
                :disabled="!prompt.trim() || sending"
                @click="send"
              />
              <prime_button
                v-if="sending"
                label="إيقاف التوليد"
                icon="pi pi-stop-circle"
                severity="danger"
                outlined
                @click="cancelGeneration"
              />
            </div>
          </div>
        </template>
      </prime_card>

      <!-- Learning Plan Card -->
      <prime_card class="xl:col-span-5 border border-surface-200 dark:border-surface-800 shadow-sm">
        <template #title>
          <div class="flex items-center gap-2">
            <i class="pi pi-sparkles text-primary" />
            <span>إنشاء خطة تعلم بالذكاء الاصطناعي</span>
          </div>
        </template>

        <template #content>
          <div class="flex flex-col gap-3 pt-1">
            <prime_textarea
              v-model="planPrompt"
              rows="5"
              placeholder="مثال: أريد تعلم Django Advanced خلال 8 أسابيع مع مشاريع عملية"
              class="w-full"
            />

            <div class="flex flex-wrap gap-2">
              <prime_button
                label="إنشاء معاينة"
                icon="pi pi-sparkles"
                :loading="generating"
                :disabled="!planPrompt.trim()"
                @click="generate"
              />
              <prime_button
                label="توليد بالخلفية"
                icon="pi pi-clock"
                severity="secondary"
                outlined
                :loading="asyncGenerating"
                :disabled="!planPrompt.trim()"
                @click="generateAsync"
              />
              <prime_button
                v-if="plan"
                label="اعتماد وإنشاء"
                severity="success"
                icon="pi pi-check"
                :loading="approving"
                @click="approve"
              />
            </div>

            <prime_message v-if="planError" severity="error" :closable="false">
              {{ planError }}
            </prime_message>
            <prime_message v-if="taskStatus" severity="info" :closable="false">
              حالة المهمة: <strong>{{ taskStatus.status }}</strong>
            </prime_message>

            <div
              v-if="plan"
              class="p-3 rounded-xl border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-950/40 max-h-[320px] overflow-auto"
            >
              <MarkdownRenderer :content="planMarkdown" />
            </div>
          </div>
        </template>
      </prime_card>
    </section>

    <!-- Section 4: Observability & Operations -->
    <section class="ai-operations-embedded pt-2">
      <div class="operations-heading mb-4">
        <div class="flex items-center gap-2 mb-1">
          <i class="pi pi-chart-line text-primary" />
          <span class="eyebrow text-xs font-bold tracking-widest text-primary uppercase">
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
// MultiSelect ليس مسجلاً عالمياً في main.js لذا نستورده محلياً فقط
import MultiSelect from 'primevue/multiselect'
import AIOperationsView from '@/components/ai/AIOperationsView.vue'
import MarkdownRenderer from '@/components/ai/MarkdownRenderer.vue'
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
// Conversation selections are request-scoped and never mutate global preferences.
const conversationSelection = ref(null)
let modelDiscoveryRequest = 0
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
  baseUrl.value = saved?.base_url || ''
  model.value = saved?.model || ''
  priority.value = saved?.priority ?? 100
  providerEnabled.value = saved?.enabled !== false

  // Global preference wins only for the globally selected provider. Other
  // providers keep their own credential metadata model and never borrow it.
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
    const msg = error?.response?.data?.detail || 'تعذر تحميل إعدادات الذكاء الاصطناعي.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('تعذر التحميل', msg)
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
    if (selectedProvider.value === settings.value.preferred_provider) {
      settings.value = await updateAISettings({ preferred_model: selectedModel.value })
    }
    apiKey.value = ''
    await refreshProviderData()
    const msg = `تم حفظ إعدادات ${providerLabel(selectedProvider.value)} بشكل آمن.`
    providerMessage.value = { severity: 'success', text: msg }
    toastNotify.success('تم الحفظ', msg)
  } catch (error) {
    const msg = error?.response?.data?.detail || 'تعذر حفظ المفتاح.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('فشل الحفظ', msg)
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
    const msg = `تم حذف بيانات ${providerLabel(provider)}.`
    providerMessage.value = { severity: 'success', text: msg }
    toastNotify.success('تم الحذف', msg)
  } catch {
    const msg = 'تعذر حذف بيانات المزود.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('فشل الحذف', msg)
  }
}

async function saveProviderSettings() {
  savingSettings.value = true
  try {
    settings.value = await updateAISettings({
      preferred_provider: selectedProvider.value,
      preferred_model: selectedModel.value,
    })
    const msg = 'تم تحديث المزود الافتراضي.'
    providerMessage.value = { severity: 'success', text: msg }
    toastNotify.success('تم التحديث', msg)
    await refreshProviderData()
  } catch (error) {
    const msg = error?.response?.data?.detail || 'تعذر تحديث الإعدادات.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('فشل التحديث', msg)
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
    providerMessage.value = { severity: ok ? 'success' : 'error', text: msg }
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
    const msg = diagnostic || error?.message || 'فشل اختبار الاتصال.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('فشل الاتصال', msg)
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
    // Ignore a late response from a provider that is no longer selected.
    if (requestId !== modelDiscoveryRequest || provider !== selectedProvider.value) return
    modelOptions.value = (result.models || []).map((item) => ({
      label: item.name || item.id,
      value: item.id,
    }))
    if (force) toastNotify.info('تحديث النماذج', `تم تحديث قائمة نماذج ${providerLabel(provider)}.`)
  } catch (error) {
    if (requestId !== modelDiscoveryRequest || provider !== selectedProvider.value) return
    // Keep the current/manual model value when discovery is unavailable.
    const msg =
      error?.response?.data?.error || 'تعذر تحميل قائمة النماذج؛ يمكنك كتابة اسم الموديل يدويًا.'
    providerMessage.value = { severity: 'warn', text: msg }
    toastNotify.warn('تنبيه النماذج', msg)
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
    const msg = error?.response?.data?.detail || 'تعذر إنشاء محادثة جديدة.'
    chatError.value = msg
    toastNotify.error('تعذر الإنشاء', msg)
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
    const msg = error?.response?.data?.detail || 'تعذر تحميل المحادثة.'
    chatError.value = msg
    toastNotify.error('تعذر التحميل', msg)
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
    const msg = error?.response?.data?.detail || 'تعذر أرشفة المحادثة.'
    chatError.value = msg
    toastNotify.error('فشلت الأرشفة', msg)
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
    const msg = 'تم حفظ سياسات محرك AI.'
    providerMessage.value = { severity: 'success', text: msg }
    toastNotify.success('تم الحفظ', msg)
  } catch (error) {
    const msg = error?.response?.data?.detail || 'تعذر حفظ سياسات المحرك.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('فشل الحفظ', msg)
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
    const msg = `تم حفظ توجيه مهمة ${selectedTaskType.value}.`
    providerMessage.value = { severity: 'success', text: msg }
    toastNotify.success('تم الحفظ', msg)
  } catch (error) {
    const msg =
      error?.response?.data?.task_routing_policies?.[0] ||
      error?.response?.data?.detail ||
      'تعذر حفظ سياسة المهمة.'
    providerMessage.value = { severity: 'error', text: msg }
    toastNotify.error('فشل الحفظ', msg)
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
  const requestProvider = conversationSelection.value?.provider || selectedProvider.value
  const requestModel = conversationSelection.value?.model || selectedModel.value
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
    // Read the persisted primary selection from the conversation list. The
    // actual response provider may be a temporary fallback and must not become
    // the next request's primary provider in frontend state.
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
      const msg = 'تم إيقاف التوليد بناءً على طلبك.'
      chatError.value = msg
      toastNotify.info('تم الإيقاف', msg)
      if (!assistantMessage.content) assistantMessage.content = 'تم إيقاف الاستجابة قبل اكتمالها.'
    } else {
      const msg =
        error?.response?.data?.error ||
        error?.message ||
        'تعذر الاتصال بمزود الذكاء الاصطناعي. راجع إعدادات المزودين.'
      chatError.value = msg
      toastNotify.error('فشل الإرسال', msg)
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
    toastNotify.success('تمت المعاينة', 'تم إنشاء معاينة خطة التعلم.')
  } catch (error) {
    const msg = error?.response?.data?.error || 'تعذر إنشاء المعاينة.'
    planError.value = msg
    toastNotify.error('فشل الإنشاء', msg)
  } finally {
    generating.value = false
  }
}

async function poll(taskId) {
  for (let index = 0; index < 30; index += 1) {
    await new Promise((resolve) => setTimeout(resolve, 2000))
    taskStatus.value = await getTaskStatus(taskId)
    if (['completed', 'success', 'failed', 'failure'].includes(taskStatus.value.status)) {
      if (taskStatus.value.status === 'success' && taskStatus.value.result) {
        plan.value = taskStatus.value.result.plan || taskStatus.value.result
        toastNotify.success('اكتملت الخطة', 'تم توليد خطة التعلم في الخلفية.')
      }
      if (['failed', 'failure'].includes(taskStatus.value.status)) {
        const msg = taskStatus.value.error || 'فشلت مهمة توليد خطة التعلم.'
        planError.value = msg
        toastNotify.error('فشلت المهمة', msg)
      }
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
    toastNotify.info('بدأت المهمة', 'جاري توليد خطة التعلم في الخلفية...')
    await poll(task.task_id)
  } catch (error) {
    const msg =
      error?.response?.data?.detail ||
      error?.response?.data?.error ||
      error?.message ||
      'تعذر بدء مهمة التعلم.'
    planError.value = msg
    toastNotify.error('تعذر البدء', msg)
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
    toastNotify.success('تم الاعتماد', 'تم اعتماد خطة التعلم وإنشاؤها بنجاح.')
  } catch (error) {
    const msg = error?.response?.data?.error || 'تعذر اعتماد خطة التعلم.'
    planError.value = msg
    toastNotify.error('فشل الاعتماد', msg)
  } finally {
    approving.value = false
  }
}

watch(selectedProvider, (provider) => {
  // Explicitly changing the provider exits the conversation's saved model
  // context for subsequent requests without changing global preferences.
  conversationSelection.value = null
  modelOptions.value = []
  syncProviderConfiguration(provider)
  loadModels()
})
watch(selectedTaskType, (taskType) => loadTaskPolicy(taskType))

onMounted(load)
</script>

<style lang="scss" src="@/assets/scss/AI/AIControl.scss"></style>
