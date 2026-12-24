<template>
  <prime_dialog
    :visible="visible"
    header="تأجيل المهمة"
    modal
    class="w-full max-w-sm"
    @update:visible="$emit('update:visible', $event)"
  >
    <form class="space-y-4 pt-1" @submit.prevent="$emit('submit')">
      <div class="flex flex-wrap gap-1.5">
        <prime_button label="غدًا" size="small" outlined @click="$emit('quick-date', 1)" />
        <prime_button label="+3 أيام" size="small" outlined @click="$emit('quick-date', 3)" />
        <prime_button
          label="الأسبوع القادم"
          size="small"
          outlined
          @click="$emit('quick-date', 7)"
        />
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="text-xs font-semibold">اليوم الجديد</label>
        <prime_input_text
          :modelValue="date"
          type="date"
          required
          class="w-full"
          @update:modelValue="$emit('update:date', $event)"
        />
      </div>

      <div class="flex justify-end gap-2 pt-2">
        <prime_button
          label="إلغاء"
          severity="secondary"
          text
          @click="$emit('update:visible', false)"
        />
        <prime_button type="submit" label="تأجيل" icon="pi pi-calendar-clock" :loading="saving" />
      </div>
    </form>
  </prime_dialog>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: false },
  date: { type: String, default: '' },
  saving: { type: Boolean, default: false },
})

defineEmits(['update:visible', 'update:date', 'quick-date', 'submit'])
</script>
