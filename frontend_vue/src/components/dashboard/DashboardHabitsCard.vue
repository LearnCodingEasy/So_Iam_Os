<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col gap-3.5"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-bolt text-amber-500" aria-hidden="true" />
        <span>Habit Streaks</span>
      </h2>
      <small class="text-xs text-surface-400">Daily consistency</small>
    </div>

    <div class="grid grid-cols-2 gap-2.5">
      <button
        v-for="h in habits"
        :key="h.id"
        type="button"
        class="flex items-center gap-3 p-3 rounded-xl border text-left transition-all"
        :class="
          h.doneToday
            ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-900 dark:text-emerald-100'
            : 'border-surface-200 dark:border-surface-800 hover:border-surface-300 dark:hover:border-surface-700'
        "
        @click="$emit('toggle', h)"
      >
        <span
          class="w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold shrink-0"
          :class="h.doneToday ? 'bg-emerald-600 text-white' : 'bg-surface-100 dark:bg-surface-800'"
        >
          {{ h.streak }}
        </span>
        <span class="text-xs font-semibold truncate">{{ h.name }}</span>
      </button>
    </div>
  </section>
</template>

<script setup>
defineProps({ habits: { type: Array, required: true } })
defineEmits(['toggle'])
</script>
