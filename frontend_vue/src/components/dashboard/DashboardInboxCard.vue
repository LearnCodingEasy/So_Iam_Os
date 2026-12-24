<!-- DashboardInboxCard.vue -->
<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs space-y-3"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-inbox text-primary-600" aria-hidden="true" />
        <span>Inbox & Tasks</span>
      </h2>
      <small class="text-xs text-surface-400">{{ syncedCount }} synced</small>
    </div>

    <form class="flex gap-2" @submit.prevent="$emit('add')">
      <prime_input_text
        :modelValue="newItem"
        placeholder="Add a note or task..."
        class="flex-1"
        @update:modelValue="$emit('update:newItem', $event)"
      />
      <prime_button type="submit" icon="pi pi-plus" label="Add" size="small" />
    </form>

    <ul class="m-0 p-0 list-none space-y-1.5 text-xs">
      <li
        v-for="(m, i) in items"
        :key="i"
        draggable="true"
        class="flex items-center gap-2 p-2.5 rounded-lg border border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-900 cursor-grab active:cursor-grabbing"
        @dragstart="$emit('drag-start', $event, m)"
      >
        <i class="pi pi-bars text-surface-400" aria-hidden="true" />
        <span class="truncate">{{ m }}</span>
      </li>
    </ul>
  </section>
</template>
<script setup>
defineProps({
  items: { type: Array, default: () => [] },
  newItem: { type: String, default: '' },
  syncedCount: { type: Number, default: 0 },
})
defineEmits(['update:newItem', 'add', 'drag-start'])
</script>
