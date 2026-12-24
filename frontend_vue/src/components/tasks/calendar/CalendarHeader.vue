<template>
  <header
    class="flex flex-wrap items-center justify-between px-4 py-3 border-b border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shrink-0 gap-3"
  >
    <div class="flex flex-wrap items-center gap-3">
      <div class="flex items-center gap-2">
        <div
          class="w-9 h-9 flex items-center justify-center bg-primary-600 rounded-xl text-white shadow-xs"
        >
          <i class="pi pi-calendar text-base" aria-hidden="true" />
        </div>
        <span class="text-lg font-semibold text-surface-900 dark:text-surface-0">
          Tasks Calendar
        </span>
      </div>

      <prime_button
        label="Today"
        outlined
        size="small"
        :disabled="loading"
        @click="$emit('today')"
      />

      <div
        class="flex items-center gap-0.5 rounded-lg border border-surface-200 dark:border-surface-800 p-0.5"
      >
        <prime_button
          icon="pi pi-chevron-left"
          text
          rounded
          size="small"
          severity="secondary"
          aria-label="Previous period"
          :disabled="loading"
          @click="$emit('prev')"
        />
        <prime_button
          icon="pi pi-chevron-right"
          text
          rounded
          size="small"
          severity="secondary"
          aria-label="Next period"
          :disabled="loading"
          @click="$emit('next')"
        />
      </div>

      <h1 class="text-lg md:text-xl font-semibold text-surface-900 dark:text-surface-0 m-0">
        {{ title }}
      </h1>
    </div>

    <div class="flex flex-wrap items-center gap-2.5">
      <prime_button
        label="Generate AI Tasks"
        icon="pi pi-sparkles"
        severity="help"
        size="small"
        :loading="generating"
        :disabled="loading || generating"
        @click="$emit('generate')"
      />

      <prime_select
        :modelValue="view"
        :options="viewOptions"
        optionLabel="label"
        optionValue="value"
        class="w-32"
        :disabled="loading"
        @update:modelValue="$emit('update:view', $event)"
      />
    </div>
  </header>
</template>

<script setup>
const viewOptions = [
  { label: 'Week', value: 'week' },
  { label: 'Month', value: 'month' },
]

defineProps({
  title: { type: String, required: true },
  view: { type: String, required: true },
  loading: { type: Boolean, default: false },
  generating: { type: Boolean, default: false },
})

defineEmits(['today', 'prev', 'next', 'generate', 'update:view'])
</script>
