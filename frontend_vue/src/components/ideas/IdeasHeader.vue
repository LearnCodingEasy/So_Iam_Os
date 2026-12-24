<template>
  <header
    class="ideas-header flex flex-col md:flex-row md:items-center md:justify-between gap-4 p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs"
  >
    <div class="space-y-1">
      <span
        class="ideas-eyebrow text-xs font-bold tracking-widest text-primary-600 dark:text-primary-400 uppercase"
      >
        SO_IAM_OS · IDEAS WORKSPACE
      </span>
      <h1 class="text-2xl md:text-3xl font-bold text-surface-900 dark:text-surface-0 m-0">
        مساحة الأفكار
      </h1>
      <p class="text-sm text-surface-500 dark:text-surface-400 m-0 max-w-3xl">
        اجمع أفكارك، قيّمها، واستعن بالذكاء الاصطناعي ثم حوّل ما توافق عليه إلى هدف ومشروع ومهام.
      </p>
    </div>

    <div class="flex items-center gap-2 shrink-0">
      <prime_button label="فكرة جديدة" icon="pi pi-plus" @click="$emit('create')" />
    </div>
  </header>
</template>

<script setup>
defineEmits(['create'])
</script>
