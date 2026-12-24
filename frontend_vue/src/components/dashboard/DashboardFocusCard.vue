<template>
  <section
    class="p-5 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 shadow-2xs flex flex-col gap-4"
  >
    <div class="flex items-center justify-between gap-2">
      <div>
        <h2 class="text-sm font-bold m-0 inline-flex items-center gap-2">
          <i class="pi pi-bullseye text-rose-500" aria-hidden="true" />
          <span>High-Level Focus</span>
        </h2>
        <small class="text-xs text-surface-500">Daily / Weekly priorities</small>
      </div>
      <prime_button
        label="Save Focus"
        icon="pi pi-check"
        size="small"
        outlined
        @click="$emit('save')"
      />
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="col in columns" :key="col.key" class="space-y-2">
        <div
          class="text-xs font-semibold text-surface-700 dark:text-surface-200 flex items-center justify-between"
        >
          <span>{{ col.title }}</span>
          <small class="text-surface-400">{{ col.sub }}</small>
        </div>
        <div v-for="(item, i) in col.items" :key="i" class="flex items-center gap-2">
          <span
            class="w-5 h-5 rounded-full bg-surface-100 dark:bg-surface-800 text-[11px] font-bold flex items-center justify-center shrink-0"
          >
            {{ i + 1 }}
          </span>
          <prime_input_text v-model="item.text" :placeholder="`Priority ${i + 1}`" class="w-full" />
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
defineProps({ columns: { type: Array, required: true } })
defineEmits(['save'])
</script>
