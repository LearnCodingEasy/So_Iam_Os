<template>
  <aside
    class="content-card summary p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs space-y-4 h-fit"
  >
    <h2 class="text-base font-bold text-surface-900 dark:text-surface-0 m-0">ملخص اليوم</h2>

    <div
      class="ring flex flex-col items-center justify-center py-6 rounded-2xl bg-primary-50/60 dark:bg-primary-950/30 border border-primary-200/60 dark:border-primary-800/50"
    >
      <strong class="text-3xl font-bold text-primary-600 dark:text-primary-400">
        {{ completion }}%
      </strong>
      <span class="text-xs text-surface-500 mt-1">نسبة الإنجاز</span>
    </div>

    <div class="space-y-2.5 text-sm">
      <div
        class="summary-line flex items-center justify-between py-1.5 border-b border-surface-100 dark:border-surface-800"
      >
        <span class="text-surface-500">Completed</span>
        <strong class="text-emerald-600 dark:text-emerald-400">{{ completed }}</strong>
      </div>
      <div
        class="summary-line flex items-center justify-between py-1.5 border-b border-surface-100 dark:border-surface-800"
      >
        <span class="text-surface-500">In Progress</span>
        <strong class="text-sky-600 dark:text-sky-400">{{ inProgress }}</strong>
      </div>
      <div
        class="summary-line flex items-center justify-between py-1.5 border-b border-surface-100 dark:border-surface-800"
      >
        <span class="text-surface-500">Remaining</span>
        <strong>{{ remaining }}</strong>
      </div>
      <div class="summary-line flex items-center justify-between py-1.5">
        <span class="text-surface-500">Estimated</span>
        <strong>{{ estimatedMinutes }}m</strong>
      </div>
    </div>
  </aside>
</template>

<script setup>
defineProps({
  completion: { type: Number, default: 0 },
  completed: { type: Number, default: 0 },
  inProgress: { type: Number, default: 0 },
  remaining: { type: Number, default: 0 },
  estimatedMinutes: { type: Number, default: 0 },
})
</script>
