<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col gap-3"
  >
    <div class="flex items-center justify-between">
      <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
        <i class="pi pi-images text-violet-500" aria-hidden="true" />
        <span>Vision Board</span>
      </h2>
      <small class="text-xs text-surface-400 tabular-nums"
        >{{ index + 1 }} / {{ visions.length }}</small
      >
    </div>

    <div
      class="relative rounded-xl overflow-hidden aspect-video bg-surface-100 dark:bg-surface-900"
    >
      <img
        :src="visions[index].img"
        :alt="visions[index].title"
        class="w-full h-full object-cover"
      />
      <div
        class="absolute inset-x-0 bottom-0 p-3 bg-gradient-to-t from-black/70 to-transparent flex items-center justify-between text-white"
      >
        <span class="text-xs font-semibold">{{ visions[index].title }}</span>
        <div class="flex items-center gap-1">
          <button
            type="button"
            class="w-7 h-7 rounded-full bg-black/40 hover:bg-black/60 text-white"
            aria-label="Previous vision"
            @click="$emit('prev')"
          >
            ‹
          </button>
          <button
            type="button"
            class="w-7 h-7 rounded-full bg-black/40 hover:bg-black/60 text-white"
            aria-label="Next vision"
            @click="$emit('next')"
          >
            ›
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
defineProps({
  visions: { type: Array, required: true },
  index: { type: Number, default: 0 },
})
defineEmits(['prev', 'next'])
</script>
