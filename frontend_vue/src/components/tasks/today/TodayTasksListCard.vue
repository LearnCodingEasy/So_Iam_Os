<template>
  <div
    class="content-card p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs space-y-4"
  >
    <div class="task-toolbar flex flex-col lg:flex-row lg:items-center justify-between gap-3">
      <div class="flex items-center gap-2">
        <strong class="text-sm font-semibold text-surface-900 dark:text-surface-0">
          {{ totalCount }} مهام اليوم
        </strong>
        <span class="text-xs text-surface-400">({{ tasks.length }} معروضة)</span>
      </div>

      <div class="flex flex-wrap items-center gap-2">
        <prime_input_text
          :modelValue="search"
          placeholder="بحث في المهام..."
          class="w-full sm:w-48"
          @update:modelValue="$emit('update:search', $event)"
        />
        <prime_select
          :modelValue="statusFilter"
          :options="statusOptions"
          optionLabel="label"
          optionValue="value"
          class="w-36"
          @update:modelValue="$emit('update:statusFilter', $event)"
        />
        <prime_select
          :modelValue="priorityFilter"
          :options="priorityOptions"
          optionLabel="label"
          optionValue="value"
          class="w-36"
          @update:modelValue="$emit('update:priorityFilter', $event)"
        />
        <prime_select
          :modelValue="sortBy"
          :options="sortOptions"
          optionLabel="label"
          optionValue="value"
          class="w-36"
          @update:modelValue="$emit('update:sortBy', $event)"
        />
      </div>
    </div>

    <div
      v-if="loading"
      class="py-10 flex items-center justify-center gap-2 text-sm text-surface-500"
    >
      <prime_progress_spinner style="width: 20px; height: 20px" strokeWidth="4" />
      <span>جاري التحميل...</span>
    </div>

    <div
      v-else-if="tasks.length === 0"
      class="py-12 text-center rounded-xl border border-dashed border-surface-200 dark:border-surface-800 space-y-2"
    >
      <i class="pi pi-check-circle text-2xl text-emerald-500/80" />
      <p class="text-sm text-surface-600 dark:text-surface-300 m-0">
        لا توجد مهام مطابقة لليوم. ممتاز — أو أضف مهمة جديدة.
      </p>
    </div>

    <div v-else class="task-list space-y-2.5">
      <TodayTaskRow
        v-for="task in tasks"
        :key="task.id"
        :task="task"
        :busy="busyTaskId === task.id"
        @complete="$emit('complete', $event)"
        @start="$emit('start', $event)"
        @reopen="$emit('reopen', $event)"
        @postpone="$emit('postpone', $event)"
        @edit="$emit('edit', $event)"
        @delete="$emit('delete', $event)"
      />
    </div>
  </div>
</template>

<script setup>
import TodayTaskRow from './TodayTaskRow.vue'

const statusOptions = [
  { label: 'الكل', value: 'all' },
  { label: 'Pending', value: 'pending' },
  { label: 'In Progress', value: 'in_progress' },
  { label: 'Completed', value: 'completed' },
  { label: 'Postponed', value: 'postponed' },
]

const priorityOptions = [
  { label: 'كل الأولويات', value: 'all' },
  { label: 'Critical', value: 'critical' },
  { label: 'High', value: 'high' },
  { label: 'Medium', value: 'medium' },
  { label: 'Low', value: 'low' },
]

const sortOptions = [
  { label: 'حسب الوقت', value: 'time' },
  { label: 'حسب الأولوية', value: 'priority' },
  { label: 'حسب المدة', value: 'duration' },
]

defineProps({
  tasks: { type: Array, default: () => [] },
  totalCount: { type: Number, default: 0 },
  loading: { type: Boolean, default: false },
  busyTaskId: { type: [Number, String, null], default: null },
  search: { type: String, default: '' },
  statusFilter: { type: String, default: 'all' },
  priorityFilter: { type: String, default: 'all' },
  sortBy: { type: String, default: 'time' },
})

defineEmits([
  'update:search',
  'update:statusFilter',
  'update:priorityFilter',
  'update:sortBy',
  'complete',
  'start',
  'reopen',
  'postpone',
  'edit',
  'delete',
])
</script>
