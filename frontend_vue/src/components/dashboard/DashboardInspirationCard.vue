<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col justify-between gap-4"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-sun text-amber-500" aria-hidden="true" />
        <span>Daily Inspiration</span>
      </h2>
      <small class="text-xs text-surface-400">SO_IAM_OS</small>
    </div>

    <div
      class="relative py-6 px-4 rounded-xl bg-gradient-to-br from-primary-500/10 via-sky-500/5 to-transparent border border-primary-500/15"
    >
      <p
        class="text-sm md:text-base italic text-surface-800 dark:text-surface-100 m-0 leading-relaxed"
      >
        "{{ quote }}"
      </p>
    </div>
  </section>
</template>

<script setup>
defineProps({ quote: { type: String, required: true } })
</script>
