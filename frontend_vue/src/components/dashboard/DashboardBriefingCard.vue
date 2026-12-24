<!-- DashboardBriefingCard.vue -->
<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs space-y-3"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-file-edit text-emerald-500" aria-hidden="true" />
        <span>Daily Briefing</span>
      </h2>
      <router-link to="/tasks" class="text-xs text-primary-600 hover:underline no-underline"
        >Tasks →</router-link
      >
    </div>
    <ul class="m-0 p-0 list-none space-y-2 text-xs text-surface-600 dark:text-surface-300">
      <li v-for="(b, idx) in items" :key="idx" class="flex items-start gap-2">
        <i class="pi pi-angle-right mt-0.5 text-primary-500" aria-hidden="true" />
        <span>{{ b }}</span>
      </li>
    </ul>
  </section>
</template>
<script setup>
defineProps({ items: { type: Array, default: () => [] } })
</script>
