<template>
  <div
    class="grid border-b border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900/80 select-none shrink-0"
    :style="{ gridTemplateColumns: `repeat(${days.length}, minmax(0, 1fr))` }"
  >
    <div
      v-for="day in days"
      :key="formatDateKey(day)"
      class="text-center py-2.5 border-r border-surface-200 dark:border-surface-800 last:border-r-0"
    >
      <span class="block text-[11px] font-medium text-surface-500 uppercase tracking-wide">
        {{ day.toLocaleDateString(undefined, { weekday: 'short' }) }}
      </span>
      <span
        class="inline-flex items-center justify-center text-sm mt-1 w-8 h-8 rounded-full transition-colors"
        :class="
          formatDateKey(day) === todayKey
            ? 'bg-primary-600 text-white font-semibold shadow-xs'
            : 'text-surface-800 dark:text-surface-100'
        "
      >
        {{ day.getDate() }}
      </span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  days: { type: Array, required: true },
  todayKey: { type: String, required: true },
  formatDateKey: { type: Function, required: true },
})
</script>
