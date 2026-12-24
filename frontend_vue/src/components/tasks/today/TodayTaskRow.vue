<template>
  <article
    class="task-row flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-4 rounded-xl border transition-all"
    :class="rowClasses"
  >
    <div class="flex items-start gap-3 min-w-0 flex-1">
      <button
        type="button"
        class="check mt-0.5 w-6 h-6 shrink-0 rounded-full border flex items-center justify-center text-xs font-bold transition-colors"
        :class="
          task.status === 'completed'
            ? 'bg-emerald-600 border-emerald-600 text-white'
            : 'border-surface-300 dark:border-surface-600 text-surface-500 hover:border-emerald-500 hover:text-emerald-600'
        "
        :disabled="task.status === 'completed' || busy"
        :aria-label="task.status === 'completed' ? 'Completed task' : 'Complete task'"
        @click="$emit('complete', task)"
      >
        {{ task.status === 'completed' ? '✓' : '○' }}
      </button>

      <div class="task-body min-w-0 flex-1 space-y-1">
        <div class="task-title flex flex-wrap items-center gap-2">
          <h3
            class="text-sm font-semibold m-0 break-words"
            :class="task.status === 'completed' ? 'line-through opacity-65' : ''"
          >
            {{ task.title }}
          </h3>
          <prime_tag
            :value="task.priority_display || task.priority || 'medium'"
            :severity="prioritySeverity"
            class="text-[10px]"
          />
          <prime_tag v-if="task.overdue" value="متأخرة" severity="danger" class="text-[10px]" />
        </div>

        <p class="text-xs text-surface-500 dark:text-surface-400 m-0 line-clamp-2">
          {{ task.description || 'بدون وصف' }}
        </p>

        <div
          class="task-meta flex flex-wrap items-center gap-3 text-[11px] text-surface-500 pt-0.5"
        >
          <span v-if="task.scheduled_start" class="inline-flex items-center gap-1">
            <i class="pi pi-clock" aria-hidden="true" />
            {{ task.scheduled_start }}
          </span>
          <span class="inline-flex items-center gap-1">
            <i class="pi pi-stopwatch" aria-hidden="true" />
            {{ task.estimated_minutes || 0 }}m
          </span>
        </div>
      </div>
    </div>

    <div class="task-actions flex flex-wrap items-center gap-1.5 shrink-0">
      <prime_button
        v-if="task.status === 'pending'"
        label="بدء"
        icon="pi pi-play"
        size="small"
        text
        severity="info"
        :loading="busy"
        :disabled="busy"
        @click="$emit('start', task)"
      />
      <prime_button
        v-if="task.status === 'completed'"
        label="إعادة فتح"
        icon="pi pi-replay"
        size="small"
        text
        severity="secondary"
        :loading="busy"
        :disabled="busy"
        @click="$emit('reopen', task)"
      />
      <prime_button
        v-else
        label="تأجيل"
        icon="pi pi-calendar-clock"
        size="small"
        text
        severity="warn"
        :loading="busy"
        :disabled="busy"
        @click="$emit('postpone', task)"
      />
      <prime_button
        icon="pi pi-pencil"
        size="small"
        text
        rounded
        severity="secondary"
        aria-label="تعديل"
        :disabled="busy"
        @click="$emit('edit', task)"
      />
      <prime_button
        icon="pi pi-trash"
        size="small"
        text
        rounded
        severity="danger"
        aria-label="حذف"
        :disabled="busy"
        @click="$emit('delete', task)"
      />
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  task: { type: Object, required: true },
  busy: { type: Boolean, default: false },
})

defineEmits(['complete', 'start', 'reopen', 'postpone', 'edit', 'delete'])

const rowClasses = computed(() => {
  if (props.task.status === 'completed') {
    return 'border-emerald-500/25 bg-emerald-500/5'
  }
  if (props.task.status === 'in_progress') {
    return 'border-sky-500/30 bg-sky-500/5'
  }
  if (props.task.status === 'postponed') {
    return 'border-amber-500/30 bg-amber-500/5'
  }
  return 'border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-900/60 hover:border-surface-300 dark:hover:border-surface-700'
})

const prioritySeverity = computed(() => {
  switch (props.task.priority) {
    case 'critical':
      return 'danger'
    case 'high':
      return 'warn'
    case 'low':
      return 'secondary'
    default:
      return 'info'
  }
})
</script>
