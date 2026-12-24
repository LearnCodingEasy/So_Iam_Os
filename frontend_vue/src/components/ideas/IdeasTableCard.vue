<template>
  <prime_card class="border border-surface-200 dark:border-surface-800 shadow-2xs rounded-2xl">
    <template #content>
      <prime_data_table
        :value="ideas"
        :loading="loading"
        data-key="id"
        paginator
        :rows="10"
        responsive-layout="scroll"
        striped-rows
      >
        <template #empty>
          <div class="flex flex-col items-center gap-2 py-12 text-surface-500">
            <i class="pi pi-lightbulb text-3xl opacity-60" />
            <strong class="text-surface-800 dark:text-surface-200">لا توجد أفكار مطابقة</strong>
            <span class="text-xs">ابدأ بإضافة فكرة جديدة أو عدّل معايير البحث.</span>
          </div>
        </template>

        <prime_column field="title" header="الفكرة">
          <template #body="{ data }">
            <div class="space-y-1">
              <strong class="text-sm text-surface-900 dark:text-surface-0 block">{{
                data.title
              }}</strong>
              <small class="text-xs text-surface-500 block max-w-md line-clamp-2">
                {{ data.description || 'لا يوجد وصف بعد' }}
              </small>
              <div v-if="data.tags?.length" class="flex flex-wrap gap-1 pt-0.5">
                <span
                  v-for="tag in data.tags"
                  :key="tag"
                  class="px-2 py-0.5 rounded-full bg-surface-100 dark:bg-surface-800 text-[11px] text-surface-700 dark:text-surface-300"
                >
                  {{ tag }}
                </span>
              </div>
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
            <prime_tag v-if="data.goal" :value="`هدف #${data.goal}`" severity="success" />
            <prime_tag v-else-if="data.project" :value="`مشروع #${data.project}`" severity="info" />
            <span v-else class="text-xs text-surface-400">لم يتم التحويل</span>
          </template>
        </prime_column>

        <prime_column header="الإجراءات">
          <template #body="{ data }">
            <div class="flex items-center gap-0.5 whitespace-nowrap">
              <prime_button
                icon="pi pi-pencil"
                text
                rounded
                aria-label="تعديل"
                :disabled="busyId === data.id"
                @click="$emit('edit', data)"
              />
              <prime_button
                icon="pi pi-sparkles"
                text
                rounded
                severity="help"
                aria-label="تحليل بالذكاء الاصطناعي"
                :loading="busyId === data.id"
                :disabled="busyId === data.id || data.status === 'archived'"
                @click="$emit('analyze', data)"
              />
              <prime_button
                icon="pi pi-arrow-right"
                text
                rounded
                severity="success"
                aria-label="تحويل إلى هدف"
                :disabled="busyId === data.id || Boolean(data.goal) || data.status === 'archived'"
                @click="$emit('convert-goal', data)"
              />
              <prime_button
                icon="pi pi-folder"
                text
                rounded
                severity="info"
                aria-label="إنشاء مشروع"
                :disabled="
                  busyId === data.id ||
                  !data.goal ||
                  Boolean(data.project) ||
                  data.status === 'archived'
                "
                @click="$emit('create-project', data)"
              />
              <prime_button
                icon="pi pi-megaphone"
                text
                rounded
                severity="help"
                aria-label="إنشاء مسودة محتوى"
                :disabled="busyId === data.id || data.status === 'archived'"
                @click="$emit('create-content', data)"
              />
              <prime_button
                v-if="data.status === 'archived'"
                icon="pi pi-undo"
                text
                rounded
                severity="success"
                aria-label="استعادة"
                :disabled="busyId === data.id"
                @click="$emit('restore', data)"
              />
              <prime_button
                v-else
                icon="pi pi-box"
                text
                rounded
                severity="secondary"
                aria-label="أرشفة"
                :disabled="busyId === data.id"
                @click="$emit('archive', data)"
              />
            </div>
          </template>
        </prime_column>
      </prime_data_table>
    </template>
  </prime_card>
</template>

<script setup>
defineProps({
  ideas: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  busyId: { type: [Number, String, null], default: null },
  statusLabel: { type: Function, required: true },
  statusSeverity: { type: Function, required: true },
  priorityLabel: { type: Function, required: true },
})

defineEmits([
  'edit',
  'analyze',
  'convert-goal',
  'create-project',
  'create-content',
  'restore',
  'archive',
])
</script>
