<!-- src/components/websites_bookmark/BookmarkPagination.vue -->
<template>
  <nav
    class="mt-auto pt-4 border-t border-[#E2E8F0] flex items-center justify-between gap-4"
    aria-label="صفحات الإشارات المرجعية"
  >
    <span class="text-[13px] text-[#64748B] tabular-nums"> إجمالي النتائج: {{ count }} </span>

    <div class="flex items-center gap-2">
      <Button
        label="السابق"
        icon="pi pi-chevron-right"
        icon-pos="left"
        severity="secondary"
        outlined
        size="small"
        :disabled="!hasPrev || loading"
        @click="$emit('change', page - 1)"
      />
      <span class="text-[13px] font-medium text-[#0F172A] tabular-nums px-3">
        صفحة {{ page }}
      </span>
      <Button
        label="التالي"
        icon="pi pi-chevron-left"
        icon-pos="right"
        severity="secondary"
        outlined
        size="small"
        :disabled="!hasNext || loading"
        @click="$emit('change', page + 1)"
      />
    </div>
  </nav>
</template>

<script setup>
import Button from 'primevue/button'

defineProps({
  page: { type: Number, default: 1 },
  count: { type: Number, default: 0 },
  hasPrev: Boolean,
  hasNext: Boolean,
  loading: Boolean,
})

defineEmits(['change'])
</script>
