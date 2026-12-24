<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col gap-3"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-thumbtack text-primary-600" aria-hidden="true" />
        <span>Focus Mode</span>
      </h2>
      <small class="text-xs text-surface-400">{{ tasks.length }} pinned</small>
    </div>

    <div
      class="min-h-[120px] p-3 rounded-xl border border-dashed border-surface-300 dark:border-surface-700 bg-surface-50/70 dark:bg-surface-900/50 flex flex-wrap content-start gap-2"
      @dragover.prevent
      @drop="$emit('drop', $event)"
    >
      <span v-if="!tasks.length" class="text-xs text-surface-400 m-auto">
        Drop tasks from Inbox here
      </span>
      <span
        v-for="(t, i) in tasks"
        :key="i"
        class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-primary-600 text-white"
      >
        <span>{{ t }}</span>
        <button
          type="button"
          class="hover:opacity-80"
          aria-label="Remove"
          @click="$emit('remove', i)"
        >
          ×
        </button>
      </span>
    </div>
  </section>
</template>

<script setup>
defineProps({ tasks: { type: Array, default: () => [] } })
defineEmits(['drop', 'remove'])
</script>
