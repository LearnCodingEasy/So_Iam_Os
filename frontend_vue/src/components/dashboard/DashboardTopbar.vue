<template>
  <header
    class="sticky top-0 z-20 flex flex-wrap items-center justify-between gap-4 px-5 py-3.5 border-b border-surface-200 dark:border-surface-800 bg-surface-0/95 dark:bg-surface-950/95 backdrop-blur"
  >
    <div class="flex items-center gap-3 min-w-0">
      <prime_button
        icon="pi pi-bars"
        text
        rounded
        severity="secondary"
        :aria-label="sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'"
        @click="$emit('toggle-sidebar')"
      />
      <div class="min-w-0">
        <h1 class="text-lg md:text-xl font-bold text-surface-900 dark:text-surface-0 m-0 truncate">
          {{ greeting }}, <span class="text-primary-600 dark:text-primary-400">{{ userName }}</span>
        </h1>
        <p class="text-xs text-surface-500 m-0 flex flex-wrap items-center gap-1.5 mt-0.5">
          <i class="pi pi-calendar" aria-hidden="true" />
          <span>{{ formattedDate }}</span>
          <span>•</span>
          <i class="pi pi-clock" aria-hidden="true" />
          <span>{{ formattedTime }}</span>
        </p>
      </div>
    </div>

    <div class="flex items-center gap-2.5 flex-1 sm:flex-initial justify-end">
      <div class="relative w-full sm:w-64 md:w-72">
        <prime_input_text
          :modelValue="query"
          placeholder="Search or /route..."
          class="w-full"
          @update:modelValue="$emit('update:query', $event)"
          @keyup.enter="$emit('search')"
        />
      </div>

      <prime_button
        icon="pi pi-refresh"
        text
        rounded
        severity="secondary"
        aria-label="Refresh dashboard"
        :loading="loading"
        @click="$emit('refresh')"
      />

      <router-link
        to="/ai"
        class="inline-flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-semibold bg-primary-600 text-white hover:bg-primary-700 transition-colors shrink-0 no-underline"
      >
        <i class="pi pi-sparkles" aria-hidden="true" />
        <span>AI Assistant</span>
      </router-link>

      <div
        class="w-9 h-9 rounded-full bg-surface-900 dark:bg-surface-100 text-white dark:text-surface-900 text-xs font-bold flex items-center justify-center shrink-0 select-none"
        :title="userEmail"
      >
        {{ userInitials }}
      </div>
    </div>
  </header>
</template>

<script setup>
defineProps({
  sidebarOpen: { type: Boolean, default: true },
  greeting: { type: String, default: 'Hello' },
  userName: { type: String, default: 'CEO' },
  userEmail: { type: String, default: '' },
  userInitials: { type: String, default: 'C' },
  formattedDate: { type: String, default: '' },
  formattedTime: { type: String, default: '' },
  query: { type: String, default: '' },
  loading: { type: Boolean, default: false },
})

defineEmits(['toggle-sidebar', 'update:query', 'search', 'refresh'])
</script>
