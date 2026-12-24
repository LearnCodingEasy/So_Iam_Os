<template>
  <section class="ideas-summary grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3.5">
    <div
      class="p-4 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 space-y-1"
    >
      <span class="text-xs text-surface-500">إجمالي الأفكار</span>
      <strong class="text-2xl font-bold text-surface-900 dark:text-surface-0 block">{{
        total
      }}</strong>
    </div>
    <div
      class="p-4 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 space-y-1"
    >
      <span class="text-xs text-surface-500">قيد الاستكشاف</span>
      <strong class="text-2xl font-bold text-sky-600 dark:text-sky-400 block">{{
        exploring
      }}</strong>
    </div>
    <div
      class="p-4 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 space-y-1"
    >
      <span class="text-xs text-surface-500">تم تحويلها إلى أهداف</span>
      <strong class="text-2xl font-bold text-emerald-600 dark:text-emerald-400 block">{{
        converted
      }}</strong>
    </div>
    <div
      class="p-4 rounded-2xl border border-surface-200 dark:border-surface-800 bg-surface-0 dark:bg-surface-950 space-y-1"
    >
      <span class="text-xs text-surface-500">نسبة التحويل</span>
      <strong class="text-2xl font-bold text-primary-600 dark:text-primary-400 block"
        >{{ conversionRate }}%</strong
      >
    </div>
  </section>
</template>

<script setup>
defineProps({
  total: { type: Number, default: 0 },
  exploring: { type: Number, default: 0 },
  converted: { type: Number, default: 0 },
  conversionRate: { type: Number, default: 0 },
})
</script>
