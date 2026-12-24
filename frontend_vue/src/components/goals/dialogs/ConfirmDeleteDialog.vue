<template>
  <prime_dialog
    :visible="visible"
    modal
    header="تأكيد حذف الهدف"
    :style="{ width: 'min(460px, 92vw)' }"
    :draggable="false"
    @update:visible="$emit('update:visible', $event)"
  >
    <div class="confirm-body" dir="auto">
      <p>
        هل أنت متأكد من حذف الهدف <strong>«{{ goalTitle }}»</strong>؟ سيؤدي ذلك إلى حذف مراحله وسجل
        نشاطه وفق إعداد قاعدة البيانات.
      </p>
      <div class="dialog-actions">
        <prime_button
          label="إلغاء"
          severity="secondary"
          text
          @click="$emit('update:visible', false)"
        />
        <prime_button
          label="تأكيد الحذف"
          icon="pi pi-trash"
          severity="danger"
          :loading="loading"
          @click="$emit('confirm')"
        />
      </div>
    </div>
  </prime_dialog>
</template>

<script setup>
defineProps({
  visible: Boolean,
  goalTitle: { type: String, default: '' },
  loading: Boolean,
})
defineEmits(['update:visible', 'confirm'])
</script>
