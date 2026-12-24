<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col gap-3.5"
  >
    <div class="flex items-center justify-between gap-2">
      <div>
        <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
          <i class="pi pi-bookmark text-indigo-500" aria-hidden="true" />
          <span>Quick & Favorite Links</span>
        </h2>
        <small class="block text-xs text-surface-500">Synced with Websites Bookmark</small>
      </div>
      <router-link
        to="/websites-bookmark"
        class="text-xs text-primary-600 hover:underline no-underline"
      >
        Manage →
      </router-link>
    </div>

    <div class="flex flex-wrap gap-2">
      <router-link
        v-for="mod in moduleLinks"
        :key="mod.route"
        :to="mod.route"
        class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium bg-surface-100 dark:bg-surface-800 text-surface-800 dark:text-surface-100 hover:bg-surface-200 dark:hover:bg-surface-700 no-underline transition-colors"
      >
        <span class="w-2 h-2 rounded-full" :style="{ background: mod.color }" />
        <i :class="['pi', mod.icon]" aria-hidden="true" />
        <span>{{ mod.name }}</span>
      </router-link>

      <a
        v-for="l in bookmarks"
        :key="l.id || l.url"
        :href="l.url"
        target="_blank"
        rel="noopener noreferrer"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border border-surface-200 dark:border-surface-700 text-surface-700 dark:text-surface-200 hover:border-primary-500 no-underline transition-colors"
      >
        <span class="w-2 h-2 rounded-full" :style="{ background: l.color || '#6366f1' }" />
        <span>{{ l.name }}</span>
        <i class="pi pi-external-link text-[10px] opacity-70" aria-hidden="true" />
      </a>

      <button
        type="button"
        class="inline-flex items-center gap-1 px-3 py-1.5 rounded-full text-xs font-medium border border-dashed border-surface-300 dark:border-surface-600 text-surface-500 hover:text-primary-600 hover:border-primary-500 transition-colors"
        @click="$emit('add-link')"
      >
        <i class="pi pi-plus" aria-hidden="true" />
        <span>Add link</span>
      </button>
    </div>
  </section>
</template>

<script setup>
defineProps({
  moduleLinks: { type: Array, default: () => [] },
  bookmarks: { type: Array, default: () => [] },
})
defineEmits(['add-link'])
</script>
