<template>
  <section
    class="ideas-toolbar flex flex-col lg:flex-row lg:items-center justify-between gap-3 p-4 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950"
  >
    <div class="flex flex-wrap items-center gap-2.5 flex-1">
      <prime_input_text
        :modelValue="search"
        placeholder="ابحث في الأفكار أو الوسوم..."
        aria-label="بحث"
        class="w-full sm:w-64"
        @update:modelValue="$emit('update:search', $event)"
      />
      <prime_select
        :modelValue="statusFilter"
        :options="statusOptions"
        optionLabel="label"
        optionValue="value"
        placeholder="كل الحالات"
        show-clear
        class="w-full sm:w-44"
        @update:modelValue="$emit('update:statusFilter', $event)"
      />
      <prime_select
        :modelValue="priorityFilter"
        :options="priorityOptions"
        optionLabel="label"
        optionValue="value"
        placeholder="كل الأولويات"
        show-clear
        class="w-full sm:w-44"
        @update:modelValue="$emit('update:priorityFilter', $event)"
      />
      <prime_select
        :modelValue="sortBy"
        :options="sortOptions"
        optionLabel="label"
        optionValue="value"
        class="w-full sm:w-40"
        @update:modelValue="$emit('update:sortBy', $event)"
      />
    </div>

    <div class="flex items-center gap-2 shrink-0">
      <prime_button
        v-if="hasActiveFilters"
        label="إعادة ضبط"
        icon="pi pi-filter-slash"
        text
        size="small"
        severity="secondary"
        @click="$emit('reset-filters')"
      />
      <prime_button
        icon="pi pi-refresh"
        severity="secondary"
        outlined
        aria-label="تحديث"
        :loading="loading"
        @click="$emit('refresh')"
      />
    </div>
  </section>
</template>

<script setup>
const sortOptions = [
  { label: 'الأحدث أولًا', value: 'newest' },
  { label: 'حسب الأولوية', value: 'priority' },
  { label: 'أبجديًا', value: 'title' },
]

defineProps({
  search: { type: String, default: '' },
  statusFilter: { type: [String, null], default: null },
  priorityFilter: { type: [String, null], default: null },
  sortBy: { type: String, default: 'newest' },
  statusOptions: { type: Array, default: () => [] },
  priorityOptions: { type: Array, default: () => [] },
  hasActiveFilters: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
})

defineEmits([
  'update:search',
  'update:statusFilter',
  'update:priorityFilter',
  'update:sortBy',
  'reset-filters',
  'refresh',
])
</script>
