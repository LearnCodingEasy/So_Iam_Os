<template>
  <article
    class="p-3 rounded-xl border text-xs shadow-2xs transition-all flex flex-col justify-between gap-2"
    :class="statusClass"
  >
    <div>
      <div class="font-semibold flex items-start justify-between gap-2">
        <span class="break-words leading-snug">{{ task.title }}</span>
        <span
          v-if="task.overdue"
          class="shrink-0 text-[9px] bg-rose-600 text-white px-1.5 py-0.5 rounded-full"
        >
          Overdue
        </span>
      </div>

      <p v-if="task.description" class="text-[11px] opacity-80 mt-1 line-clamp-2 m-0">
        {{ task.description }}
      </p>

      <div class="mt-2 flex flex-wrap items-center gap-1.5">
        <span class="text-[10px] px-1.5 py-0.5 rounded-md border border-current/20">
          {{ task.status_display || task.status || 'Unknown' }}
        </span>
        <span v-if="task.priority_display || task.priority" class="text-[10px] opacity-80">
          {{ task.priority_display || task.priority }}
        </span>
      </div>
    </div>

    <div
      class="flex items-center justify-between gap-2 pt-2 border-t border-current/10 text-[10px]"
    >
      <span class="font-medium inline-flex items-center gap-1">
        <i class="pi pi-clock" aria-hidden="true" />
        {{ task.estimated_minutes ?? 0 }}m
      </span>

      <div class="flex items-center gap-1">
        <prime_button
          v-if="task.status !== 'completed' && task.status !== 'cancelled'"
          icon="pi pi-check"
          severity="success"
          text
          rounded
          size="small"
          title="Complete Task"
          aria-label="Complete task"
          :loading="busy"
          :disabled="busy || disabled"
          @click.stop="$emit('complete', task)"
        />
        <prime_button
          v-if="task.status !== 'cancelled'"
          icon="pi pi-calendar-clock"
          severity="warn"
          text
          rounded
          size="small"
          title="Postpone Task"
          aria-label="Postpone task"
          :loading="busy"
          :disabled="busy || disabled"
          @click.stop="$emit('postpone', task)"
        />
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  task: { type: Object, required: true },
  busy: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
})

defineEmits(['complete', 'postpone'])

const statusClass = computed(() => {
  switch (props.task.status) {
    case 'completed':
      return 'bg-emerald-500/10 text-emerald-800 border-emerald-500/30 dark:bg-emerald-500/15 dark:text-emerald-200'
    case 'in_progress':
      return 'bg-sky-500/10 text-sky-800 border-sky-500/30 dark:bg-sky-500/15 dark:text-sky-200'
    case 'postponed':
      return 'bg-amber-500/10 text-amber-800 border-amber-500/30 dark:bg-amber-500/15 dark:text-amber-200'
    case 'cancelled':
      return 'bg-rose-500/10 text-rose-800 border-rose-500/30 dark:bg-rose-500/15 dark:text-rose-200'
    default:
      return 'bg-surface-50 text-surface-800 border-surface-200 dark:bg-surface-800/70 dark:text-surface-200 dark:border-surface-700'
  }
})
</script>
