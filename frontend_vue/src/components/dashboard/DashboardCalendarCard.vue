<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col gap-4"
  >
    <div class="flex items-center justify-between gap-2">
      <div>
        <h2
          class="text-sm font-bold text-surface-900 dark:text-surface-0 m-0 inline-flex items-center gap-2"
        >
          <i class="pi pi-calendar text-primary-600" aria-hidden="true" />
          <span>Monthly Grid</span>
        </h2>
        <small class="block text-xs text-surface-500 mt-0.5">{{ monthName }} {{ year }}</small>
      </div>

      <div class="flex items-center gap-1">
        <prime_button
          icon="pi pi-chevron-left"
          text
          rounded
          size="small"
          aria-label="Previous month"
          @click="$emit('prev-month')"
        />
        <prime_button label="Today" outlined size="small" @click="$emit('go-today')" />
        <prime_button
          icon="pi pi-chevron-right"
          text
          rounded
          size="small"
          aria-label="Next month"
          @click="$emit('next-month')"
        />
      </div>
    </div>

    <div class="grid grid-cols-7 gap-1 text-center">
      <span
        v-for="(d, idx) in weekDays"
        :key="idx"
        class="text-[11px] font-semibold text-surface-400 py-1"
      >
        {{ d }}
      </span>
      <button
        v-for="(day, i) in calendarDays"
        :key="i"
        type="button"
        :title="dayTooltip(day)"
        :class="[
          'h-9 rounded-lg flex flex-col items-center justify-center text-xs transition-colors relative',
          !day.current
            ? 'text-surface-400/60'
            : 'text-surface-800 dark:text-surface-200 hover:bg-surface-100 dark:hover:bg-surface-800',
          day.isToday ? 'bg-primary-600 text-white font-bold hover:bg-primary-700' : '',
          day.dateKey === selectedDateKey && !day.isToday
            ? 'ring-1 ring-primary-500 bg-primary-500/10'
            : '',
        ]"
        @click="$emit('select-day', day)"
      >
        <span>{{ day.num }}</span>
        <span
          v-if="day.tasks.length"
          class="w-1.5 h-1.5 rounded-full mt-0.5"
          :class="day.isToday ? 'bg-white' : 'bg-emerald-500'"
        />
      </button>
    </div>

    <div
      v-if="selectedDayTasks.length"
      class="pt-3 border-t border-surface-100 dark:border-surface-800 space-y-2"
    >
      <div class="flex items-center justify-between text-xs">
        <span class="font-semibold text-surface-700 dark:text-surface-200">
          Tasks for {{ selectedDateKey }} ({{ selectedDayTasks.length }})
        </span>
        <router-link to="/tasks" class="text-primary-600 hover:underline no-underline"
          >View all →</router-link
        >
      </div>
      <ul class="m-0 p-0 list-none space-y-1.5 text-xs">
        <li
          v-for="(t, idx) in selectedDayTasks.slice(0, 3)"
          :key="t.id || idx"
          class="flex items-center gap-2 text-surface-600 dark:text-surface-300"
        >
          <i
            :class="[
              'pi',
              isTaskCompleted(t)
                ? 'pi-check-circle text-emerald-500'
                : 'pi-circle text-primary-500',
            ]"
            aria-hidden="true"
          />
          <span :class="{ 'line-through opacity-60': isTaskCompleted(t) }">{{ taskTitle(t) }}</span>
        </li>
      </ul>
    </div>
  </section>
</template>

<script setup>
defineProps({
  monthName: { type: String, required: true },
  year: { type: Number, required: true },
  weekDays: { type: Array, required: true },
  calendarDays: { type: Array, required: true },
  selectedDateKey: { type: String, required: true },
  selectedDayTasks: { type: Array, default: () => [] },
  dayTooltip: { type: Function, required: true },
  taskTitle: { type: Function, required: true },
  isTaskCompleted: { type: Function, required: true },
})

defineEmits(['prev-month', 'go-today', 'next-month', 'select-day'])
</script>
