<template>
  <footer
    class="px-4 py-2.5 border-t border-surface-200 dark:border-surface-800 bg-surface-50 dark:bg-surface-950 text-xs text-surface-500 flex flex-wrap justify-between items-center gap-2 shrink-0"
  >
    <span>Double-click a day or select Add task to create a task.</span>

    <div class="flex flex-wrap items-center gap-3">
      <span class="inline-flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-emerald-500" />
        Completed
      </span>
      <span class="inline-flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-sky-500" />
        In Progress
      </span>
      <span class="inline-flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-amber-500" />
        Postponed
      </span>
    </div>
  </footer>
</template>
