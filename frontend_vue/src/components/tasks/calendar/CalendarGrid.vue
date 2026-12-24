<template>
  <div
    class="flex-1 overflow-auto grid"
    :style="{ gridTemplateColumns: `repeat(${days.length}, minmax(0, 1fr))` }"
  >
    <div
      v-for="day in days"
      :key="formatDateKey(day)"
      class="min-w-0 min-h-[480px] border-r border-b border-surface-200 dark:border-surface-800 last:border-r-0 p-2.5 hover:bg-surface-50/80 dark:hover:bg-surface-800/40 transition-colors flex flex-col"
      @dblclick="$emit('add-task', day)"
    >
      <div class="space-y-2.5 flex-1">
        <CalendarTaskCard
          v-for="task in getTasksByDay(day)"
          :key="task.id"
          :task="task"
          :busy="isTaskBusy(task.id)"
          :disabled="loading"
          @complete="$emit('complete-task', $event)"
          @postpone="$emit('postpone-task', $event)"
        />

        <div
          v-if="!loading && getTasksByDay(day).length === 0"
          class="text-center text-[11px] text-surface-400 py-4"
        >
          No tasks
        </div>
      </div>

      <button
        type="button"
        class="mt-2.5 w-full py-2 rounded-lg border border-dashed border-surface-300 dark:border-surface-700 text-surface-500 hover:text-primary-600 hover:border-primary-500 transition-colors inline-flex items-center justify-center gap-1.5 text-xs"
        :aria-label="`Add task on ${formatDateKey(day)}`"
        @click.stop="$emit('add-task', day)"
      >
        <i class="pi pi-plus" aria-hidden="true" />
        <span>Add task</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import CalendarTaskCard from './CalendarTaskCard.vue'

defineProps({
  days: { type: Array, required: true },
  loading: { type: Boolean, default: false },
  formatDateKey: { type: Function, required: true },
  getTasksByDay: { type: Function, required: true },
  isTaskBusy: { type: Function, required: true },
})

defineEmits(['add-task', 'complete-task', 'postpone-task'])
</script>
