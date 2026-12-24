<!-- DashboardRadarCard.vue -->
<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs space-y-3"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-chart-bar text-sky-500" aria-hidden="true" />
        <span>System Radar</span>
      </h2>
      <small class="text-xs text-surface-400">Live API</small>
    </div>
    <div class="space-y-2.5 text-xs">
      <div v-for="r in items" :key="r.label" class="space-y-1">
        <div class="flex justify-between">
          <span class="text-surface-600 dark:text-surface-300">{{ r.label }}</span>
          <strong class="tabular-nums">{{ r.value }}%</strong>
        </div>
        <div class="h-2 rounded-full bg-surface-100 dark:bg-surface-800 overflow-hidden">
          <div
            class="h-full rounded-full bg-primary-600 transition-all"
            :style="{ width: `${r.value}%` }"
          />
        </div>
      </div>
    </div>
  </section>
</template>
<script setup>
defineProps({ items: { type: Array, default: () => [] } })
</script>
