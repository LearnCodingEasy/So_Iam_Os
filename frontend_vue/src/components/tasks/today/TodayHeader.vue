<template>
  <header
    class="workspace-header flex flex-col md:flex-row md:items-center md:justify-between gap-4 p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs"
  >
    <div class="space-y-1">
      <span
        class="eyebrow text-xs font-bold tracking-widest text-primary-600 dark:text-primary-400 uppercase"
      >
        Execution
      </span>
      <h1 class="text-2xl font-bold text-surface-900 dark:text-surface-0 m-0">Today's Tasks</h1>
      <p class="text-sm text-surface-500 dark:text-surface-400 m-0">
        كل ما تحتاج تنفذه اليوم في مكان واحد — مع تحكم سريع في التنفيذ والترتيب.
      </p>
    </div>

    <div class="header-actions flex flex-wrap items-center gap-2.5">
      <prime_button
        label="Generate AI Tasks"
        icon="pi pi-sparkles"
        severity="help"
        :loading="generating"
        :disabled="generating || loading"
        @click="$emit('generate')"
      />
      <prime_button
        label="مهمة جديدة"
        icon="pi pi-plus"
        :disabled="loading"
        @click="$emit('create')"
      />
    </div>
  </header>
</template>

<script setup>
defineProps({
  generating: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
})
defineEmits(['generate', 'create'])
</script>
