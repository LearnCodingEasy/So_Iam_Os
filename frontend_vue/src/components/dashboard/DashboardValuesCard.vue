<!-- DashboardValuesCard.vue -->
<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs space-y-3"
  >
    <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
      <i class="pi pi-compass text-indigo-500" aria-hidden="true" />
      <span>Core Values</span>
    </h2>
    <ul class="m-0 p-0 list-none space-y-2 text-xs text-surface-700 dark:text-surface-200">
      <li v-for="v in values" :key="v" class="flex items-center gap-2">
        <i class="pi pi-star-fill text-amber-500 text-[10px]" aria-hidden="true" />
        <span>{{ v }}</span>
      </li>
    </ul>
  </section>
</template>
<script setup>
defineProps({ values: { type: Array, default: () => [] } })
</script>
